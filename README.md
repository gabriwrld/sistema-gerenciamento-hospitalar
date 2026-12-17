# Sistema de Gerenciamento Hospitalar

Sistema de gerenciamento hospitalar desenvolvido com Python e PostgreSQL, como projeto acadêmico de Engenharia de Computação.

A aplicação integra uma interface gráfica em Python a um banco de dados relacional PostgreSQL, permitindo o gerenciamento de informações hospitalares e a execução de consultas e operações no banco.

## Tecnologias utilizadas

- Python
- PostgreSQL
- SQL
- Tkinter
- Psycopg2

## Funcionalidades

- Interface gráfica para interação com o sistema.
- Gerenciamento de informações hospitalares.
- Consultas ao banco de dados.
- Operações de inserção, atualização e consulta de registros.
- Visualização de relatórios.
- Utilização de views, funções, procedimentos armazenados e triggers.
- Controle de permissões por perfil de usuário.

## Estrutura do projeto

```text
sistema-gerenciamento-hospitalar/
├── HOSPITALFINAL.sql
├── hospital_app.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
└── imagens/
```

## Pré-requisitos

- Python 3
- PostgreSQL
- Pip
- Tkinter

## Instalação

Clone o repositório:

```bash
git clone https://github.com/SEU-USUARIO/sistema-gerenciamento-hospitalar.git
```

Entre na pasta:

```bash
cd sistema-gerenciamento-hospitalar
```

Instale as dependências:

```bash
pip install -r requirements.txt
```

## Configuração do banco de dados

1. Instale e inicie o PostgreSQL.
2. Crie o banco de dados chamado `hospital`.
3. Execute o script `HOSPITALFINAL.sql` no PostgreSQL.
4. Configure os dados de conexão conforme as definições da aplicação.

## Execução

Após configurar o banco de dados e instalar as dependências, execute:

```bash
python3 hospital_app.py
```

## Interface do sistema

As capturas de tela da aplicação serão disponibilizadas na pasta `imagens/`.

## Autoria

Projeto acadêmico desenvolvido no curso de Engenharia de Computação.

**Gabriela Bezerra**
