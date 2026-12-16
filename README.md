# Análisis territorial · Censo 2024

Mapa interactivo de la densidad poblacional y un índice socioeconómico por manzana en Providencia y sus comunas colindantes (Santiago, Recoleta, Vitacura, Las Condes, La Reina y Ñuñoa), con datos del Censo de Población y Vivienda 2024 del INE.

Sitio: https://alvaronicolas.github.io/censo-providencia/

## Datos
- Cartografía Censo 2024, Región Metropolitana (geoparquet), que incluye las 189 variables de la base manzana–entidad. Fuente: INE, bucket público `bktdescargascenso2024`.
- `data/manzanas_<CUT>.geojson`: manzanas de cada comuna con población, densidad e índice.
- `data/comunas.geojson`: límites comunales.
- `data/resumen.json`: indicadores por comuna.

## Índice socioeconómico
El Censo no pregunta ingresos. El índice promedia, estandarizadas contra todas las manzanas del Gran Santiago: escolaridad promedio (18+), % con educación terciaria, % de ocupados directivos/profesionales (CIUO 1-2), % que viaja en auto y % de viviendas hacinadas (con signo negativo). Se expresa como percentil poblacional en el Gran Santiago. Manzanas con menos de 10 personas o 5 hogares quedan sin índice.

## Regenerar
```
python3 scripts/build_data.py <carpeta_con_parquet_R13> data
```
