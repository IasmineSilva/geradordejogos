from src.analise import AnaliseMegaSena, AnaliseLotofacil, AnaliseQuina
from src.gerador import GeradorCombinacoes
import time
import os

# Gerar Mega-Sena (2 jogos)
print("🎰 Gerando 2 jogos da Mega-Sena...")
analise_mega = AnaliseMegaSena()
analise_mega.carregar_dados()
gerador_mega = GeradorCombinacoes(analise_mega)
jogos_mega = gerador_mega.gerar_jogos(
    quantidade=2,
    numeros_por_jogo=6,
    min_pares=2,
    max_consecutivos=3
)
os.makedirs("combinacoes", exist_ok=True)
timestamp = time.strftime("%Y%m%d_%H%M%S")
with open(f"combinacoes/mega_{timestamp}.txt", "w", encoding="utf-8") as f:
    f.write("🎯 MEGA-SENA - 2 Jogos:\n\n")
    for idx, jogo in enumerate(jogos_mega, start=1):
        numeros_fmt = " - ".join(f"{n:02d}" for n in sorted(jogo))
        f.write(f"  Jogo {idx}: {numeros_fmt}\n")
print(f"✅ Mega-Sena salva em: combinacoes/mega_{timestamp}.txt")
for idx, jogo in enumerate(jogos_mega, start=1):
    print(f"  Jogo {idx}: {' - '.join(f'{n:02d}' for n in sorted(jogo))}")

# Gerar Lotofácil (5 jogos)
print("\n🎰 Gerando 5 jogos da Lotofácil...")
analise_loto = AnaliseLotofacil()
analise_loto.carregar_dados()
gerador_loto = GeradorCombinacoes(analise_loto)
jogos_loto = gerador_loto.gerar_jogos(
    quantidade=5,
    numeros_por_jogo=15,
    min_pares=5,
    max_consecutivos=6,
    cotas=(6, 5, 4)  # 6 quentes, 5 frios, 4 atrasados
)
with open(f"combinacoes/lotofacil_{timestamp}.txt", "w", encoding="utf-8") as f:
    f.write("🎯 LOTOFÁCIL - 5 Jogos:\n\n")
    for idx, jogo in enumerate(jogos_loto, start=1):
        numeros_fmt = " - ".join(f"{n:02d}" for n in sorted(jogo))
        f.write(f"  Jogo {idx}: {numeros_fmt}\n")
print(f"✅ Lotofácil salva em: combinacoes/lotofacil_{timestamp}.txt")
for idx, jogo in enumerate(jogos_loto, start=1):
    print(f"  Jogo {idx}: {' - '.join(f'{n:02d}' for n in sorted(jogo))}")

# Gerar Quina (5 jogos)
print("\n🎰 Gerando 5 jogos da Quina...")
analise_quina = AnaliseQuina()
analise_quina.carregar_dados()
gerador_quina = GeradorCombinacoes(analise_quina)
jogos_quina = gerador_quina.gerar_jogos(
    quantidade=5,
    numeros_por_jogo=5,
    min_pares=2,
    max_consecutivos=2
)
with open(f"combinacoes/quina_{timestamp}.txt", "w", encoding="utf-8") as f:
    f.write("🎯 QUINA - 5 Jogos:\n\n")
    for idx, jogo in enumerate(jogos_quina, start=1):
        numeros_fmt = " - ".join(f"{n:02d}" for n in sorted(jogo))
        f.write(f"  Jogo {idx}: {numeros_fmt}\n")
print(f"✅ Quina salva em: combinacoes/quina_{timestamp}.txt")
for idx, jogo in enumerate(jogos_quina, start=1):
    print(f"  Jogo {idx}: {' - '.join(f'{n:02d}' for n in sorted(jogo))}")

print("\n✨ Todos os jogos foram gerados com sucesso!")
