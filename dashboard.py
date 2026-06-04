# -*- coding: utf-8 -*-
"""Dashboard interativo para comparação de números gerados com resultados reais."""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from src.comparador import ComparadorLoteria

# Configurações da página
st.set_page_config(
    page_title="🎰 Dashboard de Loterias",
    page_icon="🎰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo customizado
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .acerto-alto {
        color: #28a745;
        font-weight: bold;
    }
    .acerto-medio {
        color: #ffc107;
        font-weight: bold;
    }
    .acerto-baixo {
        color: #dc3545;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Inicializar comparador
comparador = ComparadorLoteria()

# Título principal
st.title("🎰 Dashboard de Análise de Loterias")
st.markdown("Compare seus números gerados com os resultados reais das loterias")

# Sidebar para seleção
st.sidebar.header("⚙️ Configurações")
tipo_loteria = st.sidebar.selectbox(
    "Selecione a loteria:",
    ["mega", "lotofacil", "quina"],
    format_func=lambda x: {
        "mega": "🎯 Mega-Sena",
        "lotofacil": "🎯 Lotofácil",
        "quina": "🎯 Quina"
    }[x]
)

# Definições por loteria
loteria_config = {
    "mega": {
        "nome": "Mega-Sena",
        "numeros": 6,
        "emoji": "💰"
    },
    "lotofacil": {
        "nome": "Lotofácil",
        "numeros": 15,
        "emoji": "🍀"
    },
    "quina": {
        "nome": "Quina",
        "numeros": 5,
        "emoji": "🎪"
    }
}

config = loteria_config[tipo_loteria]

# Obter arquivos recentes e filtrar pelos últimos 7 dias (sem selecionar manualmente)
arquivos_recentes = comparador.obter_arquivos_recentes(tipo_loteria, quantidade=100)

import re

arquivos_semanais = []
hoje = datetime.now()
for f in arquivos_recentes:
    try:
        mtime = datetime.fromtimestamp(os.path.getmtime(f))
        if (hoje - mtime) <= timedelta(days=7):
            arquivos_semanais.append(f)
    except Exception:
        pass

# Se não houver arquivos na semana, volta aos mais recentes (limitando a 5)
if not arquivos_semanais and arquivos_recentes:
    arquivos_semanais = arquivos_recentes[:5]

if arquivos_semanais:
    st.sidebar.write(f"Analisando {len(arquivos_semanais)} arquivo(s) gerados na última semana")

    todos_resultados = []
    def _extrair_data_de_nome(nome: str) -> str:
        # Suporta formatos: prefix_DD-MM-YYYY_HH-MM-SS.txt e prefix_YYYYMMDD_HHMMSS.txt
        m = re.search(r'_(\d{2}-\d{2}-\d{4})_(\d{2}-\d{2}-\d{2})', nome)
        if m:
            return f"{m.group(1)} {m.group(2).replace('-', ':')}"
        m2 = re.search(r'_(\d{8})_(\d{6})', nome)
        if m2:
            try:
                dt = datetime.strptime(m2.group(1) + m2.group(2), '%Y%m%d%H%M%S')
                return dt.strftime('%d-%m-%Y %H:%M:%S')
            except Exception:
                return ''
        return ''

    for arquivo_selecionado in arquivos_semanais:
        resultados = comparador.analisar_arquivo_gerado(tipo_loteria, arquivo_selecionado)
        if not resultados:
            st.warning(f"Arquivo {os.path.basename(arquivo_selecionado)} não pôde ser analisado ou está vazio.")
            continue

        data_legivel = _extrair_data_de_nome(os.path.basename(arquivo_selecionado))
        label_arquivo = os.path.basename(arquivo_selecionado)
        if data_legivel:
            label_arquivo = f"{label_arquivo} ({data_legivel})"
        st.subheader(f"{config['emoji']} {config['nome']} — {label_arquivo}")

        # Resumo do arquivo
        resumo = comparador.gerar_resumo(resultados)
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total de Jogos", f"{resumo.get('total_jogos', 0)}")
        with col2:
            st.metric("Média de Acertos", f"{resumo.get('media_acertos', 0):.1f}", f"{resumo.get('media_percentual', 0):.1f}%")
        with col3:
            st.metric("Máximo Acertos", f"{resumo.get('max_acertos', 0)}", f"{(resumo.get('max_acertos', 0)/config['numeros'])*100:.1f}%")
        with col4:
            st.metric("Jogos com Acertos", f"{resumo.get('jogos_com_acertos', 0)}/{resumo.get('total_jogos', 0)}")

        st.divider()
        st.subheader(f"📊 Detalhes — {os.path.basename(arquivo_selecionado)}")
        for resultado in resultados:
            with st.expander(f"🎲 Jogo {resultado.num_jogo} - {resultado.quantidade_acertos} acertos ({resultado.percentual_acertos:.1f}%)"):
                c1, c2 = st.columns(2)
                with c1:
                    st.write("**Números Gerados:**")
                    numeros_str = " - ".join(f"{n:02d}" for n in resultado.numeros_gerados)
                    st.code(numeros_str, language="text")
                with c2:
                    st.write("**Resultado Real:**")
                    st.write(f"Data: {resultado.data_ultimo_resultado}")
                    numeros_str = " - ".join(f"{n:02d}" for n in resultado.ultimo_resultado)
                    st.code(numeros_str, language="text")

                if resultado.acertos:
                    st.write("**✅ Números que Acertou:**")
                    acertos_str = " - ".join(f"{n:02d}" for n in resultado.acertos)
                    st.markdown(f"<p class='acerto-alto'>{acertos_str}</p>", unsafe_allow_html=True)
                else:
                    st.write("**❌ Nenhum número acertado**")

                naoc = sorted(list(set(resultado.numeros_gerados) - set(resultado.acertos)))
                if naoc:
                    st.write("**❌ Números que errou:**")
                    naoc_str = " - ".join(f"{n:02d}" for n in naoc)
                    st.markdown(f"<p class='acerto-baixo'>{naoc_str}</p>", unsafe_allow_html=True)

                perdidos = sorted(list(set(resultado.ultimo_resultado) - set(resultado.numeros_gerados)))
                if perdidos:
                    perd_str = " - ".join(f"{n:02d}" for n in perdidos)
                    st.info(f"Estes números saíram, mas você não os gerou: {perd_str}")

        todos_resultados.extend(resultados)

    # Estatísticas gerais combinadas
    if todos_resultados:
        st.divider()
        st.subheader("📈 Estatísticas Gerais (últimos arquivos analisados)")
        tab1, tab2, tab3 = st.tabs(["Distribuição de Acertos", "Análise Detalhada", "Tabela Completa"])
        with tab1:
            acertos_por_jogo = [r.quantidade_acertos for r in todos_resultados]
            df_chart = pd.DataFrame({'Jogo': [f'Jogo {i+1}' for i in range(len(todos_resultados))], 'Acertos': acertos_por_jogo})
            st.bar_chart(df_chart.set_index('Jogo'))
        with tab2:
            percentuais = [r.percentual_acertos for r in todos_resultados]
            df_percent = pd.DataFrame({'Jogo': [f'Jogo {i+1}' for i in range(len(todos_resultados))], 'Percentual': percentuais})
            st.line_chart(df_percent.set_index('Jogo'))
        with tab3:
            dados_tabela = []
            for r in todos_resultados:
                dados_tabela.append({
                    'Jogo': r.num_jogo,
                    'Acertos': r.quantidade_acertos,
                    'Percentual': f"{r.percentual_acertos:.1f}%",
                    'Números Gerados': " - ".join(f"{n:02d}" for n in r.numeros_gerados),
                    'Acertos Lista': " - ".join(f"{n:02d}" for n in r.acertos) if r.acertos else "Nenhum"
                })
            df_tabela = pd.DataFrame(dados_tabela)
            st.dataframe(df_tabela, width='stretch')
else:
    st.warning(f"Nenhum arquivo de combinações encontrado para {config['nome']} na última semana.")
    st.info("Execute `python gerar_jogos.py` para gerar combinações.")

# Footer
st.divider()
st.markdown(
    """
    <div style='text-align: center; color: gray; margin-top: 50px;'>
        <p>🎰 Dashboard de Análise de Loterias | Última atualização: """ + datetime.now().strftime("%d/%m/%Y %H:%M:%S") + """</p>
    </div>
    """,
    unsafe_allow_html=True
)
