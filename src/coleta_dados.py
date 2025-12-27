# -*- coding: utf-8 -*-
"""Coleta de dados da Mega-Sena via API oficial da Caixa.

Este módulo fornece a classe `ColetaDados` para buscar os resultados
históricos da Mega-Sena e armazená-los em CSV.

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
    """Classe responsável por coletar os dados da Mega-Sena.

    A API pública utilizada: https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena

    Métodos principais:
    - atualizar_dados(): baixa todos os concursos e salva em CSV
    - carregar_dados(): carrega o CSV salvo para um DataFrame
    """

    def __init__(
        self,
        base_url: str = "https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena",
        pasta_dados: str = "dados",
        nome_arquivo: str = "megasena.csv",
        timeout: float = 10.0,
    ) -> None:
        """Inicializa a classe com parâmetros de configuração.

        Args:
            base_url: URL base da API da Mega-Sena.
            pasta_dados: Pasta onde o CSV será salvo.
            nome_arquivo: Nome do arquivo CSV.
            timeout: Tempo máximo de espera por requisição em segundos.
        """
        self.base_url = base_url.rstrip("/")
        self.pasta_dados = pasta_dados
        self.nome_arquivo = nome_arquivo
        self.timeout = timeout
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

    def _get_json(self, url: str) -> Optional[Dict[str, Any]]:
        """Realiza GET e retorna JSON com tratamento de erros.

        Args:
            url: URL alvo.

        Returns:
            O JSON de resposta como dicionário, ou None em caso de falha.
        """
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
        """Extrai os campos relevantes de um JSON de concurso.

        Args:
            json_obj: Dicionário com os dados do concurso.

        Returns:
            Dicionário contendo concurso, data e as seis dezenas ou None.
        """
        if not json_obj:
            return None

        # Campos possíveis conforme API da Caixa
        numero = (
            json_obj.get("numero")
            or json_obj.get("numeroConcurso")
            or json_obj.get("concurso")
        )
        data = json_obj.get("dataApuracao") or json_obj.get("data")
        dezenas = json_obj.get("listaDezenas") or json_obj.get("dezenas")

        if not numero or not dezenas or len(dezenas) < 6:
            return None

        try:
            nums = [int(str(d).strip()) for d in dezenas][:6]
            nums.sort()
        except Exception:
            return None

        return {
            "concurso": int(numero),
            "data": str(data) if data else "",
            "numero_1": nums[0],
            "numero_2": nums[1],
            "numero_3": nums[2],
            "numero_4": nums[3],
            "numero_5": nums[4],
            "numero_6": nums[5],
        }

    def _obter_ultimo_concurso(self) -> Optional[int]:
        """Obtém o número do último concurso disponível na API.

        Returns:
            Número do último concurso ou None se não encontrado.
        """
        logging.info("🔄 Buscando último concurso na API...")
        data = self._get_json(self.base_url)
        if not data:
            return None
        campos = self._extrair_campos_concurso(data)
        if not campos:
            # Alguns retornos do endpoint raiz podem ter estrutura diferente; tentar campo direto
            numero = (
                data.get("numero")
                or data.get("numeroConcurso")
                or data.get("concurso")
            )
            return int(numero) if numero else None
        return int(campos["concurso"])

    def atualizar_dados(self) -> Optional[str]:
        """Baixa/atualiza todos os concursos e salva o CSV.

        Returns:
            Caminho do arquivo CSV gerado, ou None em caso de falha.
        """
        ultimo = self._obter_ultimo_concurso()
        if not ultimo:
            logging.error("❌ Não foi possível determinar o último concurso.")
            return None

        logging.info("📊 Último concurso: %s", ultimo)
        linhas: List[Dict[str, Any]] = []

        # Se já existir CSV, tentar reaproveitar dados antigos para evitar muitas requisições
        caminho_csv = os.path.join(self.pasta_dados, self.nome_arquivo)
        existentes: Optional[pd.DataFrame] = None
        if os.path.exists(caminho_csv):
            try:
                existentes = pd.read_csv(caminho_csv, encoding="utf-8")
                logging.info("🔄 CSV existente encontrado. Reaproveitando dados.")
            except Exception:
                existentes = None

        inicio = 1
        if existentes is not None and "concurso" in existentes.columns:
            max_existente = int(existentes["concurso"].max())
            inicio = max_existente + 1
            linhas.extend(existentes.to_dict(orient="records"))
            logging.info("📈 Já havia dados até o concurso %s.", max_existente)

        # Baixar concursos faltantes
        for num in range(inicio, ultimo + 1):
            url = f"{self.base_url}/{num}"
            data = self._get_json(url)
            campos = self._extrair_campos_concurso(data or {})
            if campos:
                linhas.append(campos)
                if num % 50 == 0:
                    logging.info("🔄 Progresso: baixado até o concurso %s", num)
            else:
                logging.warning("❌ Concurso %s não retornou dados válidos.", num)
            time.sleep(0.1)  # pequena pausa para evitar rate limit

        if not linhas:
            logging.error("❌ Nenhum dado coletado. Abortando.")
            return None

        df = pd.DataFrame(linhas)
        df = df.sort_values("concurso").reset_index(drop=True)
        df.to_csv(caminho_csv, index=False, encoding="utf-8")
        logging.info("✅ Dados salvos em: %s", caminho_csv)
        return caminho_csv

    def carregar_dados(self) -> Optional[pd.DataFrame]:
        """Carrega o CSV com os resultados da Mega-Sena.

        Returns:
            DataFrame com colunas: concurso, data, numero_1..numero_6 ou None.
        """
        caminho_csv = os.path.join(self.pasta_dados, self.nome_arquivo)
        if not os.path.exists(caminho_csv):
            logging.error("❌ Arquivo CSV não encontrado em %s. Execute --atualizar primeiro.", caminho_csv)
            return None
        try:
            df = pd.read_csv(caminho_csv, encoding="utf-8")
            logging.info("✅ CSV carregado: %s linhas", len(df))
            return df
        except Exception as exc:
            logging.error("❌ Erro ao carregar CSV: %s", exc)
            return None
