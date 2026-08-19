# Tech Challenge - Fase 3 | PNAD-COVID

Eu construí esta solução para apoiar um hospital no planejamento de um novo surto de COVID-19. A análise usa os microdados oficiais da PNAD-COVID/IBGE de setembro, outubro e novembro de 2020, organiza uma camada analítica e entrega indicadores para decisão.

## Resultado do projeto

Eu processei 1.149.197 registros e apliquei o peso amostral `V1032` em todas as proporções. No recorte analisado, os principais achados foram:

| Indicador | Set/2020 | Out/2020 | Nov/2020 |
|---|---:|---:|---:|
| Pessoas com algum dos cinco sintomas selecionados | 2,37% | 2,04% | 2,24% |
| Pessoas que fizeram teste para coronavírus | 10,41% | 12,15% | 13,53% |
| Isolamento intenso | 56,96% | 50,82% | 48,74% |
| Pessoas em domicílios com auxílio emergencial | 50,27% | 48,65% | 47,23% |
| Pessoas em domicílios que solicitaram empréstimo | 8,25% | 9,07% | 9,74% |

Em novembro, a faixa de 60 anos ou mais apresentou 21,49% de internação entre respostas elegíveis, contra 5,38% entre 18 e 39 anos. Eu uso este sinal para priorizar leitos, fluxos de triagem e comunicação preventiva voltados ao público mais vulnerável.

## Estrutura que eu preparei

```text
tech_challenge_pnad_covid/
├── app/                       # Dashboard Streamlit em PT-BR
├── data/
│   ├── processed/             # Camada analítica gerada localmente e ignorada pelo Git
│   ├── exports/               # Indicadores agregados gerados localmente e ignorados pelo Git
│   └── public/                # Indicadores agregados pequenos, versionados para o Streamlit
├── docs/                      # Dicionário selecionado e decisões metodológicas
├── sql/                       # Consultas para BigQuery
├── src/                       # ETL, métricas e carregamento em nuvem
├── tests/                     # Testes automatizados
├── requirements.txt           # Dependências Python
└── README.md                  # Este guia
```

Eu mantenho os arquivos originais `Microdados` e `Documentação` fora desta pasta do projeto e fora do versionamento. Assim, o repositório fica leve, reproduzível e seguro para publicar no GitHub.

## Arquitetura de dados em nuvem

Eu proponho usar o BigQuery como banco de dados em nuvem. O fluxo é:

```text
Microdados PNAD-COVID (.zip)
        ↓
ETL em pandas por lotes
        ↓
Camada analítica em CSV
        ↓
BigQuery: pnad_covid.analitica
        ↓
Consultas SQL e dashboard Streamlit
```

Eu uso o CSV analítico local como etapa reproduzível. O comando de carga cria o dataset, substitui a tabela da execução anterior e preserva os dados brutos sem alteração. Para um ambiente produtivo, eu armazenaria o arquivo processado em um bucket do Cloud Storage antes da carga no BigQuery e agendaria o pipeline.

## Como eu construí a solução

1. Eu li o enunciado e os dicionários do IBGE antes de selecionar as variáveis.
2. Eu escolhi três meses consecutivos e recentes na base disponível: setembro, outubro e novembro de 2020.
3. Eu limitei a seleção a 20 variáveis do questionário, cobrindo população, sintomas, acesso à saúde, comportamento, trabalho, auxílio e proteção.
4. Eu li os ZIPs, transformei os códigos em categorias compreensíveis e criei indicadores derivados.
5. Eu apliquei `V1032` como peso de pessoa para calcular proporções populacionais.
6. Eu gerei resumos mensais, por UF, por faixa etária e por sintoma.
7. Eu criei consultas SQL para BigQuery, dashboard, testes, apresentação e roteiro de vídeo.

## Instalação completa

Eu executo os comandos abaixo no PowerShell, partindo da pasta do projeto.

```powershell
cd "C:\\FIAP\\Fase 03\\tech_challenge_pnad_covid"
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Se o PowerShell bloquear a ativação do ambiente virtual, eu executo uma única vez no terminal aberto como usuária:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Execução completa

Eu confirmo que a pasta `Microdados` está no mesmo nível da pasta do projeto e então executo:

```powershell
cd "C:\FIAP\Fase 03\tech_challenge_pnad_covid"
.\.venv\Scripts\Activate.ps1
python -m src.etl --dados-dir "..\Microdados"
python -m src.gerar_metricas
python -m src.preparar_publicacao
```

Ao terminar, eu encontro os arquivos em `data/processed/` e `data/exports/`. Esses arquivos não entram no Git por conterem resultados derivados dos microdados.

## Testes

Eu executo os testes de transformação e de ponderação desta forma:

```powershell
cd "C:\FIAP\Fase 03\tech_challenge_pnad_covid"
.\.venv\Scripts\Activate.ps1
python -m unittest discover -s tests -v
```

## Dashboard

Eu inicio a interface em português do Brasil com:

```powershell
cd "C:\FIAP\Fase 03\tech_challenge_pnad_covid"
.\.venv\Scripts\Activate.ps1
streamlit run app\app.py
```

Eu uso os filtros de mês, UF e idade para explorar sintomas, testagem, isolamento e disponibilidade de máscaras. O dashboard deixa claro que os indicadores são estimativas populacionais e não diagnósticos individuais.

### Publicação no Streamlit Community Cloud

Eu não envio `Microdados/`, `data/processed/` nem `data/exports/` para o GitHub. Para o app funcionar quando publicado, eu versiono apenas os arquivos pequenos de `data/public/`, que contêm indicadores agregados já calculados. O app detecta automaticamente a ausência da camada completa e abre em **modo de publicação**.

Nesse modo, eu consigo explorar mês e UF sem expor os microdados. Para usar o filtro individual de idade e baixar recortes de registros, eu executo o app localmente após o ETL ou uso a tabela no BigQuery.

Sempre que eu recalcular os indicadores, eu executo `python -m src.preparar_publicacao` antes de publicar. Esse comando atualiza somente quatro arquivos CSV pequenos, próprios para o repositório.

No Streamlit Community Cloud, eu escolho o repositório, a branch principal e informo `app/app.py` como arquivo principal quando `tech_challenge_pnad_covid` for a raiz do repositório. Se eu mantiver essa pasta dentro de outro repositório, eu informo `tech_challenge_pnad_covid/app/app.py`. A própria plataforma instala as dependências listadas em `requirements.txt`; por isso, eu confirmo que a pasta `data/public/` foi enviada ao GitHub junto com o código.

### Compatibilidade do PyArrow

Eu fixei `streamlit==1.60.0` e `pyarrow==23.0.1` para que a instalação use pacotes binários prontos, sem tentar compilar o PyArrow no ambiente da nuvem. Se eu tiver criado o app com uma versão de Python diferente, eu seleciono Python 3.12 em **Advanced settings** ao fazer uma nova implantação. Depois de atualizar o `requirements.txt`, eu faço o push do arquivo e aguardo o redeploy automático.

Antes de criar ou atualizar a implantação, eu publico o código e os indicadores agregados com os comandos abaixo. Eu ajusto `main` caso a minha branch principal tenha outro nome.

```powershell
git add app/app.py data/public/ src/preparar_publicacao.py tests/test_publicacao.py README.md .gitignore
git commit -m "Adiciona indicadores públicos ao dashboard"
git push origin main
```

## Carga no BigQuery

Eu crio um projeto no Google Cloud, habilito a API do BigQuery e disponibilizo uma credencial de conta de serviço com permissão para criar dataset e carregar tabelas. Depois, eu executo:

```powershell
cd "C:\
\FIAP\Fase 03\tech_challenge_pnad_covid"
.\.venv\Scripts\Activate.ps1
$env:GOOGLE_APPLICATION_CREDENTIALS="C:\caminho\para\minha-chave-de-servico.json"
python -m src.carregar_bigquery --projeto "SEU_PROJETO_GCP" --dataset "pnad_covid" --tabela "analitica" --localizacao "US"
```

Eu substituo `SEU_PROJETO_GCP` e o caminho da chave pelos meus valores. Depois da carga, eu substituo `SEU_PROJETO` pelas informações do meu ambiente nos arquivos `sql/01_indicadores_hospitalares.sql` e `sql/02_priorizacao_territorial.sql` e os executo no console do BigQuery.

## Bibliotecas que eu utilizei

| Biblioteca | Uso na solução |
|---|---|
| `pandas` | Leitura dos CSVs compactados, transformação e agregações ponderadas. |
| `streamlit` | Interface interativa em PT-BR. |
| `plotly` | Gráficos interativos do dashboard. |
| `google-cloud-bigquery` | Criação do dataset e carga da tabela analítica em nuvem. |
| `pyarrow` | Suporte de tipos para integração analítica com BigQuery. |
| `unittest` | Testes automatizados nativos do Python. |

## Limites e cuidados que eu adotei

Eu trato a PNAD-COVID como pesquisa amostral: as estimativas descrevem a população com base na amostra ponderada e não permitem diagnosticar indivíduos nem inferir causalidade. As perguntas sobre auxílio, empréstimo e máscaras são do domicílio e podem se repetir entre moradores; por isso eu reporto a proporção de pessoas que vivem em domicílios com aquela característica, e não a proporção de domicílios. Eu não somo o valor de auxílio emergencial como total nacional, porque isso poderia duplicar valores informados no nível do domicílio.

Para a internação, eu considero somente as respostas elegíveis com situação válida de internação. Para sintomas, testagem, trabalho e isolamento, eu retiro respostas ignoradas ou não aplicáveis do denominador de cada indicador.

## Recomendações para o hospital

Eu recomendo manter um painel de alerta com sintomas, testagem, isolamento e risco por idade/UF; reservar capacidade flexível de internação e equipe respiratória para pessoas idosas; ampliar triagem e acesso ao teste em territórios com sinais de sintomas elevados; usar teleatendimento e comunicação preventiva quando o isolamento cair; e combinar a estratégia clínica com apoio social, pois o trabalho, o auxílio e o crédito influenciam a capacidade de aderir às medidas de proteção.

## Fonte

Eu usei os microdados e os dicionários disponibilizados na pasta do desafio, originalmente produzidos pelo [IBGE - PNAD COVID-19](https://covid19.ibge.gov.br/pnad-covid/).
