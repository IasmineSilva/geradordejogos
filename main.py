# -*- coding: utf-8 -*-
"""CLI para coleta, análise e geração de combinações da Mega-Sena."""

from __future__ import annotations

import argparse
import logging
from typing import Optional

from src.coleta_dados import ColetaLotofacil, ColetaMegaSena, ColetaQuina
from src.analise import AnaliseLotofacil, AnaliseMegaSena, AnaliseQuina
from src.gerador import GeradorCombinacoes
from src.relatorio import GeradorRelatorio


def configurar_logger() -> None:
    """Configura logging simples para mensagens no terminal."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")


def executar_atualizacao(coletores) -> None:
    """Executa atualização dos dados de uma lista de coletores."""
    for nome, coletor in coletores:
        print(f"🔄 Iniciando atualização de {nome}...")
        caminho = coletor.atualizar_dados()
        if caminho:
            print(f"✅ Atualização concluída para {nome}! CSV em: {caminho}")
        else:
            print(f"❌ Falha na atualização de {nome}.")


def executar_analise(analise) -> Optional[object]:
    """Executa análise estatística e exibe resumo no terminal."""
    print(f"📊 Preparando análise estatística para {analise.__class__.__name__}...")
    df = analise.carregar_dados()
    if df is None:
        print("❌ Não foi possível carregar dados para análise.")
        return None

    analise.analisar_frequencia()
    analise.calcular_atrasos()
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
    analise,
    quantidade: int,
    numeros_por_jogo: int,
    min_pares: int,
    max_consecutivos: int,
    cotas: Optional[str] = None,
) -> Optional[str]:
    """Gera combinações inteligentes e exibe/salva resultados."""
    loteria_nome = analise.__class__.__name__.replace('Analise', '')
    print(f"🎲 Gerando combinações para {loteria_nome}...")
    if analise.carregar_dados() is None:
        print(f"❌ Não foi possível carregar dados para geração de {loteria_nome}.")
        return None

    gerador = GeradorCombinacoes(analise)
    cotas_tuple = None
    if cotas:
        try:
            partes = [int(x) for x in cotas.split(",") if x.strip()]
            if len(partes) == 3:
                cotas_tuple = tuple(partes)
        except Exception:
            print("❌ Formato de cotas inválido. Use: 3,4,2")

    jogos = gerador.gerar_jogos(
        quantidade=quantidade,
        numeros_por_jogo=numeros_por_jogo,
        min_pares=min_pares,
        max_consecutivos=max_consecutivos,
        cotas=cotas_tuple,
    )

    if not jogos:
        print(f"❌ Não foi possível gerar jogos para {loteria_nome} com as regras informadas.")
        return None

    print("🎯 Suas combinações:")
    for idx, jogo in enumerate(jogos, start=1):
        nums = " - ".join(f"{n:02d}" for n in jogo)
        print(f"  Jogo {idx}: {nums}")

    caminho = gerador.salvar_combinacoes(jogos)
    print("✅ Arquivo salvo em:", caminho)
    return caminho


def executar_relatorio(analise) -> None:
    """Gera relatório completo e informa o caminho do arquivo."""
    if analise.carregar_dados() is None:
        print(f"❌ Não foi possível carregar dados para relatório de {analise.__class__.__name__}.")
        return
    rel = GeradorRelatorio(analise)
    caminho = rel.gerar_relatorio_completo()
    print("✅ Relatório salvo em:", caminho)


def executar_completo() -> None:
    """Executa atualização, análise, geração e relatório para todas as loterias."""
    loterias = [
        ("Mega-Sena", ColetaMegaSena(), AnaliseMegaSena(), 5, 6, 2, 3, None),
        ("Lotofácil", ColetaLotofacil(), AnaliseLotofacil(), 5, 15, 5, 6, (6, 5, 4)),
        ("Quina", ColetaQuina(), AnaliseQuina(), 5, 5, 2, 2, None),
    ]

    executar_atualizacao([(nome, coleta) for nome, coleta, *_ in loterias])

    for nome, _, analise, quantidade, numeros, min_pares, max_consecutivos, cotas in loterias:
        print(f"\n📌 Processando {nome}:")
        executar_analise(analise)
        executar_geracao(
            analise=analise,
            quantidade=quantidade,
            numeros_por_jogo=numeros,
            min_pares=min_pares,
            max_consecutivos=max_consecutivos,
            cotas=','.join(str(x) for x in cotas) if cotas else None,
        )
        executar_relatorio(analise)


if __name__ == "__main__":
    configurar_logger()
    parser = argparse.ArgumentParser(
        description=(
            "Sistema completo de análise de loterias e geração de combinações inteligentes."
        )
    )
    parser.add_argument("--atualizar", action="store_true", help="Atualiza dados históricos de Mega-Sena, Lotofácil e Quina")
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

    analise_obj: Optional[object] = None

    if args.atualizar:
        executar_atualizacao([
            ("Mega-Sena", ColetaMegaSena()),
            ("Lotofácil", ColetaLotofacil()),
            ("Quina", ColetaQuina()),
        ])
    if args.analisar:
        analise_obj = executar_analise(AnaliseMegaSena())
    if args.gerar is not None:
        if analise_obj is None:
            analise_obj = AnaliseMegaSena()
        executar_geracao(
            analise=analise_obj,
            quantidade=args.gerar,
            numeros_por_jogo=args.numeros,
            min_pares=args.min_pares,
            max_consecutivos=args.max_consecutivos,
            cotas=args.cotas,
        )
    if args.completo:
        executar_completo()

    if (
        not args.atualizar
        and not args.analisar
        and args.gerar is None
        and not args.completo
    ):
        parser.print_help()
