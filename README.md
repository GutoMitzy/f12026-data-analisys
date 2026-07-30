# 🏎️ F1 Data Analysis & Visualization Suite

Um conjunto de scripts em Python projetado para processar, analisar e visualizar dados de telemetria e corridas da Fórmula 1. O projeto oferece visões detalhadas sobre ritmo de corrida, gerenciamento de pneus, evolução de posições e impacto ambiental no desempenho dos pilotos.

---

## 📌 Funcionalidades

- **Análise de Ritmo de Corrida (Violin & Swarm Plot):** Exibe a distribuição dos tempos de volta de todos os pilotos combinada com os compostos de pneus utilizados (*Soft*, *Medium*, *Hard*, *Intermediate*, *Wet*).
- **Gráfico de Evolução de Posições:** Acompanha a variação de posição de cada piloto volta a volta, diferenciando companheiros de equipe com estilos de linha distintos.
- **Estratégia de Pneus e Pit Stops:** Gera um mapa horizontal de barras mostrando a duração de cada *stint* e os compostos de pneus empregados na corrida.
- **Correlação Clima vs. Desempenho:** Calcula a matriz de correlação de Pearson e exibe um mapa de calor relacionando a temperatura da pista (`wTT`) e o tempo de volta (`time`) de um piloto específico.

---

## 🛠️ Tecnologias e Bibliotecas

- **Python 3.x**
- **Pandas:** Manipulação, filtragem e limpeza de dados.
- **NumPy:** Suporte a operações numéricas.
- **Matplotlib:** Construção e customização da estrutura dos gráficos.
- **Seaborn:** Visualizações estatísticas avançadas (*Heatmaps*, *Violin Plots*, *Swarm Plots*).
- **Plotly Express:** Visualizações interativas (suporte opcional/expansão).

---

## 📂 Estrutura Esperada do Projeto

Para garantir que os módulos sejam importados corretamente, mantenha a seguinte estrutura de arquivos:

```text
├── data/
│   └── f1data.py          # Funções de carregamento (load_data_driver, load_data_track, etc.)
├── resources/
│   ├── driver_colors.py   # Mapeamento de cores oficiais/customizadas dos pilotos
│   └── compound_colors.py # Mapeamento de cores dos compostos de pneus
├── main.py                # Código principal com as funções de visualização
└── README.md
