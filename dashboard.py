# -*- coding: utf-8 -*-
"""Dashboard interativo para comparação de números gerados com resultados reais."""

import streamlit as st
import pandas as pd
from datetime import datetime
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

# Obter arquivos recentes
arquivos_recentes = comparador.obter_arquivos_recentes(tipo_loteria, quantidade=5)

if arquivos_recentes:
    # Permitir seleção do arquivo
    arquivos_nomes = [os.path.basename(f) for f in arquivos_recentes]
    arquivo_selecionado_idx = st.sidebar.selectbox(
        "Selecione o arquivo de combinações:",
        range(len(arquivos_recentes)),
        format_func=lambda i: arquivos_nomes[i]
    )
    arquivo_selecionado = arquivos_recentes[arquivo_selecionado_idx]
    
    # Analisar arquivo
    resultados = comparador.analisar_arquivo_gerado(tipo_loteria, arquivo_selecionado)
    
    if resultados:
        # Título da loteria
        st.subheader(f"{config['emoji']} {config['nome']}")
        st.markdown(f"Arquivo: **{os.path.basename(arquivo_selecionado)}**")
        
        # Resumo geral
        resumo = comparador.gerar_resumo(resultados)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total de Jogos",
                f"{resumo['total_jogos']}"
            )
        
        with col2:
            st.metric(
                "Média de Acertos",
                f"{resumo['media_acertos']:.1f}",
                f"{resumo['media_percentual']:.1f}%"
            )
        
        with col3:
            st.metric(
                "Máximo Acertos",
                f"{resumo['max_acertos']}",
                f"{(resumo['max_acertos']/config['numeros'])*100:.1f}%"
            )
        
        with col4:
            st.metric(
                "Jogos com Acertos",
                f"{resumo['jogos_com_acertos']}/{resumo['total_jogos']}"
            )
        
        # Separador
        st.divider()
        
        # Detalhes de cada jogo
        st.subheader("📊 Detalhes de Cada Jogo")
        
        for resultado in resultados:
            with st.expander(
                f"🎲 Jogo {resultado.num_jogo} - {resultado.quantidade_acertos} acertos "
                f"({resultado.percentual_acertos:.1f}%)"
            ):
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Números Gerados:**")
                    numeros_str = " - ".join(f"{n:02d}" for n in resultado.numeros_gerados)
                    st.code(numeros_str, language="text")
                
                with col2:
                    st.write("**Resultado Real:**")
                    st.write(f"Data: {resultado.data_ultimo_resultado}")
                    numeros_str = " - ".join(f"{n:02d}" for n in resultado.ultimo_resultado)
                    st.code(numeros_str, language="text")
                
                # Acertos destacados
                if resultado.acertos:
                    st.write("**✅ Números que Acertou:**")
                    acertos_str = " - ".join(f"{n:02d}" for n in resultado.acertos)
                    st.markdown(f"<p class='acerto-alto'>{acertos_str}</p>", unsafe_allow_html=True)
                else:
                    st.write("**❌ Nenhum número acertado**")
                
                # Gráfico de comparação
                col1, col2 = st.columns(2)
                with col1:
                    # Números gerados mas não acertou
                    nao_acertou = sorted(list(set(resultado.numeros_gerados) - set(resultado.acertos)))
                    if nao_acertou:
                        st.write("**❌ Números que errou:**")
                        nao_acertou_str = " - ".join(f"{n:02d}" for n in nao_acertou)
                        st.markdown(f"<p class='acerto-baixo'>{nao_acertou_str}</p>", unsafe_allow_html=True)
                
                with col2:
                    # Números que não foram gerados mas saíram no resultado
                    perdidos = sorted(list(set(resultado.ultimo_resultado) - set(resultado.numeros_gerados)))
                    if perdidos:
                        st.write("**🎯 Números que perdeu:**")
                        perdidos_str = " - ".join(f"{n:02d}" for n in perdidos)
                        st.info(f"Estes números saíram, mas você não os gerou: {perdidos_str}")
        
        # Estatísticas resumidas
        st.divider()
        st.subheader("📈 Estatísticas Gerais")
        
        tab1, tab2, tab3 = st.tabs(["Distribuição de Acertos", "Análise Detalhada", "Tabela Completa"])
        
        with tab1:
            # Gráfico de acertos
            acertos_por_jogo = [r.quantidade_acertos for r in resultados]
            df_chart = pd.DataFrame({
                'Jogo': [f'Jogo {i+1}' for i in range(len(resultados))],
                'Acertos': acertos_por_jogo
            })
            st.bar_chart(df_chart.set_index('Jogo'))
        
        with tab2:
            # Análise em percentuais
            percentuais = [r.percentual_acertos for r in resultados]
            df_percent = pd.DataFrame({
                'Jogo': [f'Jogo {i+1}' for i in range(len(resultados))],
                'Percentual': percentuais
            })
            st.line_chart(df_percent.set_index('Jogo'))
        
        with tab3:
            # Tabela completa
            dados_tabela = []
            for r in resultados:
                dados_tabela.append({
                    'Jogo': r.num_jogo,
                    'Acertos': r.quantidade_acertos,
                    'Percentual': f"{r.percentual_acertos:.1f}%",
                    'Números Gerados': " - ".join(f"{n:02d}" for n in r.numeros_gerados),
                    'Acertos': " - ".join(f"{n:02d}" for n in r.acertos) if r.acertos else "Nenhum"
                })
            
            df_tabela = pd.DataFrame(dados_tabela)
            st.dataframe(df_tabela, use_container_width=True)
    else:
        st.error("Não foi possível analisar o arquivo selecionado.")
else:
    st.warning(f"Nenhum arquivo de combinações encontrado para {config['nome']}")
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
