-- =====================================================================
-- Tandem UFSCar - Script 01: criação das tabelas (DDL)
-- SGBD: PostgreSQL 16
-- Pode ser executado de novo: apaga e recria as tabelas.
-- =====================================================================

SET client_min_messages = warning;

DROP TABLE IF EXISTS participacao     CASCADE;
DROP TABLE IF EXISTS encontro         CASCADE;
DROP TABLE IF EXISTS disponibilidade  CASCADE;
DROP TABLE IF EXISTS estudante_idioma CASCADE;
DROP TABLE IF EXISTS idioma           CASCADE;
DROP TABLE IF EXISTS estudante        CASCADE;

-- Estudantes da UFSCar (brasileiros e internacionais)
CREATE TABLE estudante (
    id_estudante SERIAL       PRIMARY KEY,
    nome         VARCHAR(100) NOT NULL,
    email        VARCHAR(120) NOT NULL UNIQUE,
    curso        VARCHAR(100) NOT NULL
);

-- Idiomas disponíveis
CREATE TABLE idioma (
    id_idioma SERIAL      PRIMARY KEY,
    nome      VARCHAR(50) NOT NULL UNIQUE
);

-- Relação N:N entre estudante e idioma:
-- indica se o estudante quer APRENDER ou pode ENSINAR o idioma, e seu nível.
CREATE TABLE estudante_idioma (
    id_estudante INTEGER    NOT NULL REFERENCES estudante (id_estudante) ON DELETE CASCADE,
    id_idioma    INTEGER    NOT NULL REFERENCES idioma (id_idioma),
    objetivo     VARCHAR(8) NOT NULL CHECK (objetivo IN ('APRENDER', 'ENSINAR')),
    nivel        VARCHAR(6) NOT NULL CHECK (nivel IN ('A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'NATIVO')),
    PRIMARY KEY (id_estudante, id_idioma)
);

-- Horários livres de cada estudante (1 = segunda ... 7 = domingo)
CREATE TABLE disponibilidade (
    id_disponibilidade SERIAL   PRIMARY KEY,
    id_estudante       INTEGER  NOT NULL REFERENCES estudante (id_estudante) ON DELETE CASCADE,
    dia_semana         SMALLINT NOT NULL CHECK (dia_semana BETWEEN 1 AND 7),
    hora_inicio        TIME     NOT NULL,
    hora_fim           TIME     NOT NULL,
    CHECK (hora_fim > hora_inicio)
);

-- Encontros de prática
CREATE TABLE encontro (
    id_encontro SERIAL       PRIMARY KEY,
    data_hora   TIMESTAMP    NOT NULL,
    duracao_min INTEGER      NOT NULL CHECK (duracao_min BETWEEN 15 AND 240),
    local       VARCHAR(100) NOT NULL
);

-- Participantes de cada encontro (relação N:N entre encontro e estudante)
CREATE TABLE participacao (
    id_encontro  INTEGER NOT NULL REFERENCES encontro (id_encontro) ON DELETE CASCADE,
    id_estudante INTEGER NOT NULL REFERENCES estudante (id_estudante) ON DELETE CASCADE,
    PRIMARY KEY (id_encontro, id_estudante)
);
