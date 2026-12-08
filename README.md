Tandem UFSCar: Sistema de Tandem Linguístico

Projeto final

Muitos estudantes brasileiros e internacionais da UFSCar querem praticar idiomas, mas procuram parceiros em grupos de WhatsApp. O Tandem UFSCar é um programa de terminal ligado a um banco PostgreSQL: você informa seu nome e o idioma que quer aprender, e o programa mostra quem pode te ensinar (e-mail, curso, nível, horários livres, horários em comum e se a troca é recíproca). Também é possível cadastrar estudantes, idiomas, horários e marcar encontros.

========== TANDEM UFSCar ==========
 \1 - Buscar parceiro para aprender um idioma
 \2 - Cadastrar estudante
 \3 - Adicionar idioma a um estudante
 \4 - Adicionar horário livre
 \5 - Marcar encontro
 \6 - Listar estudantes
 \7 - Listar encontros
 \0 - Sair

Exemplo da opção 1:

Seu nome: pedro
Idioma que você quer aprender: Francês

  1 pessoa(s) pode(m) te ensinar Francês:

  > Louison Richecoeur (Mecanica)
    E-mail : louison@estudante.ufscar.br
    Nível em Francês: NATIVO
    Disponível: Segunda 12:00-13:30

Ambiente utilizado

| Item | Versão |
|---|---|
| Sistema operacional | Windows 11 (testes com Docker) e Ubuntu 24.04 LTS (desenvolvimento) |
| PostgreSQL | 16 (imagem Docker `postgres:16`) |
| Python | 3.12 (imagem Docker `python:3.12-slim`) |
| Biblioteca de acesso ao banco | psycopg 3.3.9 |
| Docker Desktop | 5.8.1 |

Estrutura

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

Como executar (com Docker) — recomendado

Pré-requisito: Docker Desktop aberto ("Engine running").

1. Baixe o projeto (botão Code → Download ZIP no GitHub) e extraia.
2. Abra um terminal dentro da pasta do projeto.
3. Rode: docker compose run --rm -i app

Caso ocorram problemas de interação com o teclado no PowerShell do Windows, abra o Prompt de Comando (CMD) na pasta do projeto e execute:

docker compose run --rm -i app

Essa alternativa foi testada com sucesso no Windows 11.

Na primeira vez, o Docker baixa o PostgreSQL e o Python, constrói a aplicação, cria o banco e executa automaticamente 01_schema.sql e 02_dados_iniciais.sql. Depois, o menu aparece.

Não é necessário instalar Python ou PostgreSQL separadamente.

Comandos úteis:

| Comando | O que faz |
|---|---|
| `docker compose run --rm app` | Abre o programa (o banco sobe sozinho) |
| `docker compose run --rm -i app` | Abre o programa pelo CMD com entrada interativa |
| `docker compose build app` | Constrói a imagem da aplicação |
| `docker compose ps` | Lista os contêineres em execução |
| `docker compose logs` | Mostra os logs disponíveis dos serviços |
| `docker compose logs db` | Mostra os logs do PostgreSQL |
| `docker compose logs -f db` | Acompanha os logs do PostgreSQL em tempo real |
| `docker compose exec db psql -U tandem -d tandem` | Abre o PostgreSQL para consultas SQL (digite `\q` para sair) |
| `docker compose exec -T db psql -U tandem -d tandem < sql/03_consultas.sql` | Mostra os dados gravados pelo CMD ou terminal Linux |
| `Get-Content sql/03_consultas.sql \| docker compose exec -T db psql -U tandem -d tandem` | Mostra os dados gravados pelo PowerShell |
| `docker compose down` | Desliga tudo (os dados continuam salvos) |
| `docker compose down -v` | Desliga e **apaga** os dados (na próxima vez, o banco volta aos dados iniciais) |

Para executar o script de consultas pelo PowerShell:

Get-Content sql/03_consultas.sql | docker compose exec -T db psql -U tandem -d tandem

Os logs da aplicação são apresentados diretamente no terminal durante sua execução. O contêiner da aplicação é removido automaticamente após o encerramento pelo parâmetro --rm.

A senha padrão do banco é tandem123, destinada aos testes locais. Para trocá-la, crie um arquivo .env na pasta principal do projeto e defina a variável DB_PASSWORD com a senha desejada, antes da primeira inicialização do banco.

A criação desse arquivo é opcional. O arquivo .env não deve ser enviado ao GitHub. Caso o banco já tenha sido inicializado, alterar essa variável não modifica automaticamente a senha existente.

Banco de dados

6 tabelas: `estudante`, `idioma`, `estudante_idioma` (aprender/ensinar + nível), `disponibilidade`, `encontro` e `participacao`.

Restrições: chaves primárias e estrangeiras, e-mail e nome do idioma únicos, objetivo só `APRENDER`/`ENSINAR`, nível de `A1` a `C2` ou `NATIVO`, dia da semana de 1 a 7, hora de fim depois da hora de início, duração do encontro entre 15 e 240 minutos. Um encontro e seus participantes são gravados juntos em uma transação.
