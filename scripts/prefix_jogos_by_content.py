#!/usr/bin/env python3
# Detecta tipo dos arquivos 'jogos_*.txt' pelo conteúdo e renomeia para prefixar com 'mega_', 'quina_' ou 'lotofacil_'.
import os
from src.comparador import ComparadorLoteria

pasta = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'combinacoes')
if not os.path.isdir(pasta):
    print('Pasta combinacoes/ não encontrada:', pasta)
    raise SystemExit(1)

comparador = ComparadorLoteria()

mapeados = []
for nome in os.listdir(pasta):
    if not nome.startswith('jogos_'):
        continue
    antigo = os.path.join(pasta, nome)
    jogos = comparador.extrair_numeros_do_arquivo(antigo)
    if not jogos:
        print('Arquivo sem jogos ou não reconhecido:', nome)
        continue
    primeiros = jogos[0]
    tamanho = len(primeiros)
    prefix = None
    if tamanho == 6:
        prefix = 'mega'
    elif tamanho == 15:
        prefix = 'lotofacil'
    elif tamanho == 5:
        prefix = 'quina'
    else:
        print(f'Não foi possível inferir tipo pelo tamanho ({tamanho}) em {nome}')
        continue

    novo_nome = nome.replace('jogos_', prefix + '_', 1)
    novo = os.path.join(pasta, novo_nome)
    if os.path.exists(novo):
        print('Destino já existe, pulando:', novo_nome)
        continue
    os.rename(antigo, novo)
    mapeados.append((nome, novo_nome))

print('\nRenomeações efetuadas:')
for o, n in mapeados:
    print(f"{o} -> {n}")
if not mapeados:
    print('Nenhuma renomeação realizada.')
