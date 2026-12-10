# Providencia por manzana · Censo 2024

Mapa interactivo de la densidad poblacional y un índice socioeconómico por manzana en la comuna de Providencia (Santiago, Chile), con datos del Censo de Población y Vivienda 2024 del INE.

Sitio: https://alvaronicolas.github.io/censo-providencia/

## Datos
- Cartografía Censo 2024, Región Metropolitana (geoparquet), que incluye las 189 variables de la base manzana–entidad. Fuente: INE, bucket público `bktdescargascenso2024`.
- `data/manzanas.geojson`: 881 manzanas de Providencia con población, densidad e índice.
- `data/comuna.geojson`: límite comunal.
- `data/resumen.json`: indicadores comunales.

## Índice socioeconómico
El Censo no pregunta ingresos. El índice promedia, estandarizadas contra todas las manzanas del Gran Santiago: escolaridad promedio (18+), % con educación terciaria, % de ocupados directivos/profesionales (CIUO 1-2), % que viaja en auto y % de viviendas hacinadas (con signo negativo). Se expresa como percentil poblacional en el Gran Santiago. Manzanas con menos de 10 personas o 5 hogares quedan sin índice.

## Regenerar
```
python3 scripts/build_data.py <carpeta_con_parquet_R13> data
```
