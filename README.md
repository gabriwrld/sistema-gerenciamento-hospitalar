Vou reescrever o README com um tom mais natural, mantendo todo o conteúdo técnico.

# Sistema de Gerenciamento Hospitalar

Projeto acadêmico de Engenharia de Computação, feito em Python com PostgreSQL. A interface gráfica se conecta ao banco relacional e deixa o usuário gerenciar as informações do hospital, rodar consultas e fazer alterações sem sair da aplicação.

## Tecnologias

* Python
* PostgreSQL
* SQL
* Tkinter, para a interface
* Psycopg2, para a conexão com o banco

## O que o sistema faz

Pela interface dá para inserir, atualizar e consultar registros, além de abrir relatórios. No banco, o projeto usa views, funções, procedimentos armazenados e triggers. Cada perfil de usuário tem as suas permissões.

## Estrutura do projeto

```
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

Python 3, PostgreSQL, pip e Tkinter.

## Instalação

Clone o repositório:

```
git clone https://github.com/SEU-USUARIO/sistema-gerenciamento-hospitalar.git
```

Entre na pasta:

```
cd sistema-gerenciamento-hospitalar
```

Instale as dependências:

```
pip install -r requirements.txt
```

## Configuração do banco de dados

1. Instale e inicie o PostgreSQL.
2. Crie um banco chamado `hospital`.
3. Rode o script `HOSPITALFINAL.sql` nesse banco.
4. Ajuste os dados de conexão da aplicação para o seu ambiente.

## Execução

Com o banco pronto e as dependências instaladas, rode:

```
python3 hospital_app.py
```

## Interface

As capturas de tela vão ficar na pasta `imagens/`.

## Autoria

Projeto acadêmico do curso de Engenharia de Computação, desenvolvido por Gabriela Bezerra.
