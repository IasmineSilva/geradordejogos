# Gerador de jogos

# 🎰 Mega-Sena Analyzer & Mega da Virada

Sistema completo em Python para coletar dados históricos da Mega-Sena, analisar estatísticas e gerar combinações inteligentes focadas na Mega da Virada.

## Como Instalar

```bash
python -m pip install -r requirements.txt
```

## Como Usar

- Atualizar dados históricos da API:
```bash
python main.py --atualizar
```

- Gerar análise estatística (frequências, atrasos, padrões):
```bash
python main.py --analisar
```

- Gerar N combinações com 6 números (padrão) e regras:
```bash
python main.py --gerar 5 --numeros 6
```

- Gerar com 8 números por jogo e mínimo de 4 pares:
```bash
python main.py --gerar 3 --numeros 8 --min-pares 4
```

- Executar tudo (atualizar, analisar, gerar e relatório):
```bash
python main.py --completo
```

## Funcionalidades

- Coleta de todos os concursos via API oficial da Caixa
- Salvamento em CSV (dados/megasena.csv)
- Análise de frequência (1-60), atrasos e padrões
- Geração de combinações balanceadas (quentes/frios/atrasados)
- Validação por pares mínimos e consecutivos máximos
- Relatório completo com top 15 e estatísticas
- Saídas amigáveis no terminal com emojis

## Exemplos (saídas esperadas)

- Após `--gerar 5`:
```
🎯 Suas combinações:
	Jogo 1: 03 - 12 - 23 - 34 - 45 - 56
	Jogo 2: 07 - 15 - 28 - 31 - 42 - 59
	...
```

- Após `--analisar`:
```
✅ Análise concluída!
Top 15 quentes: 05, 10, 23, ...
Top 15 frios:   01, 02, 03, ...
Top 15 atrasados: 14, 27, 33, ...

Estatísticas:
- Média de pares: 3.10
- Média de soma: 180.75
- Média de consecutivos: 1.05
```

## Estrutura do Projeto

```
zendesk/
├── src/
│   ├── __init__.py
│   ├── coleta_dados.py
│   ├── analise.py
│   ├── gerador.py
│   └── relatorio.py
├── dados/
│   └── .gitkeep
├── combinacoes/
│   └── .gitkeep
├── main.py
├── requirements.txt
└── README.md
```

- src/coleta_dados.py: Busca API, salva CSV com colunas: concurso, data, numero_1..numero_6.
- src/analise.py: Frequências, atrasos, padrões; getters de top 15.
- src/gerador.py: Geração inteligente com 40% quentes, 30% frios, 30% atrasados.
- src/relatorio.py: Cria relatório TXT com listas e estatísticas.
- main.py: CLI com argparse e emojis.

## Observações

- Fonte de dados: API pública da Caixa Econômica Federal: https://servicebus2.caixa.gov.br/portaldeloterias/api/megasena
- O endpoint raiz retorna o último concurso; os históricos são obtidos por .../megasena/{numero}.
- Tempo de coleta pode variar; o script possui retries e pausa breve para evitar limitações.
- Todos os arquivos usam encoding UTF-8 e mensagens em português.
