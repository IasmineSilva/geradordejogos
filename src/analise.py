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



class AnaliseLoteria:
    """Executa análises estatísticas sobre os resultados de uma loteria genérica."""
    def __init__(
        self,
        caminho_csv: str,
        numeros_por_jogo: int,
        faixa_numeros: Tuple[int, int],
    ) -> None:
        self.caminho_csv = caminho_csv
        self.numeros_por_jogo = numeros_por_jogo
        self.faixa_numeros = faixa_numeros
        self._df: Optional[pd.DataFrame] = None
        self._freq: Optional[Dict[int, int]] = None
        self._atrasos: Optional[Dict[int, int]] = None
        self._stats_padroes: Optional[Dict[str, any]] = None


    def carregar_dados(self) -> Optional[pd.DataFrame]:
        if not os.path.exists(self.caminho_csv):
            print(f"❌ CSV não encontrado. Execute a coleta primeiro (🔄 --atualizar). {self.caminho_csv}")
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
        """Conta a frequência de cada número na faixa da loteria."""
        df = self._ensure_df()
        contagem = {n: 0 for n in range(self.faixa_numeros[0], self.faixa_numeros[1] + 1)}
        cols = [f"numero_{i+1}" for i in range(self.numeros_por_jogo)]
        for c in cols:
            if c in df.columns:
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
        df = self._ensure_df()
        ultimo_concurso = int(df["concurso"].max())
        atrasos = {n: 0 for n in range(self.faixa_numeros[0], self.faixa_numeros[1] + 1)}
        cols = [f"numero_{i+1}" for i in range(self.numeros_por_jogo)]
        for n in atrasos:
            mask = False
            for c in cols:
                if c in df.columns:
                    mask = mask | (df[c] == n)
            df_n = df[mask]
            if df_n.empty:
                atrasos[n] = ultimo_concurso
            else:
                ultimo_apareceu = int(df_n["concurso"].max())
                atrasos[n] = ultimo_concurso - ultimo_apareceu
        self._atrasos = atrasos
        return atrasos


    def analisar_padroes(self) -> Dict[str, any]:
        df = self._ensure_df()
        cols = [f"numero_{i+1}" for i in range(self.numeros_por_jogo)]
        pares = []
        somas = []
        consecutivos = []
        # Faixas de dezenas: cada faixa de 10 números
        faixas = (self.faixa_numeros[1] - self.faixa_numeros[0] + 1) // 10
        dist_dezenas = {f"{self.faixa_numeros[0]+i*10:02d}-{self.faixa_numeros[0]+(i+1)*10-1:02d}": 0 for i in range(faixas)}
        for _, row in df.iterrows():
            nums = [int(row[c]) for c in cols if c in row]
            par_count = sum(1 for x in nums if x % 2 == 0)
            soma = sum(nums)
            cons = self._calcular_consecutivos(nums)
            pares.append(par_count)
            somas.append(soma)
            consecutivos.append(cons)
            for x in nums:
                idx = (x - self.faixa_numeros[0]) // 10
                key = f"{self.faixa_numeros[0]+idx*10:02d}-{self.faixa_numeros[0]+(idx+1)*10-1:02d}"
                if key in dist_dezenas:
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
        freq = self._ensure_freq()
        ordenados = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
        return [n for n, _ in ordenados[:top]]


    def get_numeros_frios(self, top: int = 15) -> List[int]:
        freq = self._ensure_freq()
        ordenados = sorted(freq.items(), key=lambda kv: (kv[1], kv[0]))
        return [n for n, _ in ordenados[:top]]


    def get_numeros_atrasados(self, top: int = 15) -> List[int]:
        atrasos = self._ensure_atrasos()
        ordenados = sorted(atrasos.items(), key=lambda kv: (-kv[1], kv[0]))
        return [n for n, _ in ordenados[:top]]

# Subclasses específicas para cada loteria
class AnaliseMegaSena(AnaliseLoteria):
    def __init__(self):
        super().__init__(
            caminho_csv=os.path.join("dados", "megasena", "megasena.csv"),
            numeros_por_jogo=6,
            faixa_numeros=(1, 60),
        )

class AnaliseLotofacil(AnaliseLoteria):
    def __init__(self):
        super().__init__(
            caminho_csv=os.path.join("dados", "lotofacil", "lotofacil.csv"),
            numeros_por_jogo=15,
            faixa_numeros=(1, 25),
        )

class AnaliseQuina(AnaliseLoteria):
    def __init__(self):
        super().__init__(
            caminho_csv=os.path.join("dados", "quina", "quina.csv"),
            numeros_por_jogo=5,
            faixa_numeros=(1, 80),
        )
