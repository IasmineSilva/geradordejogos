# -*- coding: utf-8 -*-
"""Coleta de dados de loterias via API oficial da Caixa.

Este módulo fornece a classe `ColetaDados` para buscar os resultados
históricos das loterias e armazená-los em CSV.

Requisitos:
- Python 3.8+
- Bibliotecas: requests, pandas

Todas as mensagens e docstrings em português brasileiro.
"""

from __future__ import annotations

import os
import time
import logging
from typing import Any, Dict, List, Optional

import requests
import pandas as pd
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class ColetaDados:
    """Classe genérica para coletar dados de loterias via API da Caixa."""
    
    def __init__(
        self,
        base_url: str,
        pasta_dados: str,
        nome_arquivo: str,
        timeout: float = 10.0,
        dezenas_por_concurso: int = 6,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.pasta_dados = pasta_dados
        self.nome_arquivo = nome_arquivo
        self.timeout = timeout
        self.dezenas_por_concurso = dezenas_por_concurso
        self._session = self._criar_sessao()
        os.makedirs(self.pasta_dados, exist_ok=True)
        logging.basicConfig(level=logging.INFO, format="%(message)s")

    @staticmethod
    def _criar_sessao() -> requests.Session:
        """Cria uma sessão HTTP com política de retries.

        Returns:
            Uma sessão `requests.Session` configurada com retries exponenciais.
        """
        session = requests.Session()
        retries = Retry(
            total=5,
            backoff_factor=0.5,
            status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=("GET",),
        )
        adapter = HTTPAdapter(max_retries=retries)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (compatible; MegaSenaBot/1.0)",
                "Accept": "application/json",
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            }
        )
        return session

    def _obter_ultimo_concurso(self) -> Optional[int]:
        """Obtém o número do último concurso disponível na API."""
        logging.info("🔄 Buscando último concurso na API...")
        data = self._get_json(self.base_url)
        if not data:
            return None
        campos = self._extrair_campos_concurso(data)
        if not campos:
            numero = (
                data.get("numero")
                or data.get("numeroConcurso")
                or data.get("concurso")
            )
            return int(numero) if numero else None
        return int(campos["concurso"])

    def _get_json(self, url: str) -> Optional[Dict[str, Any]]:
        """Faz requisição GET e retorna JSON."""
        try:
            resp = self._session.get(url, timeout=self.timeout)
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.Timeout:
            logging.error("❌ Timeout ao acessar a API: %s", url)
        except requests.exceptions.RequestException as exc:
            logging.error("❌ Erro de rede ao acessar %s: %s", url, exc)
        except ValueError:
            logging.error("❌ Erro ao decodificar JSON retornado pela API.")
        return None

    def _extrair_campos_concurso(self, json_obj: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Extrai campos do concurso do JSON retornado pela API."""
        if not json_obj:
            return None
        numero = (
            json_obj.get("numero")
            or json_obj.get("numeroConcurso")
            or json_obj.get("concurso")
        )
        data = json_obj.get("dataApuracao") or json_obj.get("data")
        dezenas = json_obj.get("listaDezenas") or json_obj.get("dezenas")
        if not numero or not dezenas or len(dezenas) < self.dezenas_por_concurso:
            return None
        try:
            nums = [int(str(d).strip()) for d in dezenas][:self.dezenas_por_concurso]
            nums.sort()
        except Exception:
            return None
        campos = {
            "concurso": int(numero),
            "data": str(data) if data else "",
        }
        for i, n in enumerate(nums, 1):
            campos[f"numero_{i}"] = n
        return campos

    def atualizar_dados(self) -> Optional[str]:
        """Baixa/atualiza apenas os novos concursos desde a última coleta."""
        ultimo = self._obter_ultimo_concurso()
        if not ultimo:
            logging.error("❌ Não foi possível determinar o último concurso.")
            return None
        logging.info("📊 Último concurso disponível: %s", ultimo)
        
        linhas: List[Dict[str, Any]] = []
        caminho_csv = os.path.join(self.pasta_dados, self.nome_arquivo)
        existentes: Optional[pd.DataFrame] = None
        
        if os.path.exists(caminho_csv):
            try:
                existentes = pd.read_csv(caminho_csv, encoding="utf-8")
                logging.info("✅ Arquivo existente encontrado.")
            except Exception:
                existentes = None
        
        inicio = 1
        if existentes is not None and "concurso" in existentes.columns:
            max_existente = int(existentes["concurso"].max())
            inicio = max_existente + 1
            linhas.extend(existentes.to_dict(orient="records"))
            
            novos = ultimo - max_existente
            if novos == 0:
                logging.info("✅ Banco de dados já está atualizado (concurso %s).", max_existente)
                return caminho_csv
            else:
                logging.info("📈 Vão ser baixados %d novo(s) concurso(s) (de %s a %s).", 
                           novos, inicio, ultimo)
        else:
            logging.info("🔄 Iniciando coleta completa de 1 a %s...", ultimo)
        
        novos_baixados = 0
        for num in range(inicio, ultimo + 1):
            url = f"{self.base_url}/{num}"
            data = self._get_json(url)
            campos = self._extrair_campos_concurso(data or {})
            if campos:
                linhas.append(campos)
                novos_baixados += 1
                if num % 50 == 0:
                    logging.info("🔄 Progresso: baixado até o concurso %s", num)
            else:
                logging.warning("⚠️ Concurso %s não retornou dados válidos.", num)
            time.sleep(0.1)  # pausa para evitar rate limit
        
        if novos_baixados == 0:
            logging.error("❌ Nenhum novo dado foi coletado.")
            return None
        
        df = pd.DataFrame(linhas)
        df = df.sort_values("concurso").reset_index(drop=True)
        df.to_csv(caminho_csv, index=False, encoding="utf-8")
        
        logging.info("✅ %d novo(s) concurso(s) baixado(s) com sucesso!", novos_baixados)
        logging.info("✅ Dados salvos em: %s", caminho_csv)
        return caminho_csv


# Classes específicas para cada loteria

class ColetaMegaSena(ColetaDados):
    """Coleta dados da Mega-Sena."""
    
    def __init__(self):
        super().__init__(
            base_url="https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena",
            pasta_dados="dados/megasena",
            nome_arquivo="megasena.csv",
            dezenas_por_concurso=6,
        )


class ColetaLotofacil(ColetaDados):
    """Coleta dados da Lotofácil."""
    
    def __init__(self):
        super().__init__(
            base_url="https://servicebus2.caixa.gov.br/portaldeloterias/api/lotofacil",
            pasta_dados="dados/lotofacil",
            nome_arquivo="lotofacil.csv",
            dezenas_por_concurso=15,
        )


class ColetaQuina(ColetaDados):
    """Coleta dados da Quina."""
    
    def __init__(self):
        super().__init__(
            base_url="https://servicebus2.caixa.gov.br/portaldeloterias/api/quina",
            pasta_dados="dados/quina",
            nome_arquivo="quina.csv",
            dezenas_por_concurso=5,
        )
