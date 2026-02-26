# Proyecto ETL - Sistema de Análisis de Opiniones de Clientes

## Objetivo
Implementar un pipeline ETL que extrae datos CSV (productos, clientes, encuestas, comentarios sociales, reseñas web y fuentes de datos), limpia/normaliza la información y la carga en una base SQLite con integridad referencial.

## Archivos
- schema.sql: crea la base de datos y tablas con PK/FK
- etl_opiniones.py: pipeline ETL (extracción, transformación, carga)
- report.sql: consultas para conteos y evidencia (SELECT)
- diagrama_er.mmd: diagrama entidad-relación (Mermaid)

## Estructura esperada de datos
Colocar CSV en la carpeta data/:
- fuentes_datos.csv
- productos.csv
- clientes.csv
- encuestas.csv
- comentarios_sociales.csv
- resenas_web.csv

## Ejecución
python .\etl_opiniones.py

## Evidencias
- Conteo de registros por tabla (salida del ETL o report.sql)
- Result set de cada tabla cargada
- Capturas de pantalla de terminal
