# -*- coding: utf-8 -*-
"""Módulo para comparação entre números gerados e resultados reais das loterias."""

from __future__ import annotations

import os
import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime

import pandas as pd
import glob


@dataclass
class ResultadoComparacao:
    """Armazena resultado da comparação de um jogo."""
    tipo_loteria: str
    num_jogo: int
    numeros_gerados: List[int]
    ultimo_resultado: List[int]
    acertos: List[int]
    quantidade_acertos: int
    percentual_acertos: float
    data_ultimo_resultado: str


class ComparadorLoteria:
    """Compara números gerados com resultados reais de loterias."""
    
    def __init__(self):
        self.base_path = os.path.dirname(os.path.dirname(__file__))
        
    def carregar_ultimo_resultado(self, tipo_loteria: str) -> Tuple[List[int], str]:
        """Carrega o último resultado de um tipo de loteria do CSV.

        Procura recursivamente arquivos CSV em `dados/` que contenham o nome
        da loteria (ex: 'megasena') e escolhe o arquivo mais recentemente
        modificado. Se não encontrar, tenta caminhos padrão.
        """
        # Procurar candidatos em dados/ (recursivo)
        dados_pasta = os.path.join(self.base_path, 'dados')
        # Mapear token para nome de arquivo esperado (ex.: 'mega' -> 'megasena')
        token_map = {
            'mega': 'megasena',
            'lotofacil': 'lotofacil',
            'quina': 'quina'
        }
        token = token_map.get(tipo_loteria, tipo_loteria)
        padrao = os.path.join(dados_pasta, '**', f'*{token}*.csv')
        candidatos = glob.glob(padrao, recursive=True)

        # Se houver candidatos, escolher o mais recente por mtime
        caminho_escolhido = None
        if candidatos:
            candidatos.sort(key=lambda p: os.path.getmtime(p), reverse=True)
            caminho_escolhido = candidatos[0]

        # Fallback para caminhos conhecidos (compatibilidade)
        if not caminho_escolhido:
            caminho_csv = {
                'mega': os.path.join(self.base_path, 'dados', 'megasena.csv'),
                'lotofacil': os.path.join(self.base_path, 'dados', 'lotofacil', 'lotofacil.csv'),
                'quina': os.path.join(self.base_path, 'dados', 'quina', 'quina.csv')
            }
            caminho_escolhido = caminho_csv.get(tipo_loteria)

        if not caminho_escolhido or not os.path.exists(caminho_escolhido):
            print(f"Arquivo CSV não encontrado para {tipo_loteria}: {caminho_escolhido}")
            return [], "Arquivo não encontrado"

        try:
            df = pd.read_csv(caminho_escolhido, encoding='utf-8')
            if df.empty:
                return [], "CSV vazio"

            ultima_linha = df.iloc[-1]
            data_str = ultima_linha.get('data', 'Desconhecida')
            numero_cols = [col for col in df.columns if col.startswith('numero_')]
            numeros = sorted([int(ultima_linha[col]) for col in numero_cols])
            return numeros, data_str
        except Exception as e:
            print(f"Erro ao carregar resultado de {tipo_loteria} de {caminho_escolhido}: {e}")
            return [], "Erro"
    
    def extrair_numeros_do_arquivo(self, caminho_arquivo: str) -> List[List[int]]:
        """Extrai números dos arquivos de combinações geradas."""
        numeros_jogos = []
        
        try:
            with open(caminho_arquivo, 'r', encoding='utf-8') as f:
                conteudo = f.read()
            
            # Padrão para encontrar números formatados como "01 - 02 - 03..."
            linhas = conteudo.split('\n')
            
            for linha in linhas:
                if 'Jogo' in linha and ':' in linha:
                    # Extrai a parte depois dos dois-pontos
                    partes = linha.split(':', 1)
                    if len(partes) == 2:
                        numeros_str = partes[1].strip()
                        # Encontra todos os números separados por hífen ou espaço
                        numeros = []
                        matches = re.findall(r'\d+', numeros_str)
                        for match in matches:
                            try:
                                num = int(match)
                                if num > 0 and num <= 100:  # Filtro básico
                                    numeros.append(num)
                            except ValueError:
                                pass
                        
                        if numeros:
                            numeros_jogos.append(sorted(numeros))
            
            return numeros_jogos
        except Exception as e:
            print(f"Erro ao extrair números de {caminho_arquivo}: {e}")
            return []
    
    def comparar_jogos(self, tipo_loteria: str, numeros_gerados: List[int], 
                      numeros_reais: List[int]) -> Tuple[List[int], int, float]:
        """Compara um jogo gerado com o resultado real."""
        acertos = sorted(list(set(numeros_gerados) & set(numeros_reais)))
        quantidade = len(acertos)
        percentual = (quantidade / len(numeros_reais)) * 100 if numeros_reais else 0
        
        return acertos, quantidade, percentual
    
    def analisar_arquivo_gerado(self, tipo_loteria: str, 
                                caminho_arquivo: str) -> List[ResultadoComparacao]:
        """Analisa um arquivo de combinações geradas e compara com o resultado real."""
        resultados = []
        
        try:
            # Carrega números reais
            numeros_reais, data_resultado = self.carregar_ultimo_resultado(tipo_loteria)
            
            if not numeros_reais:
                return resultados
            
            # Extrai números gerados
            numeros_jogos = self.extrair_numeros_do_arquivo(caminho_arquivo)
            
            # Compara cada jogo
            for idx, numeros_gerados in enumerate(numeros_jogos, 1):
                acertos, qtd_acertos, percentual = self.comparar_jogos(
                    tipo_loteria, numeros_gerados, numeros_reais
                )
                
                resultado = ResultadoComparacao(
                    tipo_loteria=tipo_loteria.upper(),
                    num_jogo=idx,
                    numeros_gerados=numeros_gerados,
                    ultimo_resultado=numeros_reais,
                    acertos=acertos,
                    quantidade_acertos=qtd_acertos,
                    percentual_acertos=percentual,
                    data_ultimo_resultado=data_resultado
                )
                resultados.append(resultado)
            
            return resultados
        except Exception as e:
            print(f"Erro ao analisar arquivo {caminho_arquivo}: {e}")
            return []
    
    def obter_arquivos_recentes(self, tipo_loteria: str, 
                               quantidade: int = 5) -> List[str]:
        """Obtém os arquivos de combinações geradas mais recentes."""
        pasta = os.path.join(self.base_path, 'combinacoes')
        
        prefix = {
            'mega': 'mega_',
            'lotofacil': 'lotofacil_',
            'quina': 'quina_'
        }
        
        if tipo_loteria not in prefix:
            return []
        
        arquivos = []
        try:
            for arquivo in os.listdir(pasta):
                if arquivo.startswith(prefix[tipo_loteria]) and arquivo.endswith('.txt'):
                    caminho_completo = os.path.join(pasta, arquivo)
                    arquivos.append(caminho_completo)
            
            # Ordena por data de modificação (mais recentes primeiro)
            arquivos.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            return arquivos[:quantidade]
        except Exception as e:
            print(f"Erro ao listar arquivos: {e}")
            return []
    
    def gerar_resumo(self, resultados: List[ResultadoComparacao]) -> Dict:
        """Gera resumo estatístico dos resultados."""
        if not resultados:
            return {}
        
        total_jogos = len(resultados)
        acertos_por_jogo = [r.quantidade_acertos for r in resultados]
        percentuais = [r.percentual_acertos for r in resultados]
        
        return {
            'total_jogos': total_jogos,
            'media_acertos': sum(acertos_por_jogo) / total_jogos if total_jogos > 0 else 0,
            'max_acertos': max(acertos_por_jogo) if acertos_por_jogo else 0,
            'min_acertos': min(acertos_por_jogo) if acertos_por_jogo else 0,
            'media_percentual': sum(percentuais) / total_jogos if total_jogos > 0 else 0,
            'jogos_com_acertos': sum(1 for q in acertos_por_jogo if q > 0)
        }
