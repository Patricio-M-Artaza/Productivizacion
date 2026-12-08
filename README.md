# Productivización · Uptime Guard API

API REST en **Flask** que usa un modelo de Machine Learning para predecir el **riesgo de que un disco duro de un centro de datos falle en los próximos 30 días**. La API devuelve una puntuación de riesgo (0 a 1) y una decisión de semáforo: `Sustituir`, `Vigilar` u `OK`.

- **URL pública (Render):** <https://uptime-guard-api.onrender.com> · prueba rápida: [`/health`](https://uptime-guard-api.onrender.com/health) · [`/predict/Seagate/192/10616`](https://uptime-guard-api.onrender.com/predict/Seagate/192/10616)
- **Modelo:** Random Forest (scikit-learn) entrenado con datos SMART públicos de [Backblaze Drive Stats](https://www.backblaze.com/cloud-storage/resources/hard-drive-test-data). No contiene datos personales. Detalles en [`model/README.md`](model/README.md).

## Equipo

| Integrante | GitHub |
|---|---|
| Jaime Matea Polo | [@jaimeMatea](https://github.com/jaimeMatea) |
| Sheila Albarrán García | [@Sheilalbgar](https://github.com/Sheilalbgar) |
| Patricio M. Artaza | [@Patricio-M-Artaza](https://github.com/Patricio-M-Artaza) |
| Alejandra Velasco Sánchez-Villares | [@AlejandraVelascoSanchezVillares](https://github.com/AlejandraVelascoSanchezVillares) |

## Rutas

| Método | Ruta | Parámetros | Qué hace |
|---|---|---|---|
| GET | `/` | – | Descripción de la API y lista de rutas |
| GET | `/health` | – | Estado del servicio (`"status": "ok"`) y datos del modelo |
| GET | `/predict/<fabricante>/<reasignados>/<pendientes>` | **Path** | Predicción con las 3 variables clave. Ej.: `/predict/Seagate/192/10616` |
| GET | `/predict?...` | **Query** | Predicción con cualquiera de las 17 variables. Ej.: `/predict?fabricante=Seagate&reasignados=192&pendientes=10616` |
| POST | `/predict` | **Cuerpo JSON** | Un disco `{"smart_5_raw": 192, ...}` o varios `{"discos": [{...}, {...}]}` |

Respuesta de una predicción:

```json
{"riesgo": 0.769, "decision": "Sustituir", "datos_usados": {"smart_5_raw": 192.0, "smart_197_raw": 10616.0, "...": "..."}}
```

Las variables que no se envían se rellenan con su valor típico. Los datos no válidos devuelven un **400** con un mensaje claro. Las rutas inexistentes devuelven un **404** y los métodos no permitidos un **405**, siempre en JSON.

## Ejecutar en local (resumen)

Requiere **Python 3.14**, la misma versión que usa Render (el modelo se guardó con scikit-learn 1.9.1, fijada en `requirements.txt`).

```bash
git clone https://github.com/jaimeMatea/Productivizacion.git
cd Productivizacion
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m pytest                   # 40 pruebas
python app.py                      # http://127.0.0.1:5000
python scripts/probar_api.py       # en otra terminal: prueba todas las rutas
```

La guía completa, paso a paso, desde instalar Python hasta desplegar en Render está en [`docs/GUIA_PASO_A_PASO.md`](docs/GUIA_PASO_A_PASO.md).

### Frontend (opcional)

`frontend/app_streamlit.py` es una interfaz en Streamlit que llama a la API. Lee la URL de la variable de entorno `API_URL` (por defecto, la API local):

```bash
pip install -r frontend/requirements.txt
streamlit run frontend/app_streamlit.py                    # contra la API local
API_URL=https://uptime-guard-api.onrender.com streamlit run frontend/app_streamlit.py   # contra Render
```

## Despliegue

Desplegada en **Render** (Web Service, plan Free, Frankfurt) desde este repositorio público, rama `main`. Build: `pip install -r requirements.txt` · Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 120` · Health check: `/health`. Después de fusionar un PR en `main`, la versión nueva se publica con **Manual Deploy → Deploy latest commit**.

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/GUIA_PASO_A_PASO.md`](docs/GUIA_PASO_A_PASO.md) | Instrucciones detalladas desde cero hasta la API desplegada en Render |
| [`docs/EJEMPLOS.md`](docs/EJEMPLOS.md) | Ejemplos de peticiones y respuestas reales (casos correctos y errores) |
| [`docs/DOCUMENTACION_TECNICA.md`](docs/DOCUMENTACION_TECNICA.md) | Resumen técnico: arquitectura, modelo, endpoints, errores y despliegue |
| [`docs/GIT.md`](docs/GIT.md) | Cómo hemos trabajado con Git y GitHub: ramas, commits y pull requests |
| [`model/README.md`](model/README.md) | El modelo: datos, variables, umbrales y resultados |

## Estructura

```
Productivizacion/
├── app.py                  API Flask (rutas y manejo de errores)
├── model/
│   ├── final_model.pkl     modelo entrenado (Random Forest en un Pipeline de scikit-learn)
│   ├── predecir.py         carga el modelo al arrancar y valida/completa los datos
│   ├── config_modelo.json  variables y umbrales del semáforo
│   ├── valores_tipicos.json
│   └── ejemplos/           JSON de ejemplo para el POST
├── tests/                  pruebas con pytest (API y modelo)
├── scripts/probar_api.py   prueba todas las rutas contra una URL (local o Render)
├── frontend/               interfaz en Streamlit que llama a la API (con su propio requirements.txt)
├── docs/                   documentación del proyecto
├── requirements.txt        dependencias con versión exacta
├── .python-version         versión de Python para Render (3.14)
└── render.yaml             configuración del servicio en Render
```
