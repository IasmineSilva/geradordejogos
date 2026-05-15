# -*- coding: utf-8 -*-
"""CLI para coleta, análise e geração de combinações da Mega-Sena."""

from __future__ import annotations

import argparse
import logging
from typing import Optional

from src.coleta_dados import ColetaMegaSena
from src.analise import AnaliseMegaSena
from src.gerador import GeradorCombinacoes
from src.relatorio import GeradorRelatorio


def configurar_logger() -> None:
    """Configura logging simples para mensagens no terminal."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")


def executar_atualizacao() -> Optional[str]:
    """Executa atualização dos dados via API."""
    print("🔄 Iniciando atualização dos dados históricos...")
    coleta = ColetaMegaSena()
    caminho = coleta.atualizar_dados()
    if caminho:
        print("✅ Atualização concluída! CSV em:", caminho)
    else:
        print("❌ Falha na atualização.")
    return caminho


def executar_analise() -> Optional[AnaliseMegaSena]:
    """Executa análise estatística e exibe resumo no terminal."""
    print("📊 Preparando análise estatística...")
    analise = AnaliseMegaSena()
    df = analise.carregar_dados()
    if df is None:
        print("❌ Não foi possível carregar dados para análise.")
        return None

    freq = analise.analisar_frequencia()
    atrasos = analise.calcular_atrasos()
    stats = analise.analisar_padroes()

    quentes = analise.get_numeros_quentes()
    frios = analise.get_numeros_frios()
    atras = analise.get_numeros_atrasados()

    print("✅ Análise concluída!")
    print("Top 15 quentes:", ", ".join(f"{n:02d}" for n in quentes))
    print("Top 15 frios:  ", ", ".join(f"{n:02d}" for n in frios))
    print("Top 15 atrasados:", ", ".join(f"{n:02d}" for n in atras))

    print("\nEstatísticas:")
    print("- Média de pares:", f"{stats.get('media_pares', 0):.2f}")
    print("- Média de soma:", f"{stats.get('media_soma', 0):.2f}")
    print("- Média de consecutivos:", f"{stats.get('media_consecutivos', 0):.2f}")

    return analise


def executar_geracao(
    quantidade: int,
    numeros_por_jogo: int,
    min_pares: int,
    max_consecutivos: int,
    analise: Optional[AnaliseMegaSena] = None,
    cotas: Optional[str] = None,
) -> None:
    """Gera combinações inteligentes e exibe/salva resultados."""
    print("🎲 Gerando combinações...")
    if analise is None:
        analise = AnaliseMegaSena()
        if analise.carregar_dados() is None:
            print("❌ Não foi possível carregar dados para geração.")
            return
        # garantir bases calculadas
        analise.analisar_frequencia()
        analise.calcular_atrasos()

    gerador = GeradorCombinacoes(analise)
    cotas_tuple = None
    if cotas:
        try:
            partes = [int(x) for x in cotas.split(",") if x.strip()]
            if len(partes) == 3:
                cotas_tuple = tuple(partes)
        except Exception:
            print("\u274c Formato de cotas inválido. Use: 3,4,2")
    jogos = gerador.gerar_jogos(
        quantidade=quantidade,
        numeros_por_jogo=numeros_por_jogo,
        min_pares=min_pares,
        max_consecutivos=max_consecutivos,
        cotas=cotas_tuple,
    )

    if not jogos:
        print("❌ Não foi possível gerar jogos com as regras informadas.")
        return

    print("🎯 Suas combinações:")
    for idx, jogo in enumerate(jogos, start=1):
        nums = " - ".join(f"{n:02d}" for n in jogo)
        print(f"  Jogo {idx}: {nums}")

    caminho = GeradorCombinacoes(analise).salvar_combinacoes(jogos)
    print("✅ Arquivo salvo em:", caminho)


def executar_relatorio(analise: Optional[AnaliseMegaSena] = None) -> None:
    """Gera relatório completo e informa o caminho do arquivo."""
    if analise is None:
        analise = AnaliseMegaSena()
        if analise.carregar_dados() is None:
            print("❌ Não foi possível carregar dados para relatório.")
            return
    rel = GeradorRelatorio(analise)
    caminho = rel.gerar_relatorio_completo()
    print("✅ Relatório salvo em:", caminho)


if __name__ == "__main__":
    configurar_logger()
    parser = argparse.ArgumentParser(
        description=(
            "Sistema completo de análise da Mega-Sena e geração de combinações inteligentes."
        )
    )
    parser.add_argument("--atualizar", action="store_true", help="Atualiza dados históricos")
    parser.add_argument("--analisar", action="store_true", help="Gera análise estatística")
    parser.add_argument("--gerar", type=int, metavar="N", help="Gera N combinações")
    parser.add_argument(
        "--numeros",
        type=int,
        default=6,
        help="Quantidade de números por jogo (padrão 6)",
    )
    parser.add_argument(
        "--min-pares",
        type=int,
        default=2,
        help="Mínimo de números pares (padrão 2)",
    )
    parser.add_argument(
        "--max-consecutivos",
        type=int,
        default=3,
        help="Máximo de consecutivos (padrão 3)",
    )
    parser.add_argument("--completo", action="store_true", help="Executa tudo")
    parser.add_argument(
        "--cotas",
        type=str,
        default=None,
        help="Cotas exatas para quentes,frios,atrasados (ex: 3,4,2)",
    )

    args = parser.parse_args()

    analise_obj: Optional[AnaliseMegaSena] = None

    if args.atualizar:
        executar_atualizacao()
    if args.analisar:
        analise_obj = executar_analise()
    if args.gerar is not None:
        executar_geracao(
            quantidade=args.gerar,
            numeros_por_jogo=args.numeros,
            min_pares=args.min_pares,
            max_consecutivos=args.max_consecutivos,
            analise=analise_obj,
            cotas=args.cotas,
        )
    if args.completo:
        executar_atualizacao()
        analise_obj = executar_analise()
        executar_geracao(
            quantidade=5,
            numeros_por_jogo=args.numeros,
            min_pares=args.min_pares,
            max_consecutivos=args.max_consecutivos,
            analise=analise_obj,
            cotas=args.cotas,
        )
        executar_relatorio(analise=analise_obj)

    if (
        not args.atualizar
        and not args.analisar
        and args.gerar is None
        and not args.completo
    ):
        parser.print_help()
