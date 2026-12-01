# Tandem UFSCar — Sistema de Tandem Linguístico

Projeto final da disciplina **Tópicos em Bancos de Dados e Engenharia de Software** (UFSCar).

Muitos estudantes brasileiros e internacionais da UFSCar querem praticar idiomas, mas procuram parceiros em grupos de WhatsApp. O **Tandem UFSCar** é um programa de terminal ligado a um banco **PostgreSQL**: você informa **seu nome** e o **idioma que quer aprender**, e o programa mostra quem pode te ensinar (e-mail, curso, nível, horários livres, horários em comum e se a troca é recíproca). Também é possível cadastrar estudantes, idiomas, horários e marcar encontros.

## Menu do programa

```
========== TANDEM UFSCar ==========
 1 - Buscar parceiro para aprender um idioma
 2 - Cadastrar estudante
 3 - Adicionar idioma a um estudante
 4 - Adicionar horário livre
 5 - Marcar encontro
 6 - Listar estudantes
 7 - Listar encontros
 0 - Sair
```

Exemplo da opção 1:

```
Seu nome: Ana
Idioma que você quer aprender: Francês

  2 pessoa(s) pode(m) te ensinar Francês:

  > Lucas Martin  (Engenharia Mecânica)
    E-mail : lucas.martin@estudante.ufscar.br
    Nível em Francês: NATIVO
    Troca perfeita: quer aprender Português com você!
    Disponível: Segunda 12:00-13:30, Sexta 14:00-16:00
    Horário em comum com você: Segunda 12:00-13:30
```

## Ambiente utilizado

| Item | Versão |
|---|---|
| Sistema operacional | Windows 11 (testes com Docker) e Ubuntu 24.04 LTS (desenvolvimento) |
| PostgreSQL | 16 (imagem Docker `postgres:16`) |
| Python | 3.12 (imagem Docker `python:3.12-slim`) |
| Biblioteca de acesso ao banco | psycopg 3.3.9 |
| Docker Desktop | 4.100.1 |

## Estrutura

```
tandem-ufscar/
├── app/
│   ├── tandem.py           # programa de terminal (menu + consultas SQL)
│   ├── requirements.txt
│   └── Dockerfile
├── sql/
│   ├── 01_schema.sql       # criação das tabelas (DDL)
│   ├── 02_dados_iniciais.sql  # dados de teste (DML) - estudantes fictícios
│   └── 03_consultas.sql    # consultas para conferir os dados
├── docs/                   # documentação em PDF e diagramas
├── docker-compose.yml
└── README.md
```

## Como executar (com Docker) — recomendado

Pré-requisito: **Docker Desktop** aberto ("Engine running").

1. Baixe o projeto (botão **Code → Download ZIP** no GitHub) e extraia.
2. Abra um terminal **dentro da pasta do projeto** (no Windows: clique com o botão direito na pasta → *Abrir no Terminal*).
3. Rode:

```
docker compose run --rm app
```

Na primeira vez o Docker baixa o PostgreSQL e o Python (alguns minutos), cria o banco e executa automaticamente `01_schema.sql` e `02_dados_iniciais.sql`. Depois o menu aparece.

Comandos úteis:

| Comando | O que faz |
|---|---|
| `docker compose run --rm app` | Abre o programa (o banco sobe sozinho) |
| `docker compose exec db psql -U tandem -d tandem` | Abre o PostgreSQL para fazer consultas SQL (digite `\q` para sair) |
| `docker compose exec -T db psql -U tandem -d tandem < sql/03_consultas.sql` | Mostra os dados gravados (no Windows PowerShell: `Get-Content sql/03_consultas.sql \| docker compose exec -T db psql -U tandem -d tandem`) |
| `docker compose down` | Desliga tudo (os dados continuam salvos) |
| `docker compose down -v` | Desliga e **apaga** os dados (na próxima vez o banco volta aos dados iniciais) |

A senha padrão do banco é `tandem123`. Para trocá-la, copie `.env.example` para `.env` e altere `DB_PASSWORD` (antes da primeira execução, ou depois de `docker compose down -v`).

## Como executar sem Docker

1. Instale o **PostgreSQL 16** e o **Python 3.10+**.
2. Crie o usuário e o banco (no `psql` como usuário `postgres`):
   ```sql
   CREATE ROLE tandem LOGIN PASSWORD 'tandem123';
   CREATE DATABASE tandem OWNER tandem;
   ```
3. Execute os scripts **nesta ordem**:
   ```
   psql -h localhost -U tandem -d tandem -f sql/01_schema.sql
   psql -h localhost -U tandem -d tandem -f sql/02_dados_iniciais.sql
   ```
4. Instale a biblioteca e rode o programa:
   ```
   pip install -r app/requirements.txt
   python app/tandem.py
   ```
   (Se usar outra senha, defina a variável de ambiente `DB_PASSWORD` antes de rodar.)

## Banco de dados

6 tabelas: `estudante`, `idioma`, `estudante_idioma` (aprender/ensinar + nível), `disponibilidade`, `encontro` e `participacao`.

Restrições: chaves primárias e estrangeiras, e-mail e nome do idioma únicos, objetivo só `APRENDER`/`ENSINAR`, nível de `A1` a `C2` ou `NATIVO`, dia da semana de 1 a 7, hora de fim depois da hora de início, duração do encontro entre 15 e 240 minutos. Um encontro e seus participantes são gravados juntos em uma transação.
