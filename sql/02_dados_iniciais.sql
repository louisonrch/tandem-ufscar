-- =====================================================================
-- Tandem UFSCar - Script 02: dados de teste (DML)
-- Executar depois do 01_schema.sql. Os estudantes são fictícios.
-- =====================================================================

INSERT INTO idioma (nome) VALUES
 ('Português'), ('Inglês'), ('Espanhol'), ('Francês'), ('Alemão'), ('Italiano');
-- ids: 1 Português, 2 Inglês, 3 Espanhol, 4 Francês, 5 Alemão, 6 Italiano

INSERT INTO estudante (nome, email, curso) VALUES
 ('Ana Souza',      'ana.souza@estudante.ufscar.br',      'Engenharia de Produção'),
 ('Lucas Martin',   'lucas.martin@estudante.ufscar.br',   'Engenharia Mecânica'),
 ('Mariana Lima',   'mariana.lima@estudante.ufscar.br',   'Ciência da Computação'),
 ('Javier Gómez',   'javier.gomez@estudante.ufscar.br',   'Engenharia Civil'),
 ('Emma Schneider', 'emma.schneider@estudante.ufscar.br', 'Biotecnologia'),
 ('Camille Dubois', 'camille.dubois@estudante.ufscar.br', 'Química'),
 ('Gabriel Santos', 'gabriel.santos@estudante.ufscar.br', 'Engenharia Elétrica'),
 ('Sofia Rossi',    'sofia.rossi@estudante.ufscar.br',    'Gestão Ambiental');

INSERT INTO estudante_idioma (id_estudante, id_idioma, objetivo, nivel) VALUES
 (1, 1, 'ENSINAR', 'NATIVO'), (1, 4, 'APRENDER', 'A2'),
 (2, 4, 'ENSINAR', 'NATIVO'), (2, 1, 'APRENDER', 'A2'),
 (3, 1, 'ENSINAR', 'NATIVO'), (3, 2, 'ENSINAR', 'C1'), (3, 3, 'APRENDER', 'A1'),
 (4, 3, 'ENSINAR', 'NATIVO'), (4, 1, 'APRENDER', 'B1'),
 (5, 5, 'ENSINAR', 'NATIVO'), (5, 2, 'ENSINAR', 'C1'), (5, 1, 'APRENDER', 'A2'),
 (6, 4, 'ENSINAR', 'NATIVO'), (6, 1, 'APRENDER', 'B1'),
 (7, 1, 'ENSINAR', 'NATIVO'), (7, 2, 'APRENDER', 'B1'), (7, 4, 'APRENDER', 'A1'),
 (8, 6, 'ENSINAR', 'NATIVO'), (8, 1, 'APRENDER', 'A2');

INSERT INTO disponibilidade (id_estudante, dia_semana, hora_inicio, hora_fim) VALUES
 (1, 1, '12:00', '14:00'), (1, 3, '18:00', '20:00'),
 (2, 1, '12:00', '13:30'), (2, 5, '14:00', '16:00'),
 (3, 2, '10:00', '12:00'),
 (4, 2, '10:30', '12:30'),
 (5, 3, '12:00', '14:00'),
 (6, 3, '18:00', '20:00'),
 (7, 4, '12:00', '14:00'),
 (8, 4, '12:00', '14:00');

INSERT INTO encontro (data_hora, duracao_min, local) VALUES
 ('2026-11-16 12:30', 60, 'Biblioteca Comunitária (BCo)'),
 ('2026-12-09 18:00', 60, 'Restaurante Universitário (RU)'),
 ('2026-12-10 12:00', 90, 'Online - Google Meet');

INSERT INTO participacao (id_encontro, id_estudante) VALUES
 (1, 1), (1, 2),
 (2, 1), (2, 6),
 (3, 7), (3, 8);
