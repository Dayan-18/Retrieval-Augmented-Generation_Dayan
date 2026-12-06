---
title: CampusRAG
emoji: 📚
colorFrom: green
colorTo: gray
sdk: docker
app_port: 7860
license: mit
short_description: Asistente RAG en español con documentos ficticios y fuentes visibles
---

# CampusRAG: preguntas sobre documentos con RAG

Proyecto educativo de **Dayan-18** para construir una aplicación de Retrieval-Augmented Generation con Python y desplegarla mediante GitHub Actions en Hugging Face Spaces.

La aplicación recupera fragmentos Markdown mediante TF-IDF y similitud coseno. Después, **Qwen2.5-0.5B-Instruct** genera una respuesta en español usando ese contexto. La interfaz muestra tanto la respuesta como los fragmentos recuperados.

> Los documentos del Campus Demo son ficticios. No representan políticas de ninguna universidad real. El modelo puede equivocarse; las fuentes recuperadas permiten revisar sus afirmaciones.

## Arquitectura

```text
data/*.md → fragmentos de 120 palabras, solapamiento de 25 → índice TF-IDF
                                                                 ↓
Pregunta → vector TF-IDF → similitud coseno → hasta 2 fragmentos relevantes
                                                                 ↓
                                    contexto + pregunta → Qwen → respuesta
                                                                 ↓
                                           interfaz web + fuentes recuperadas
```

No se entrena ni se ajusta el modelo. TF-IDF produce vectores léxicos dispersos; esta versión no utiliza embeddings semánticos ni una base vectorial externa.

## Ejecutar en Windows (PowerShell)

Requisitos: Python 3.11, acceso a Internet para instalar dependencias y descargar el modelo por primera vez, y memoria suficiente para un LLM de 0.5B parámetros en CPU. Como referencia práctica, reserva al menos 4 GB de RAM disponibles; el consumo real depende del entorno.

```powershell
cd C:\Users\LENOVO\Downloads\ActGrupal
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 7860
```

Abre <http://localhost:7860>. La primera pregunta descarga aproximadamente 1 GB de pesos y carga el modelo. Puede tardar varios minutos. La caché está en `.cache/huggingface/`, excluida de Git. Para detener el servidor, pulsa `Ctrl+C`.

No se requiere una clave de una API de generación. `HF_TOKEN` solo se utiliza en GitHub Actions para publicar los archivos del Space. La generación ocurre en el servidor donde se ejecuta la aplicación.

## Ejecutar con Docker

```bash
docker build -t campusrag .
docker run --rm -p 7860:7860 campusrag
```

## Preguntas de ejemplo

- ¿Cuántos días dura el préstamo de libros?
- ¿Qué documentos necesito para la matrícula?
- ¿Cómo recupero la contraseña del portal?
- Astronautas galaxias Plutón (vocabulario fuera del corpus: no se llama al modelo).

El umbral de recuperación es heurístico (`0.08`). Una consulta ajena al tema que comparta palabras con los documentos puede recuperar fragmentos; la abstención no está garantizada en todos los casos.

## Pruebas

La suite ligera comprueba recuperación, fragmentación, contexto, validación de entradas y respuestas HTTP. Sustituye el generador por un doble en las pruebas de API; no necesita descargar el LLM:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

La prueba opcional con el modelo real valida una respuesta sobre el préstamo de libros. Requiere todas las dependencias y descarga pesos:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_model.py
```

La prueba real verifica un hecho central y la presencia de fuentes. No equivale a una evaluación completa de exactitud o resistencia a instrucciones maliciosas.

## API

- `GET /`: interfaz web.
- `GET /health`: estado de la API e índice; **no** comprueba que el modelo esté cargado.
- `GET /docs`: documentación interactiva de FastAPI.
- `POST /api/ask`: cuerpo JSON `{"question": "¿Cuántos días dura el préstamo de libros?"}`.

La respuesta contiene `answer`, `sources`, `generated` y `seconds`. `sources` representa los fragmentos recuperados, no una validación automática de cada afirmación. La API devuelve `422` para entradas inválidas, `429` si el modelo está ocupado y `503` si falla la generación.

## Publicación automática

1. Crea en GitHub el repositorio público **Dayan-18/ActGrupal** y sube este proyecto.
2. Crea un Space público en <https://huggingface.co/new-space>, con nombre `campusrag` y SDK **Docker**. Selecciona el hardware CPU que tengas disponible; revisa las condiciones y cuotas vigentes de tu cuenta.
3. Crea un token de Hugging Face con permiso de escritura sobre ese Space en <https://huggingface.co/settings/tokens>.
4. En GitHub → **Settings → Secrets and variables → Actions**, agrega el secreto `HF_TOKEN` y la variable `HF_SPACE_ID` con el identificador real `TU_USUARIO_HF/campusrag`.
5. En **Actions → Test and deploy CampusRAG → Run workflow**, ejecuta el flujo en `main`. Los siguientes pushes a `main` lo ejecutan automáticamente.
6. Espera a que el Space pase a **Running**, abre la aplicación y realiza una consulta real.

El workflow ejecuta las pruebas antes de sincronizar los archivos. Si falta `HF_SPACE_ID`, solo ejecuta las pruebas y omite el despliegue. Si la variable existe pero falta el token, el paso de publicación falla con un mensaje. Una sincronización exitosa no certifica que la construcción del contenedor o la inferencia hayan terminado correctamente: revisa el Space.

No se configura `origin` automáticamente: el repositorio remoto lo creará el autor. Consulta [docs/PUBLICAR.md](docs/PUBLICAR.md) para los comandos exactos y el artículo.

## Estructura

```text
app.py                       API y aplicación web
rag.py                       fragmentación, búsqueda y prompt
generation.py                carga y ejecución del LLM
data/                        documentos ficticios
static/index.html            interfaz
tests/test_rag.py            pruebas sin descarga del LLM
scripts/smoke_model.py       prueba opcional de inferencia real
scripts/deploy_space.py      sincronización con Hugging Face
.github/workflows/deploy.yml pruebas y publicación automática
docs/articulo-devto.md       cuerpo del artículo para Dev.to
docs/PUBLICAR.md             guía de publicación
```

## Límites y mejoras

TF-IDF depende del vocabulario compartido y puede fallar con sinónimos. Un modelo pequeño puede producir respuestas o citas incorrectas. La instrucción de ignorar órdenes dentro del contexto es una mitigación básica; no constituye una defensa completa frente a prompt injection. Esta demo no tiene autenticación, cuotas por usuario, persistencia de conversaciones ni carga de archivos.

Se procesa una generación a la vez para limitar el consumo de CPU. Agregar documentos requiere reiniciar o reconstruir la aplicación para actualizar el índice. Para ampliar el proyecto se pueden incorporar embeddings multilingües, búsqueda híbrida, reranking y una evaluación con preguntas y respuestas verificadas.

## Referencias

- [Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401).
- [TF-IDF en scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).
- [Ficha del modelo Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
- [Docker Spaces](https://huggingface.co/docs/hub/en/spaces-sdks-docker).
- [Subida de archivos con huggingface_hub](https://huggingface.co/docs/huggingface_hub/guides/upload).

## Licencia

Código y documentos de este repositorio: MIT. El modelo es una dependencia externa con su propia [licencia y ficha](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct).
