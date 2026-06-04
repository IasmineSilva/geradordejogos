from __future__ import annotations

import os
import random
import time
from typing import List, Set, Tuple

from .analise import AnaliseLoteria


class GeradorCombinacoes:
    """Gera combinações de números com base em análises de loteria."""

    def __init__(self, analise: AnaliseLoteria) -> None:
        """Inicializa com um objeto `AnaliseLoteria` já carregado.

        Args:
            analise: Instância com dados e análises calculadas.
        """
        self.analise = analise

    @staticmethod
    def _validar_jogo(jogo: List[int], min_pares: int, max_consecutivos: int) -> bool:
        """Valida um jogo pelas regras informadas.

        Args:
            jogo: Lista de inteiros com os números escolhidos.
            min_pares: Mínimo de números pares exigidos.
            max_consecutivos: Máximo de pares consecutivos permitidos.
        Returns:
            True se o jogo for válido; False caso contrário.
        """
        pares = sum(1 for x in jogo if x % 2 == 0)
        jogo_sorted = sorted(jogo)
        consecutivos = 0
        for i in range(1, len(jogo_sorted)):
            if jogo_sorted[i] == jogo_sorted[i - 1] + 1:
                consecutivos += 1
        if pares < min_pares:
            return False
        if consecutivos > max_consecutivos:
            return False
        return True

    def _ajustar_cotas(self, n: int, cotas: Tuple[int, int, int] = None) -> Tuple[int, int, int]:
        """Calcula quantidades por grupo (quentes/frios/atrasados) com soma n ou usa cotas exatas.

        Args:
            n: Quantidade de dezenas no jogo.
            cotas: Tupla opcional (q_quentes, q_frios, q_atrasados).
        Returns:
            Tupla (q_quentes, q_frios, q_atrasados).
        """
        if cotas and sum(cotas) == n:
            return cotas
        # padrão antigo
        q_quentes = round(0.40 * n)
        q_frios = round(0.30 * n)
        q_atrasados = n - q_quentes - q_frios
        if n >= 6:
            q_quentes = max(q_quentes, 2)
            q_frios = max(q_frios, 2)
            q_atrasados = max(q_atrasados, 2)
            while q_quentes + q_frios + q_atrasados > n:
                m = max(q_quentes, q_frios, q_atrasados)
                if m == q_quentes:
                    q_quentes -= 1
                elif m == q_frios:
                    q_frios -= 1
                else:
                    q_atrasados -= 1
        return q_quentes, q_frios, q_atrasados

    def gerar_jogos(
        self,
        quantidade: int,
        numeros_por_jogo: int = 6,
        min_pares: int = 2,
        max_consecutivos: int = 3,
        cotas: Tuple[int, int, int] = None,
    ) -> List[List[int]]:
        """Gera uma lista de jogos conforme parâmetros.

        Args:
            quantidade: Quantidade de jogos a gerar.
            numeros_por_jogo: Quantidade de dezenas em cada jogo.
            min_pares: Mínimo de números pares em cada jogo.
            max_consecutivos: Máximo de pares consecutivos permitidos.
        Returns:
            Lista de jogos (cada jogo é uma lista de inteiros ordenados).
        """
        quentes = self.analise.get_numeros_quentes(top=30)
        frios = self.analise.get_numeros_frios(top=30)
        atrasados = self.analise.get_numeros_atrasados(top=30)
        todos = list(range(self.analise.faixa_numeros[0], self.analise.faixa_numeros[1] + 1))

        q_quentes, q_frios, q_atrasados = self._ajustar_cotas(numeros_por_jogo, cotas)
        jogos: List[List[int]] = []
        vistos: Set[Tuple[int, ...]] = set()

        tentativas = 0
        while len(jogos) < quantidade and tentativas < quantidade * 50:
            tentativas += 1
            jogo_set = set()

            # seleção balanceada com fallback
            for grupo, qtd in ((quentes, q_quentes), (frios, q_frios), (atrasados, q_atrasados)):
                pool = [x for x in grupo if x not in jogo_set]
                if len(pool) < qtd:
                    pool = [x for x in todos if x not in jogo_set]
                escolhas = random.sample(pool, qtd)
                jogo_set.update(escolhas)

            # completar caso falte (devido a interseções entre grupos)
            while len(jogo_set) < numeros_por_jogo:
                cand = random.choice(todos)
                jogo_set.add(cand)

            jogo = sorted(list(jogo_set))[:numeros_por_jogo]

            if not self._validar_jogo(jogo, min_pares, max_consecutivos):
                continue

            tup = tuple(jogo)
            if tup in vistos:
                continue
            vistos.add(tup)
            jogos.append(jogo)

        return jogos

    def salvar_combinacoes(self, jogos: List[List[int]], pasta: str = "combinacoes", prefix: str = None) -> str:
        """Salva os jogos gerados em um arquivo TXT formatado.

        Args:
            jogos: Lista de jogos.
            pasta: Pasta onde salvar o arquivo.
        Returns:
            Caminho do arquivo gerado.
        """
        os.makedirs(pasta, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")

        # Inferir prefixo pelo tamanho do jogo quando não informado
        if not prefix:
            prefix = "jogos"
            try:
                n = len(jogos[0]) if jogos else None
                if n == 6:
                    prefix = "mega"
                elif n == 5:
                    prefix = "quina"
                elif n == 15:
                    prefix = "lotofacil"
            except Exception:
                prefix = "jogos"

        caminho = os.path.join(pasta, f"{prefix}_{timestamp}.txt")
        with open(caminho, "w", encoding="utf-8") as f:
            f.write("🎯 Suas combinações:\n")
            for idx, jogo in enumerate(jogos, start=1):
                numeros_fmt = " - ".join(f"{n:02d}" for n in sorted(jogo))
                f.write(f"  Jogo {idx}: {numeros_fmt}\n")
        return caminho
