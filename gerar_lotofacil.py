from src.analise import AnaliseLotofacil
from src.gerador import GeradorCombinacoes
import time
import os


def main() -> None:
    print("🎰 Gerando 5 jogos da Lotofácil...")
    analise_loto = AnaliseLotofacil()
    if analise_loto.carregar_dados() is None:
        print("❌ Não foi possível carregar dados da Lotofácil.")
        return

    gerador_loto = GeradorCombinacoes(analise_loto)
    jogos_loto = gerador_loto.gerar_jogos(
        quantidade=5,
        numeros_por_jogo=15,
        min_pares=5,
        max_consecutivos=6,
        cotas=(6, 5, 4),
    )

    os.makedirs("combinacoes", exist_ok=True)
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    caminho = f"combinacoes/lotofacil_{timestamp}.txt"

    with open(caminho, "w", encoding="utf-8") as f:
        f.write("🎯 LOTOFÁCIL - 5 Jogos:\n\n")
        for idx, jogo in enumerate(jogos_loto, start=1):
            numeros_fmt = " - ".join(f"{n:02d}" for n in sorted(jogo))
            f.write(f"  Jogo {idx}: {numeros_fmt}\n")

    print(f"✅ Lotofácil salva em: {caminho}")
    for idx, jogo in enumerate(jogos_loto, start=1):
        print(f"  Jogo {idx}: {' - '.join(f'{n:02d}' for n in sorted(jogo))}")

    print("\n✨ Lotofácil gerada com sucesso!")


if __name__ == "__main__":
    main()
