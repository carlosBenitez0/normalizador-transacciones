# Normalización y Exploración de Transacciones Multifuente

Sistema que lee transacciones de 3 fuentes con esquemas distintos, las
normaliza a un modelo común, las valida, calcula métricas, y las expone
a través de una interfaz web (HTML/CSS/JS) servida por un backend Flask.

## Estructura del proyecto

```
normalizador-transacciones/
├── server.py                    # Servidor HTTP (Python puro, sin frameworks) + API
├── normalizer.py                # Detección de fuente y normalización de campos
├── validator.py                 # Reglas de validación
├── metrics.py                   # Cálculo de métricas agregadas
├── config/
│   └── rules_config.json        # Mapeo de monedas, estados y formatos de fecha
├── data/
│   └── transacciones_fuente.json # Datos de prueba (válidos + inválidos, 3 fuentes)
├── static/
│   ├── index.html               # Interfaz
│   ├── style.css
│   └── script.js
├── NOTA_TECNICA.md
└── README.md
```

## Requisitos

- Python 3.8+ (nada más — el servidor usa solo la librería estándar:
  `http.server`, `socketserver`, `json`, `urllib.parse`, `pathlib`).

## Instalación y ejecución

1. Abre la carpeta `normalizador-transacciones/` en VSCode.
2. Abre una terminal integrada (`Terminal > New Terminal`).
3. Ejecuta el servidor:

   ```bash
   python3 server.py
   ```

4. Abre en el navegador:

   ```
   http://localhost:5000
   ```

6. Verás las métricas generales, el desglose de motivos de rechazo, y una
   tabla filtrable por estado, moneda, fuente y validez.

Para detener el servidor: `Ctrl+C` en la terminal.

## Sobre la elección de tecnología

El backend se implementó con la librería estándar de Python
(`http.server`), sin Flask ni FastAPI, ya que no era estrictamente
necesario un framework para cumplir los requerimientos: dos endpoints
JSON de solo lectura y el servido de tres archivos estáticos. Esto evita
una dependencia externa (`pip install`) y deja ver con más claridad qué
hace cada línea del servidor.

## Endpoints de la API

- `GET /api/metrics` → totales generales, conteo por estado, totales por
  moneda (solo transacciones válidas) y conteo de motivos de error.
- `GET /api/transactions` → lista completa normalizada y validada.
  Acepta filtros por query string:
  - `?status=completed`
  - `?currency=USD`
  - `?source=pos_tienda`
  - `?valid=true` / `?valid=false`
  - Combinables: `?status=failed&currency=USD`

## Fuentes de datos simuladas

| Fuente                | Campos originales                                              |
|------------------------|------------------------------------------------------------------|
| `pos_tienda`           | `tx_id`, `value`, `curr`, `state`, `ts` (fecha `DD/MM/AAAA`)     |
| `pasarela_online`      | `transaction_id`, `amount_cents`, `currency_code`, `status`, `created_at` (ISO con hora) |
| `banco_transferencia`  | `id`, `amount`, `currency`, `status`, `date` (`AAAA-MM-DD`)     |

Un registro que no calza con ninguna de estas tres "firmas" de campos se
clasifica como `desconocida` y queda marcado inválido.

## Editar los datos de prueba

Puedes modificar `data/transacciones_fuente.json` directamente. El
servidor lo vuelve a leer en cada consulta a la API (no hace falta
reiniciarlo), así que solo recarga la página del navegador después de
guardar cambios.

## Editar las reglas de negocio

Todo el mapeo de monedas, estados y formatos de fecha vive en
`config/rules_config.json`. Para soportar una nueva moneda o un nuevo
alias de estado, agrega la entrada ahí — no hace falta tocar el código
Python.

## Reporte de resultados esperados (con los datos de prueba incluidos)

- Total procesadas: 21
- Válidas: 10 / Inválidas: 11
- Por estado (solo válidas): completed 4, pending 3, refunded 2, failed 1
- Totales por moneda (solo válidas): USD 631.48, EUR 302.00, MXN 365.75
- Motivos de rechazo más comunes: monto_invalido (3), fecha_invalida (3),
  estado_no_reconocido (3)

Ver `NOTA_TECNICA.md` para las decisiones de diseño detrás de estas reglas.
