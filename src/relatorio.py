# -*- coding: utf-8 -*-
"""Geração de relatório completo de análise da Mega-Sena.

Classe `GeradorRelatorio` cria um TXT com:
- Top 15 mais sorteados (quentes)
- Top 15 menos sorteados (frios)
- Top 15 atrasados
- Estatísticas: média de pares, média de soma, média de consecutivos
"""

from __future__ import annotations

import os
import time
from typing import List

from .analise import AnaliseLoteria


class GeradorRelatorio:
    """Gera um relatório textual consolidado das análises."""

    def __init__(self, analise: AnaliseLoteria) -> None:
        """Inicializa com um objeto `AnaliseMegaSena`.

        Args:
            analise: Instância preparada com dados carregados.
        """
        self.analise = analise

    def gerar_relatorio_completo(self, pasta: str = "combinacoes") -> str:
        """Gera o relatório completo em TXT formatado e legível.

        Args:
            pasta: Pasta de saída do relatório.
        Returns:
            Caminho do arquivo gerado.
        """
        df = self.analise._ensure_df()
        self.analise.analisar_frequencia()
        self.analise.calcular_atrasos()
        stats = self.analise.analisar_padroes()

        quentes = self.analise.get_numeros_quentes()
        frios = self.analise.get_numeros_frios()
        atrasados = self.analise.get_numeros_atrasados()

        os.makedirs(pasta, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        caminho = os.path.join(pasta, f"relatorio_{timestamp}.txt")

        nome_loteria = self.analise.__class__.__name__.replace('Analise', '')
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(f"📊 Relatório Completo - {nome_loteria}\n")
            f.write("=" * 40 + "\n\n")
            f.write(f"Total de concursos: {len(df)}\n\n")

            f.write("Top 15 Números Mais Sorteados (Quentes)\n")
            f.write("- " + ", ".join(f"{n:02d}" for n in quentes) + "\n\n")

            f.write("Top 15 Números Menos Sorteados (Frios)\n")
            f.write("- " + ", ".join(f"{n:02d}" for n in frios) + "\n\n")

            f.write("Top 15 Números Mais Atrasados\n")
            f.write("- " + ", ".join(f"{n:02d}" for n in atrasados) + "\n\n")

            f.write("Estatísticas Gerais\n")
            f.write("- Média de pares por concurso: {:.2f}\n".format(stats.get("media_pares", 0.0)))
            f.write("- Média de soma por concurso: {:.2f}\n".format(stats.get("media_soma", 0.0)))
            f.write("- Média de consecutivos por concurso: {:.2f}\n".format(stats.get("media_consecutivos", 0.0)))

            dist = stats.get("distribuicao_dezenas", {})
            if dist:
                f.write("\nDistribuição por dezenas (ocorrências totais)\n")
                for faixa, qtd in dist.items():
                    f.write(f"- {faixa}: {qtd}\n")

        return caminho
