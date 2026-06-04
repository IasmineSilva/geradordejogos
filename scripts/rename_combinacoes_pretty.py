# Script para renomear arquivos em combinacoes/ para formato mais legível
import os
import re
from datetime import datetime

pasta = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'combinacoes')
if not os.path.isdir(pasta):
    print('Pasta combinacoes/ não encontrada:', pasta)
    raise SystemExit(1)

padrao = re.compile(r"(?P<prefix>[a-zA-Z0-9]+)_(?P<date>\d{8})_(?P<time>\d{6})\.txt$")

mapeamentos = []
for nome in os.listdir(pasta):
    if nome == '.gitkeep':
        continue
    m = padrao.match(nome)
    if not m:
        continue
    prefix = m.group('prefix')
    date_str = m.group('date')
    time_str = m.group('time')
    try:
        dt = datetime.strptime(date_str + time_str, '%Y%m%d%H%M%S')
    except Exception:
        # Tentar apenas data parse
        try:
            dt_date = datetime.strptime(date_str, '%Y%m%d')
            dt = dt_date
        except Exception:
            print('Não foi possível parsear data/tempo para', nome)
            continue

    novo_nome = f"{prefix}_{dt.strftime('%d-%m-%Y')}_{dt.strftime('%H-%M-%S')}.txt"
    caminho_antigo = os.path.join(pasta, nome)
    caminho_novo = os.path.join(pasta, novo_nome)

    # Evitar sobrescrever: se existir, acrescentar sufixo
    if os.path.exists(caminho_novo):
        base, ext = os.path.splitext(novo_nome)
        i = 1
        while True:
            candidato = f"{base}_{i}{ext}"
            if not os.path.exists(os.path.join(pasta, candidato)):
                caminho_novo = os.path.join(pasta, candidato)
                novo_nome = candidato
                break
            i += 1

    os.rename(caminho_antigo, caminho_novo)
    mapeamentos.append((nome, novo_nome))

print('Renomeações realizadas:')
for old, new in mapeamentos:
    print(f"{old} -> {new}")

if not mapeamentos:
    print('Nenhum arquivo renomeado.')
