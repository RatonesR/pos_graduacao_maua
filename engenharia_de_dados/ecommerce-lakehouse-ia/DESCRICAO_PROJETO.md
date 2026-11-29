# Projeto de Engenharia de Dados: E-commerce Lakehouse com Integração de IA
# Luiz Fernando Rodrigues          19.01358-2
# Guilherme Oliveeri Porto         25.80303-2

## Sobre o projeto

Este projeto foi desenvolvido para a disciplina de Engenharia de Dados e tem como objetivo construir uma estrutura de processamento e armazenamento de dados que permita integrar diferentes fontes de informação, realizar tratamentos e disponibilizar os dados para aplicações de Inteligência Artificial.

A proposta foi utilizar a arquitetura **Data Lakehouse**, combinada com o padrão Medalhão (Bronze, Silver e Gold), para organizar o fluxo de dados desde a ingestão até a disponibilização de conjuntos de dados prontos para análise e utilização por modelos de IA.

O cenário escolhido foi o de uma operação de e-commerce, considerando informações de clientes, pedidos, navegação na plataforma, telemetria logística e avaliações de produtos. A partir dessas fontes, foi desenvolvido um pipeline capaz de centralizar os dados, realizar transformações e gerar bases que podem ser utilizadas em diferentes aplicações.

Toda a estrutura foi executada localmente utilizando Docker Compose. As principais tecnologias utilizadas foram:

- **Apache Airflow 2.10.5:** responsável por orquestrar e acompanhar a execução do pipeline.
- **MinIO:** utilizado como armazenamento de objetos, seguindo o modelo do Amazon S3.
- **PostgreSQL:** utilizado para armazenar os metadados e informações de execução do Airflow.
- **DuckDB:** utilizado para executar consultas analíticas e processar os dados.
- **dbt Core:** utilizado para organizar as transformações SQL, estruturar os modelos de dados e executar testes de qualidade.

A combinação dessas ferramentas permitiu construir um ambiente integrado, no qual cada etapa do processamento possui uma responsabilidade definida.



## Fontes de dados utilizadas

Para simular um cenário mais próximo de uma operação real, o projeto trabalha com quatro fontes de dados diferentes. Cada uma apresenta características próprias, exigindo cuidados específicos durante a ingestão e o tratamento.

### Dados transacionais (OLTP)

A primeira fonte representa os sistemas responsáveis pelo cadastro de clientes e pelo gerenciamento de pedidos, simulando informações provenientes de um ERP e de uma plataforma de vendas.

Os dados são disponibilizados por meio de estruturas como `oltp_clientes_cdc` e `oltp_pedidos_cdc`, utilizando o conceito de CDC (Change Data Capture) para representar alterações realizadas ao longo do tempo.

Por se tratar de uma fonte relacional, os dados possuem estrutura definida e relacionamentos entre entidades. Além disso, existem informações pessoais, como CPF e e-mail, que precisam receber tratamento adequado antes de serem utilizadas nas demais etapas do pipeline.

Outro aspecto importante é a atualização dos registros, principalmente no caso dos pedidos, que podem passar por diferentes estados, como criação, atualização, entrega ou cancelamento.

### Eventos de navegação (Clickstream)

A segunda fonte contém informações sobre o comportamento dos usuários durante a navegação no site ou aplicativo do e-commerce.

Esses dados são representados por eventos, como visualização de páginas, buscas, adição de produtos ao carrinho e abandono de sessões. A origem utilizada no projeto é `stream_clickstream_eventos`.

Por serem eventos gerados durante a interação dos usuários com a plataforma, os dados apresentam uma estrutura semiestruturada, normalmente representada em JSON, e podem ser produzidos em grande volume.

Durante o processamento, é necessário considerar situações como eventos duplicados, informações ausentes e registros recebidos fora da ordem esperada. Essas características podem afetar as análises sobre o comportamento dos clientes e, por isso, precisam ser consideradas nas etapas de limpeza e transformação.

### Dados de IoT e telemetria logística

A terceira fonte representa informações coletadas por sensores utilizados na operação logística, incluindo veículos de entrega e centros de distribuição. Os dados são disponibilizados por meio da fonte `iot_telemetria_frota`.

Entre as informações consideradas estão temperatura, umidade, localização GPS, vibração e status dos veículos ou equipamentos.

Esses dados possuem característica temporal, pois são registrados continuamente ao longo da operação. Por esse motivo, podem apresentar leituras inconsistentes, valores atípicos, falhas de comunicação ou intervalos sem registros.

A utilização dessas informações permite relacionar aspectos da operação logística com a experiência dos clientes, como atrasos nas entregas, possíveis avarias e problemas que podem influenciar a satisfação ou a permanência do consumidor na plataforma.

### Dados textuais (Reviews e atendimento)

A última fonte reúne avaliações de produtos, comentários realizados após a compra e registros de atendimento ao cliente, representados no projeto por `api_documentos_textuais`.

Diferentemente das demais fontes, esses dados são predominantemente textuais e não possuem uma estrutura fixa. Os registros podem conter avaliações em linguagem natural, abreviações, erros de escrita, emojis e caracteres especiais.

Além do conteúdo textual, são considerados alguns metadados, como nota da avaliação, data, identificador do cliente e pedido relacionado.

Essas informações são especialmente importantes para aplicações de processamento de linguagem natural, pois permitem analisar opiniões dos clientes, identificar problemas recorrentes e utilizar os registros como fonte de conhecimento para aplicações baseadas em IA generativa.



## Infraestrutura e serviços utilizados

A infraestrutura do projeto foi definida no arquivo `docker/compose.yml`, permitindo que os serviços sejam executados de maneira integrada e isolada em contêineres.

A utilização do Docker facilita a configuração do ambiente e reduz a necessidade de instalar e configurar individualmente cada ferramenta na máquina.

| Serviço                       | Tecnologia           | Porta       | Descrição                                                                                                      |
|-------------------------------|----------------------|-------------|----------------------------------------------------------------------------------------------------------------|
| `ecommerce_minio`             | MinIO                | 9000 / 9001 | Armazenamento dos dados nas camadas Bronze, Silver e Gold, além do Warehouse.                                  |
| `ecommerce_postgres`          | PostgreSQL 16        | 5432        | Banco de dados utilizado pelo Airflow para armazenar metadados, histórico e informações de execução.           |
| `ecommerce_airflow_init`      | Airflow 2.10.5       | —           | Responsável pela inicialização do Airflow e pelas migrações do banco de metadados.                             |
| `ecommerce_airflow_webserver` | Airflow 2.10.5       | 8080        | Disponibiliza a interface web para acompanhar DAGs, tarefas, logs e execuções.                                 |
| `ecommerce_airflow_scheduler` | Airflow 2.10.5 + dbt | —           | Responsável por agendar e executar as tarefas do pipeline, incluindo os processos de ingestão e transformação. |

O MinIO foi utilizado para armazenar os arquivos de dados em formato Parquet, com compressão Snappy, facilitando a organização e o processamento dos conjuntos de dados.

Já o Airflow é responsável por coordenar as diferentes etapas do pipeline, garantindo que as transformações e processos posteriores sejam executados após a conclusão das tarefas necessárias.

O dbt e o DuckDB trabalham em conjunto nas etapas de transformação, utilizando SQL para organizar os dados e gerar as tabelas analíticas.



## Organização e tratamento dos dados

Para organizar o processamento, foi utilizado o padrão Medalhão, dividido em três camadas: Bronze, Silver e Gold. Essa divisão permite separar os dados conforme seu nível de tratamento e facilita o entendimento do fluxo de processamento.

### Bronze – Dados de origem

A camada Bronze é responsável por armazenar os dados provenientes das fontes originais, mantendo o histórico dos registros ingeridos. A ideia é preservar os dados recebidos para que seja possível realizar novos processamentos posteriormente, caso alguma transformação precise ser alterada.

As ingestões são realizadas pelos scripts localizados em `scripts/`, que abrangem desde a configuração do MinIO até a ingestão das diferentes fontes de dados.

Nesta etapa, foram considerados os seguintes aspectos:

- Armazenamento dos dados sem sobrescrever os registros históricos, seguindo uma abordagem append-only.
- Conversão dos dados para o formato Parquet, utilizando compressão Snappy.
- Organização dos arquivos por data de ingestão, facilitando a localização e o processamento de cada lote.
- Inclusão de informações de controle, como data de ingestão, sistema de origem e versão do esquema.
- Aplicação de hash com salt sobre identificadores pessoais, evitando a exposição direta dessas informações no armazenamento.
- Validação dos dados recebidos utilizando Pandera, verificando se os registros atendem aos requisitos estruturais esperados.

Os arquivos são armazenados nos buckets do MinIO, seguindo uma organização baseada na fonte e na data de ingestão.

Essa camada funciona como o ponto inicial do pipeline e mantém os dados disponíveis para as etapas seguintes.

### Silver – Dados tratados e padronizados

Na camada Silver, os dados passam por processos de limpeza, padronização e validação, deixando de ser apenas registros provenientes das fontes para se tornarem conjuntos de dados mais consistentes e adequados para análise.

As transformações são realizadas utilizando dbt Core e DuckDB, com os modelos SQL organizados em `dbt_project/models/silver/`.

Entre os principais tratamentos realizados estão:

- **`slv_clientes`:** padronização dos campos, tratamento de valores nulos, ajuste dos tipos de dados e remoção de duplicidades, considerando os registros mais recentes provenientes do CDC.
- **`slv_pedidos`:** tratamento das datas, padronização dos status dos pedidos, cálculo de indicadores financeiros e verificação dos relacionamentos com os clientes.
- **`slv_clickstream_telemetria`:** tratamento dos eventos de navegação e dos dados de telemetria, incluindo limpeza de registros, tratamento de valores atípicos e agregações relacionadas a sessões e pedidos.
- **`slv_documentos_nlp`:** limpeza dos textos, remoção de caracteres indesejados, padronização da codificação e associação dos documentos aos respectivos clientes ou pedidos, quando aplicável.

Além das transformações, foram definidos testes de qualidade no arquivo `dbt_project/models/schema.yml`. Esses testes verificam aspectos como valores nulos em campos obrigatórios, duplicidade de registros e integridade entre tabelas relacionadas.

A camada Silver é importante porque evita que problemas presentes nas fontes originais sejam propagados para as análises e modelos de IA.

### Gold – Dados preparados para análise e IA

A camada Gold concentra os dados que já passaram pelos tratamentos anteriores e foram organizados para atender a necessidades analíticas específicas.

Nesta etapa, o objetivo não é apenas limpar os dados, mas também combinar informações de diferentes fontes para gerar conjuntos de dados que possam ser utilizados diretamente em aplicações de negócio ou modelos de Inteligência Artificial.

Os principais modelos desenvolvidos foram:

- **`gold_feature_store_churn`:** reúne informações sobre os clientes, considerando indicadores como recência, frequência de compras, valor médio dos pedidos, comportamento de navegação, abandono de carrinho, cancelamentos e ocorrências relacionadas à logística. Essa base foi estruturada para apoiar modelos de previsão de churn.
- **`gold_rag_base_conhecimento`:** organiza os documentos textuais utilizados na aplicação de RAG, combinando avaliações e registros textuais com informações de contexto, como categoria do produto, nota, sentimento e dados relacionados ao pedido.

Após a criação dos modelos, os dados são exportados em formato Parquet para os buckets `gold` e `warehouse` do MinIO.

Dessa forma, as aplicações que utilizam os dados não precisam acessar diretamente as fontes originais ou depender da execução das transformações a cada consulta.



## Aplicações de Inteligência Artificial

Uma das propostas do projeto foi demonstrar como o trabalho de Engenharia de Dados pode servir de base para aplicações de Inteligência Artificial.

Nesse contexto, foram consideradas duas aplicações principais: previsão de churn de clientes e um assistente de atendimento baseado em RAG.

### Previsão de churn

A primeira aplicação consiste na utilização dos dados processados para identificar clientes que apresentam maior probabilidade de deixar de utilizar a plataforma.

Para esse tipo de problema, foram considerados algoritmos de aprendizado supervisionado, como:

- XGBoost;
- LightGBM;
- Random Forest;
- Regressão Logística.

A utilização desses modelos depende de uma base organizada e com variáveis que representem adequadamente o comportamento dos clientes. Por isso, a camada Gold foi estruturada para reunir informações transacionais, comportamentais e logísticas.

Entre as variáveis consideradas estão indicadores de recência, frequência e valor monetário das compras (RFM), quantidade de eventos relacionados à navegação, comportamento de conversão, cancelamentos e ocorrências logísticas.

Também é importante que os dados respeitem a ordem temporal dos acontecimentos. As variáveis utilizadas para realizar uma previsão devem representar informações disponíveis antes do período em que o churn será identificado, evitando que o modelo tenha acesso indireto ao resultado que deveria prever.

Outro cuidado é a utilização de identificadores pseudonimizados, evitando que informações pessoais sejam utilizadas diretamente como variáveis preditoras.

A estrutura criada permite utilizar os dados tratados para treinamento e avaliação de modelos de classificação, além de facilitar futuras alterações ou experimentos com diferentes algoritmos.

### Assistente de atendimento utilizando RAG

A segunda aplicação é voltada para o atendimento ao cliente, utilizando avaliações de produtos e registros textuais como fonte de conhecimento.

A proposta é utilizar a arquitetura RAG (Retrieval-Augmented Generation), que combina mecanismos de recuperação de informações com modelos de linguagem. Em vez de depender exclusivamente do conhecimento previamente adquirido pelo modelo, a aplicação pode recuperar documentos relevantes e utilizá-los como contexto para gerar respostas.

Nesse processo, os documentos passam por uma etapa de preparação, que inclui limpeza textual, padronização e organização dos metadados.

A base `gold_rag_base_conhecimento` foi estruturada para reunir o conteúdo textual e informações complementares, como categoria do produto, avaliação e status da entrega.

Esses dados podem ser utilizados na geração de embeddings e posteriormente armazenados em uma estrutura de busca vetorial, permitindo localizar documentos com base na similaridade semântica.

A presença de metadados também permite combinar a busca textual com filtros específicos, por exemplo, restringindo os resultados a determinada categoria de produto ou avaliação.

Além disso, a identificação dos documentos e as informações de ingestão permitem acompanhar a origem dos registros e facilitar atualizações futuras da base, sem necessariamente precisar reprocessar todos os documentos existentes.

Essa aplicação demonstra como dados inicialmente armazenados de forma desestruturada podem ser preparados pela Engenharia de Dados e posteriormente utilizados em soluções de IA generativa.



## Orquestração do pipeline com Apache Airflow

O fluxo completo do projeto é controlado por uma DAG do Apache Airflow chamada `ecommerce_lakehouse_ai_pipeline`, definida no arquivo `airflow/dags/dag_ecommerce_lakehouse_e2e.py`.

A DAG foi configurada para execução diária (`@daily`), mas também pode ser iniciada manualmente pela interface do Airflow.

A execução segue uma sequência de etapas, com as ingestões das quatro fontes ocorrendo em paralelo antes de avançar para as transformações.

```text
                 [setup_minio_buckets]
                           |
         -------------------------------------------
         |                 |           |           |
         v                 v           v           v
 [ingest_relacional] [ingest_clickstream] [ingest_iot] [ingest_textos]
         |                 |           |           |
         -------------------------------------------
                           |
                           v
                  [dbt_run_silver_gold]
                           |
                           v
                  [dbt_test_qualidade]
                           |
                           v
              [export_silver_gold_minio]
                           |
                           v
              [consumo_ia_churn_e_rag]
```

As principais etapas da DAG são:

1. **`setup_minio_buckets`:** verifica a existência dos buckets necessários e cria os buckets `bronze`, `silver`, `gold` e `warehouse`, caso ainda não estejam disponíveis.
2. **Ingestão dos dados:** executa os processos responsáveis por buscar os dados das quatro fontes e armazená-los na camada Bronze. Essas tarefas são executadas em paralelo.
3. **`dbt_run_silver_gold`:** executa os modelos de transformação do dbt, construindo as tabelas das camadas Silver e Gold.
4. **`dbt_test_qualidade`:** executa os testes definidos no projeto para verificar a qualidade e a integridade dos dados.
5. **`export_silver_gold_minio`:** disponibiliza os conjuntos de dados processados no MinIO, permitindo que sejam utilizados por outros componentes.
6. **`consumo_ia_churn_e_rag`:** executa a etapa de utilização dos dados nas aplicações de IA, incluindo os processos relacionados à previsão de churn e ao consumo da base de conhecimento para RAG.

Essa organização permite acompanhar o pipeline como um todo, identificar falhas em etapas específicas e verificar o histórico de cada execução diretamente pela interface do Airflow.



## Como executar o projeto

### Pré-requisitos

Para executar o projeto localmente, é necessário ter instalado:

- Docker;
- Docker Compose.

Também é necessário configurar o arquivo `.env` na raiz do projeto, utilizando o `.env.example` como referência.

### Construindo e iniciando os serviços

Na raiz do projeto, execute os comandos abaixo para construir as imagens e iniciar os contêineres:

```bash
docker compose -f docker/compose.yml build
docker compose -f docker/compose.yml up -d
```

O primeiro comando realiza a construção das imagens necessárias, enquanto o segundo inicia os serviços em segundo plano.

### Criando o usuário administrador do Airflow

Na primeira execução, pode ser necessário criar o usuário administrador para acessar a interface do Airflow.

```bash
docker exec ecommerce_airflow_webserver airflow users create \
  --username admin --password admin \
  --firstname Admin --lastname User \
  --role Admin --email admin@example.com
```

Esse comando cria um usuário com permissões administrativas para acessar e gerenciar as DAGs.

### Acessando as interfaces

Após a inicialização dos serviços, as interfaces podem ser acessadas pelos seguintes endereços:

**Apache Airflow**

- URL: http://localhost:8080
- Usuário: `admin`
- Senha: `admin`

Na interface do Airflow, é possível localizar a DAG `ecommerce_lakehouse_ai_pipeline`, ativá-la e iniciar uma execução manual para acompanhar as etapas do pipeline.

**MinIO**

- URL: http://localhost:9001
- Usuário: `lakehouse_admin`
- Senha: `lakehouse_secret_2026`

Na interface do MinIO, é possível visualizar os buckets criados e verificar os arquivos Parquet gerados durante o processamento, acompanhando a organização dos dados nas diferentes camadas.



## Considerações finais

O desenvolvimento deste projeto permitiu trabalhar com diferentes etapas de um pipeline de Engenharia de Dados, desde a ingestão de fontes heterogêneas até a preparação de conjuntos de dados para aplicações analíticas e de Inteligência Artificial.

A utilização da arquitetura Data Lakehouse e do padrão Medalhão ajudou a organizar o fluxo de processamento, separando os dados brutos dos dados tratados e das bases voltadas para consumo. Além disso, o uso do Airflow possibilitou centralizar a orquestração das tarefas, enquanto o dbt e o DuckDB foram utilizados para estruturar e transformar os dados de forma mais organizada.

Outro ponto importante foi a integração de diferentes tipos de dados, incluindo informações relacionais, eventos de navegação, telemetria e textos. Essa combinação permitiu explorar possibilidades que vão além de análises tradicionais, como a identificação de padrões de comportamento de clientes e a utilização de informações textuais em aplicações de IA generativa.

Por fim, o projeto demonstra a importância da Engenharia de Dados na construção de soluções de Inteligência Artificial. Antes de utilizar modelos para realizar previsões ou gerar respostas, é necessário garantir que os dados estejam organizados, consistentes, acessíveis e preparados para atender às necessidades da aplicação. Nesse sentido, o pipeline desenvolvido representa uma estrutura que pode ser ampliada futuramente, tanto para incorporar novas fontes de dados quanto para evoluir as aplicações de IA propostas.
