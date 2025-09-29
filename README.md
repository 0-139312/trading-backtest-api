# API de Backtesting de Estratégias de Trading

![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker)
![Pytest](https://img.shields.io/badge/Pytest-0A9EDC?style=for-the-badge&logo=pytest)

## Descrição do Projeto

Este projeto consiste em uma API REST desenvolvida em Python para executar simulações (backtests) de estratégias de trading do tipo *trend following*. O sistema busca dados históricos de ações do Yahoo Finance, utiliza o framework **Backtrader** como motor de backtesting e persiste todos os dados e resultados em um banco de dados **PostgreSQL** orquestrado com Docker.

Este projeto foi desenvolvido como um case técnico para uma posição de Desenvolvedor Python Júnior.

## Principais Funcionalidades

- **API RESTful**: Endpoints para disparar e consultar resultados de backtests.
- **Backtesting com Backtrader**: Utiliza um motor de backtesting robusto para simular o desempenho das estratégias.
- **Dados Históricos**: Integração com a biblioteca `yfinance` para coleta de dados OHLCV.
- **Persistência de Dados**: Armazenamento de configurações, dados de mercado e resultados em um banco de dados PostgreSQL.
- **Gestão de Risco**: Implementação de regras de dimensionamento de posição (position sizing) e stop loss dinâmico baseado em ATR.
- **Arquitetura Modular**: Código organizado em um monolito modular para clareza e manutenibilidade.
- **Rotinas Automatizadas**: Script para atualização diária dos dados de mercado.
- **Testes Automatizados**: Testes de unidade com `pytest` para garantir a qualidade do código core.
- **Análise Visual**: Notebook Jupyter com `plotly` para visualização interativa dos resultados dos backtests.

## Tecnologias Utilizadas

- **Backend**: FastAPI, Uvicorn
- **Banco de Dados**: PostgreSQL, SQLAlchemy, Alembic
- **Data & Backtesting**: Backtrader, yfinance, Pandas, NumPy
- **Validação de Dados**: Pydantic v2
- **Testes**: Pytest, pytest-cov
- **Containerização**: Docker, Docker Compose
- **Análise e Visualização**: JupyterLab, Plotly

## Como Rodar o Projeto

Siga os passos abaixo para configurar e executar o ambiente de desenvolvimento localmente.

### Pré-requisitos

- [Python 3.11](https://www.python.org/downloads/)
- [Docker](https://www.docker.com/products/docker-desktop/) e Docker Compose
- [Git](https://git-scm.com/)

### Instalação e Execução

1.  **Clone o repositório:**
    git clone [URL_DO_SEU_REPOSITORIO_GIT]
    cd nome-da-pasta-do-projeto

2.  **Crie e configure o arquivo de ambiente:**
    Copie o arquivo de exemplo `.env.example` para um novo arquivo chamado `.env`.
    # No Windows (PowerShell)
    copy .env.example .env

    # No Linux/macOS
    cp .env.example .env

3.  **Crie e ative o ambiente virtual:**
    # Crie o venv usando Python 3.11
    py -3.11 -m venv venv

    # Ative o venv
    # No Windows (PowerShell)
    .\venv\Scripts\Activate.ps1
    # No Linux/macOS
    source venv/bin/activate

4.  **Instale as dependências:**
    pip install -r requirements.txt

5.  **Inicie o banco de dados com Docker:**
    Certifique-se de que o Docker Desktop está em execução e rode o comando:
    docker compose up -d

6.  **Aplique as migrações do banco de dados:**
    Este comando criará todas as tabelas necessárias.
    python -m alembic upgrade head

7.  **Inicie a API:**
    uvicorn app.main:app --reload

8.  **Acesse a documentação interativa:**
    Abra seu navegador e vá para [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

### Rodando os Testes

Para executar os testes automatizados e ver o relatório de cobertura, use os comandos:
# Rodar os testes
python -m pytest

# Rodar os testes e gerar o relatório de cobertura
python -m pytest --cov=app