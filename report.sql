.headers on
.mode column

SELECT "fuentes_datos" AS tabla, COUNT(*) AS total FROM fuentes_datos
UNION ALL
SELECT "productos", COUNT(*) FROM productos
UNION ALL
SELECT "clientes", COUNT(*) FROM clientes
UNION ALL
SELECT "encuestas", COUNT(*) FROM encuestas
UNION ALL
SELECT "comentarios_sociales", COUNT(*) FROM comentarios_sociales
UNION ALL
SELECT "resenas_web", COUNT(*) FROM resenas_web;

SELECT * FROM fuentes_datos LIMIT 10;
SELECT * FROM productos LIMIT 10;
SELECT * FROM clientes LIMIT 10;
SELECT * FROM encuestas LIMIT 10;
SELECT * FROM comentarios_sociales LIMIT 10;
SELECT * FROM resenas_web LIMIT 10;
