#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de automação diária para atualizar loterias e fazer commit automático.
Executa: Mega Sena, Loto Fácil e Quina, gerando novas combinações.
"""

import subprocess
import os
from datetime import datetime
import sys

def executar_comando(comando, descricao):
    """Executa um comando no terminal e retorna o resultado."""
    print(f"\n{'='*60}")
    print(f"🔄 {descricao}")
    print(f"{'='*60}")
    try:
        resultado = subprocess.run(
            comando,
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            capture_output=True,
            text=True,
            timeout=120
        )
        print(resultado.stdout)
        if resultado.stderr:
            print("⚠️  Avisos:", resultado.stderr)
        return resultado.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"❌ Timeout ao executar: {descricao}")
        return False
    except Exception as e:
        print(f"❌ Erro ao executar {descricao}: {e}")
        return False

def fazer_commit(mensagem):
    """Faz commit das alterações no git."""
    print(f"\n{'='*60}")
    print("📝 Fazendo commit das alterações...")
    print(f"{'='*60}")
    
    try:
        # Configurar git
        subprocess.run(
            'git config user.email "manus@manus.im"',
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            check=True
        )
        subprocess.run(
            'git config user.name "Manus AI"',
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            check=True
        )
        
        # Adicionar arquivos
        subprocess.run(
            'git add -A',
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            check=True
        )
        
        # Verificar se há mudanças
        resultado = subprocess.run(
            'git status --porcelain',
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            capture_output=True,
            text=True
        )
        
        if not resultado.stdout.strip():
            print("ℹ️  Nenhuma mudança para fazer commit.")
            return True
        
        # Fazer commit
        subprocess.run(
            f'git commit -m "{mensagem}"',
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            check=True
        )
        
        # Push
        subprocess.run(
            'git push origin main',
            shell=True,
            cwd="/home/ubuntu/geradordejogos",
            check=True
        )
        
        print("✅ Commit realizado com sucesso!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Erro ao fazer commit: {e}")
        return False

def main():
    """Executa a automação diária completa."""
    print("\n" + "="*60)
    print("🎰 AUTOMAÇÃO DIÁRIA - GERADOR DE JOGOS")
    print(f"Data/Hora: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("="*60)
    
    sucesso = True
    
    # Executar Mega Sena
    if not executar_comando(
        "python3 rodar_megasena.py",
        "Atualizando Mega Sena..."
    ):
        sucesso = False
    
    # Executar Loto Fácil
    if not executar_comando(
        "python3 rodar_lotofacil.py",
        "Atualizando Loto Fácil..."
    ):
        sucesso = False
    
    # Executar Quina
    if not executar_comando(
        "python3 rodar_quina.py",
        "Atualizando Quina..."
    ):
        sucesso = False
    
    # Fazer commit
    data_hora = datetime.now().strftime("%d/%m/%Y às %H:%M:%S")
    mensagem = f"🎰 Atualização automática de loterias - {data_hora}"
    
    if not fazer_commit(mensagem):
        sucesso = False
    
    # Resumo final
    print(f"\n{'='*60}")
    if sucesso:
        print("✅ AUTOMAÇÃO CONCLUÍDA COM SUCESSO!")
    else:
        print("⚠️  AUTOMAÇÃO CONCLUÍDA COM AVISOS/ERROS")
    print(f"{'='*60}\n")
    
    return 0 if sucesso else 1

if __name__ == "__main__":
    sys.exit(main())
