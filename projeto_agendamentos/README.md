# Projeto de Agendamentos

Este é um projeto de API para agendamentos, feito com FastAPI, SQLAlchemy e PostgreSQL. Tudo roda em Docker, e os testes são feitos com Pytest.

## Como Começar

Para rodar o projeto, você precisa ter o Docker e o Docker Compose instalados.

1.  **Subir os contêineres:**

    ```bash
    docker-compose up --build -d
    ```

    Isso vai construir a imagem da aplicação e iniciar o banco de dados de desenvolvimento (na porta 5432) e o de testes (na porta 5433), além da API.

2.  **Acessar a API:**

    A API estará disponível em `http://localhost:8000`.
    A documentação interativa (Swagger UI) pode ser vista em `http://localhost:8000/docs`.

## Como Rodar os Testes

Para executar os testes, entre no contêiner da aplicação e use o Pytest.

1.  **Entrar no contêiner da aplicação:**

    ```bash
    docker-compose exec app bash
    ```

2.  **Executar os testes:**

    Dentro do contêiner, digite:

    ```bash
    pytest
    ```

    Para sair do contêiner, digite `exit`.

### Isolamento dos Testes

Cada teste roda de forma independente. Isso significa que um teste não interfere no estado do banco de dados para outro teste. Para garantir isso, o banco de dados de testes é limpo e recriado para cada sessão de teste, e as fixtures ajudam a preparar o ambiente necessário para cada teste individualmente.

### Cobertura de Código

Para verificar a cobertura de código dos testes, você pode usar o `pytest-cov`.

1.  **Instalar pytest-cov (se ainda não estiver instalado):**

    ```bash
    pip install pytest-cov
    ```

2.  **Executar os testes com cobertura:**

    Dentro do contêiner, execute:

    ```bash
    pytest --cov=.
    ```

    Isso vai gerar um relatório de cobertura no terminal. Para um relatório HTML, use:

    ```bash
    pytest --cov=. --cov-report=html
    ```

    O relatório HTML será gerado na pasta `htmlcov/`.

projeto revisado para entrega.