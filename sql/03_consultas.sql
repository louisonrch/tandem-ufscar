-- =====================================================================
-- Tandem UFSCar - Script 03: consultas para conferir os dados no banco
-- (úteis na apresentação para mostrar que o programa gravou no PostgreSQL)
-- =====================================================================

-- Estudantes cadastrados (os mais recentes primeiro)
SELECT * FROM estudante ORDER BY id_estudante DESC;

-- Quem pode ensinar Francês
SELECT e.nome, e.email, ei.nivel
  FROM estudante e
  JOIN estudante_idioma ei ON ei.id_estudante = e.id_estudante
  JOIN idioma i ON i.id_idioma = ei.id_idioma
 WHERE i.nome = 'Francês' AND ei.objetivo = 'ENSINAR';

-- Encontros e participantes
SELECT en.id_encontro, en.data_hora, en.local, e.nome
  FROM encontro en
  JOIN participacao p ON p.id_encontro = en.id_encontro
  JOIN estudante e ON e.id_estudante = p.id_estudante
 ORDER BY en.data_hora, e.nome;
