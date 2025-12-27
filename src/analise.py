# -*- coding: utf-8 -*-
"""Análise estatística dos resultados da Mega-Sena.

Classe `AnaliseMegaSena` responsável por carregar dados e produzir análises:
- Frequência de cada número (1-60)
- Atrasos (concursos desde última aparição)
- Padrões: pares/ímpares, soma total, consecutivos, distribuição por dezenas
- Top 15 quentes, frios e atrasados
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


class AnaliseMegaSena:
    """Executa análises estatísticas sobre os resultados da Mega-Sena."""

    def __init__(self, caminho_csv: str = os.path.join("dados", "megasena.csv")) -> None:
        """Inicializa a classe com o caminho do CSV.

        Args:
            caminho_csv: Caminho do arquivo CSV com histórico de concursos.
        """
        self.caminho_csv = caminho_csv
        self._df: Optional[pd.DataFrame] = None
        self._freq: Optional[Dict[int, int]] = None
        self._atrasos: Optional[Dict[int, int]] = None
        self._stats_padroes: Optional[Dict[str, any]] = None

    def carregar_dados(self) -> Optional[pd.DataFrame]:
        """Carrega o CSV e guarda internamente o DataFrame.

        Returns:
            DataFrame com colunas esperadas ou None em caso de falha.
        """
        if not os.path.exists(self.caminho_csv):
            print("❌ CSV não encontrado. Execute a coleta primeiro (🔄 --atualizar).")
            return None
        try:
            df = pd.read_csv(self.caminho_csv, encoding="utf-8")
            self._df = df.copy()
            print(f"✅ Dados carregados: {len(df)} concursos.")
            return self._df
        except Exception as exc:
            print(f"❌ Falha ao carregar CSV: {exc}")
            return None

    def _ensure_df(self) -> pd.DataFrame:
        """Garante que o DataFrame está carregado."""
        if self._df is None:
            raise RuntimeError("Dados não carregados. Chame carregar_dados() antes.")
        return self._df

    def analisar_frequencia(self) -> Dict[int, int]:
        """Conta a frequência de cada número (1 a 60).

        Returns:
            Dicionário {numero: frequência} para 1..60.
        """
        df = self._ensure_df()
        contagem = {n: 0 for n in range(1, 61)}
        cols = ["numero_1", "numero_2", "numero_3", "numero_4", "numero_5", "numero_6"]
        for c in cols:
            vc = df[c].value_counts()
            for num, freq in vc.items():
                if int(num) in contagem:
                    contagem[int(num)] += int(freq)
        self._freq = contagem
        return contagem

    @staticmethod
    def _calcular_consecutivos(nums: List[int]) -> int:
        """Calcula a quantidade de pares consecutivos em um conjunto sorteado.

        Exemplo: [10, 11, 25, 26, 27, 50] ⇒ pares consecutivos: (10,11), (25,26), (26,27) ⇒ 3.

        Args:
            nums: Lista de números de um concurso (6 inteiros).
        Returns:
            Quantidade de pares consecutivos presentes.
        """
        nums = sorted(nums)
        cons = 0
        for i in range(1, len(nums)):
            if nums[i] == nums[i - 1] + 1:
                cons += 1
        return cons

    def calcular_atrasos(self) -> Dict[int, int]:
        """Calcula o número de concursos desde a última aparição para cada número.

        Returns:
            Dicionário {numero: atrasos} com 1..60.
        """
        df = self._ensure_df()
        ultimo_concurso = int(df["concurso"].max())
        atrasos = {n: 0 for n in range(1, 61)}
        cols = ["numero_1", "numero_2", "numero_3", "numero_4", "numero_5", "numero_6"]

        for n in range(1, 61):
            # Encontrar última ocorrência do número n
            mask = False
            for c in cols:
                mask = mask | (df[c] == n)
            df_n = df[mask]
            if df_n.empty:
                atrasos[n] = ultimo_concurso  # nunca apareceu
            else:
                ultimo_apareceu = int(df_n["concurso"].max())
                atrasos[n] = ultimo_concurso - ultimo_apareceu
        self._atrasos = atrasos
        return atrasos

    def analisar_padroes(self) -> Dict[str, any]:
        """Analisa padrões agregados: pares, soma, consecutivos e distribuição por dezenas.

        Returns:
            Dicionário com estatísticas médias e distribuição por dezenas.
        """
        df = self._ensure_df()
        cols = ["numero_1", "numero_2", "numero_3", "numero_4", "numero_5", "numero_6"]

        pares = []
        somas = []
        consecutivos = []
        dist_dezenas = {f"{i*10+1:02d}-{(i+1)*10:02d}": 0 for i in range(6)}

        for _, row in df.iterrows():
            nums = [int(row[c]) for c in cols]
            par_count = sum(1 for x in nums if x % 2 == 0)
            soma = sum(nums)
            cons = self._calcular_consecutivos(nums)
            pares.append(par_count)
            somas.append(soma)
            consecutivos.append(cons)
            for x in nums:
                idx = (x - 1) // 10
                key = f"{idx*10+1:02d}-{(idx+1)*10:02d}"
                dist_dezenas[key] += 1

        stats = {
            "media_pares": float(np.mean(pares)) if pares else 0.0,
            "media_soma": float(np.mean(somas)) if somas else 0.0,
            "media_consecutivos": float(np.mean(consecutivos)) if consecutivos else 0.0,
            "distribuicao_dezenas": dist_dezenas,
        }
        self._stats_padroes = stats
        return stats

    def _ensure_freq(self) -> Dict[int, int]:
        """Garante que frequências foram calculadas."""
        if self._freq is None:
            return self.analisar_frequencia()
        return self._freq

    def _ensure_atrasos(self) -> Dict[int, int]:
        """Garante que atrasos foram calculados."""
        if self._atrasos is None:
            return self.calcular_atrasos()
        return self._atrasos

    def get_numeros_quentes(self, top: int = 15) -> List[int]:
        """Retorna os números mais frequentes (quentes).

        Args:
            top: Quantidade de números no ranking.
        Returns:
            Lista de inteiros com os top mais frequentes.
        """
        freq = self._ensure_freq()
        ordenados = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
        return [n for n, _ in ordenados[:top]]

    def get_numeros_frios(self, top: int = 15) -> List[int]:
        """Retorna os números menos frequentes (frios)."""
        freq = self._ensure_freq()
        ordenados = sorted(freq.items(), key=lambda kv: (kv[1], kv[0]))
        return [n for n, _ in ordenados[:top]]

    def get_numeros_atrasados(self, top: int = 15) -> List[int]:
        """Retorna os números com maiores atrasos.

        Args:
            top: Quantidade de números no ranking.
        Returns:
            Lista com os números mais atrasados.
        """
        atrasos = self._ensure_atrasos()
        ordenados = sorted(atrasos.items(), key=lambda kv: (-kv[1], kv[0]))
        return [n for n, _ in ordenados[:top]]
