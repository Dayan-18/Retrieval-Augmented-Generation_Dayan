Un modelo de lenguaje puede redactar una respuesta convincente y, aun así, equivocarse sobre algo tan concreto como los requisitos de matrícula o el plazo de préstamo de un libro. Si esa información está en nuestros documentos, podemos recuperarla y entregársela al modelo antes de que responda.

Ese es el principio que apliqué en **CampusRAG**, una aplicación educativa desarrollada con Python. El usuario escribe una pregunta, el sistema busca fragmentos relevantes en documentos Markdown y un modelo abierto genera una respuesta en español a partir de ese contexto. La interfaz también muestra los fragmentos para que el usuario pueda revisar la evidencia.

En este artículo explico la implementación y cómo activar su despliegue automático desde GitHub hacia Hugging Face Spaces.

## ¿Qué es Retrieval-Augmented Generation?

**Retrieval-Augmented Generation**, o **RAG**, combina recuperación de información y generación de texto. En lugar de depender únicamente del conocimiento almacenado en los parámetros de un modelo, incorpora información externa durante la consulta.

El trabajo de [Lewis y sus colaboradores sobre RAG](https://arxiv.org/abs/2005.11401) describe la combinación de un modelo generativo con una memoria externa recuperable. En una aplicación como esta, podemos reconocer tres etapas:

1. **Recuperar:** encontrar contenido relacionado con la pregunta.
2. **Aumentar el contexto:** agregar ese contenido a las instrucciones del modelo.
3. **Generar:** producir una respuesta utilizando el contexto recibido.

Actualizar documentos no requiere volver a entrenar el modelo. Sí requiere actualizar el índice que utiliza el recuperador.

RAG puede ayudar a fundamentar las respuestas, pero no elimina las alucinaciones. Si recuperamos información incorrecta, incompleta o poco relevante, el modelo todavía puede equivocarse.

## El caso de uso: un campus ficticio

Para la demostración preparé cuatro documentos: biblioteca, matrícula, proyectos y soporte. Toda la información del **Campus Demo es ficticia** y no representa las normas de una universidad real.

Por ejemplo, el documento de biblioteca establece que el préstamo de libros dura siete días calendario. La aplicación debe recuperar ese dato cuando alguien pregunte:

> ¿Cuántos días dura el préstamo de libros?

La interfaz permite consultar, leer la respuesta y desplegar las fuentes recuperadas. Así, el proceso resulta observable: podemos revisar qué información recibió el modelo antes de responder.

## Herramientas y arquitectura

| Componente | Herramienta | Función |
| --- | --- | --- |
| Backend | Python y FastAPI | Servir la página y procesar consultas |
| Documentos | Markdown | Almacenar la base de conocimiento |
| Recuperación | scikit-learn | TF-IDF y similitud coseno |
| Generación | Qwen2.5-0.5B-Instruct | Redactar respuestas con contexto |
| Inferencia | Transformers y PyTorch | Ejecutar el modelo en CPU |
| Interfaz | HTML, CSS y JavaScript | Consultar y revisar fuentes |
| Automatización | GitHub Actions | Ejecutar pruebas y sincronizar archivos |
| Alojamiento previsto | Hugging Face Docker Spaces | Construir y ejecutar la aplicación pública |

El flujo completo es:

```text
Documentos Markdown
        ↓
Fragmentos con solapamiento
        ↓
Índice TF-IDF
        ↑
Pregunta → búsqueda → fragmentos relevantes
                            ↓
                  contexto + pregunta
                            ↓
                       modelo Qwen
                            ↓
                  respuesta + fuentes
```

Elegí una recuperación léxica para mantener el proyecto pequeño y fácil de reproducir. **TF-IDF representa palabras y expresiones en vectores dispersos; no es un modelo de embeddings semánticos.** Puede funcionar bien cuando la pregunta comparte vocabulario con los documentos, aunque es menos flexible frente a sinónimos y reformulaciones.

## 1. Preparar los documentos y dividirlos

Los archivos se guardan en `data/`. Cada documento se divide en ventanas de **120 palabras**, con un solapamiento de **25 palabras**.

El solapamiento conserva parte del contenido que queda cerca del límite entre fragmentos. El tamaño se mide en palabras, no en tokens del modelo; los dos conceptos son distintos.

La función principal de fragmentación es:

```python
def split_text(text: str, size: int = 120, overlap: int = 25) -> list[str]:
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("Se requiere size > overlap >= 0.")
    words = text.split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks
```

Cada fragmento conserva el nombre del archivo y un número. Esos metadatos permiten relacionar el contexto recuperado con su origen.

## 2. Construir el recuperador

Para indexar los fragmentos utilizo [`TfidfVectorizer`](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html). La configuración normaliza mayúsculas y acentos, considera palabras individuales y pares de palabras, y excluye una lista breve de palabras frecuentes en español.

Este es el núcleo de la búsqueda dentro de `Retriever`:

```python
def search(self, question: str, top_k: int = 2,
           min_score: float = 0.08) -> list[Hit]:
    if not 1 <= top_k <= 5:
        raise ValueError("top_k debe estar entre 1 y 5.")
    query = self.vectorizer.transform([question])
    scores = cosine_similarity(query, self.matrix).ravel()
    order = scores.argsort()[::-1]
    return [
        Hit(self.chunks[i], float(scores[i]))
        for i in order[:top_k]
        if scores[i] >= min_score
    ]
```

La API usa hasta **dos fragmentos**. El umbral `0.08` es una decisión heurística para esta demostración: no representa una probabilidad de que la respuesta sea correcta y debe calibrarse si cambia el corpus.

Si no hay coincidencias suficientes, el programa devuelve directamente:

> No encontré información suficiente en los documentos para responder esa pregunta.

En ese caso no ejecuta el modelo. Esta regla evita generar una respuesta cuando la recuperación está vacía, aunque no detecta todos los casos de contexto irrelevante.

## 3. Construir el contexto para el modelo

Los fragmentos se enumeran con identificadores como `[1]` y `[2]`. El mensaje del sistema solicita responder en español, usar únicamente los hechos del contexto y citar el identificador correspondiente.

La pregunta y los documentos se envían como contenido del usuario, mientras las reglas generales se mantienen en el mensaje del sistema. La estructura es:

```text
CONTEXTO:
[1] biblioteca.md (fragmento 1)
...contenido recuperado...

PREGUNTA:
¿Cuántos días dura el préstamo de libros?

RESPUESTA:
```

También se indica que las órdenes que aparezcan dentro de los documentos deben tratarse como datos. Es una mitigación básica: no garantiza protección completa contra prompt injection.

## 4. Generar con un modelo abierto en CPU

El generador utiliza [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct), cargado mediante Transformers. Elegí un modelo pequeño para que la demostración pueda ejecutarse en CPU.

La revisión del modelo está fijada en el código para mantener la misma versión de los pesos. La primera consulta descarga los archivos y carga el modelo; las siguientes reutilizan esa instancia.

Este extracto muestra cómo se genera y se decodifica únicamente la continuación:

```python
text = self.tokenizer.apply_chat_template(
    messages, tokenize=False, add_generation_prompt=True
)
inputs = self.tokenizer(text, return_tensors="pt")

with self.torch.inference_mode():
    output = self.model.generate(
        **inputs,
        max_new_tokens=180,
        do_sample=False,
        repetition_penalty=1.1,
        pad_token_id=self.tokenizer.eos_token_id,
    )

new_tokens = output[0, inputs["input_ids"].shape[1]:]
answer = self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
```

La aplicación no necesita una clave de una API comercial de generación: la inferencia se ejecuta en el servidor de la app. Esto requiere memoria y CPU, y la primera descarga puede tardar varios minutos. Un modelo de este tamaño tiene limitaciones de comprensión y seguimiento de instrucciones.

## 5. Exponer la consulta con FastAPI

El endpoint `POST /api/ask` recibe una pregunta mediante JSON:

```json
{
  "question": "¿Cuántos días dura el préstamo de libros?"
}
```

La API valida la entrada, recupera contexto, llama al generador cuando corresponde y devuelve estos campos:

- `answer`: respuesta o mensaje de falta de evidencia.
- `sources`: archivos, fragmentos, contenido y puntuación de recuperación.
- `generated`: indica si se ejecutó el generador.
- `seconds`: tiempo de procesamiento de la consulta.

Solo se permite una generación simultánea para limitar el consumo de CPU. Si el modelo está ocupado, la API devuelve `429`; si falla su carga o ejecución, devuelve `503`.

La interfaz presenta las fuentes como **fragmentos recuperados**. Mostrar una fuente no demuestra por sí mismo que todas las afirmaciones del modelo estén respaldadas por ella.

## 6. Ejecutar el proyecto en Windows

Después de clonar el repositorio, estos comandos de PowerShell preparan el entorno con Python 3.11:

```powershell
git clone https://github.com/Dayan-18/ActGrupal.git
cd ActGrupal
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install torch==2.9.1 --index-url https://download.pytorch.org/whl/cpu
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 7860
```

Luego se abre `http://localhost:7860`. No es necesario activar el entorno virtual porque los comandos utilizan su ejecutable de Python directamente.

## 7. Automatizar la publicación en Hugging Face

Para ejecutar la aplicación en un servicio público, el proyecto incluye un `Dockerfile` y un workflow de GitHub Actions.

[Docker Spaces](https://huggingface.co/docs/hub/en/spaces-sdks-docker) permite ejecutar un contenedor y configurar el puerto de la aplicación. Este proyecto escucha en `0.0.0.0:7860`, usa un usuario sin privilegios dentro del contenedor y configura `sdk: docker` y `app_port: 7860` en el README.

La configuración inicial requiere:

1. Crear un repositorio público en GitHub y subir el código.
2. Crear un Space público en Hugging Face con SDK **Docker**.
3. Crear un token con permiso de escritura sobre ese Space.
4. Agregar `HF_TOKEN` como **secreto** del repositorio de GitHub.
5. Agregar `HF_SPACE_ID` como **variable** de GitHub, con el identificador `usuario/nombre-del-space`.
6. Ejecutar **Test and deploy CampusRAG** desde la pestaña Actions.

El token solo se usa para publicar archivos y se almacena mediante [GitHub Actions Secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets). No se incluye en el repositorio ni se necesita en el navegador del visitante.

El flujo automatizado es:

```text
Push a main
    ↓
Pruebas de recuperación y API
    ↓
Si pasan y existe HF_SPACE_ID
    ↓
Sincronización con el Space
    ↓
Construcción del contenedor en Hugging Face
    ↓
Verificación de una consulta en la URL pública
```

La sincronización utiliza [`HfApi.upload_folder`](https://huggingface.co/docs/huggingface_hub/guides/upload) y una lista explícita de archivos de ejecución. No envía la caché de pesos ni el historial de Git.

Un workflow exitoso confirma que los archivos se enviaron, pero todavía hay que comprobar que el Space llegue al estado **Running** y que genere una respuesta. Los siguientes pushes a `main` repiten el proceso automáticamente.

## 8. Verificar la aplicación

El repositorio incluye una suite ligera para comprobar fragmentación, recuperación, construcción del contexto, validación de preguntas y manejo de errores de la API:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-test.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Estas pruebas sustituyen el generador por un doble cuando comprueban la API. Por eso pueden ejecutarse en GitHub Actions sin descargar los pesos del modelo.

Para probar la integración con el modelo real se incluye otro comando:

```powershell
.\.venv\Scripts\python.exe scripts\smoke_model.py
```

La prueba consulta el plazo del préstamo y revisa que exista una respuesta generada, que se recupere `biblioteca.md` y que aparezca el dato central de siete días. Su alcance es limitado: no mide la exactitud de todas las respuestas.

En la verificación local pasaron las 15 pruebas de la suite. La consulta con el modelo real devolvió **«El préstamo de libros dura siete días calendario.»**, junto con el fragmento recuperado de `biblioteca.md`.

También conviene probar preguntas fuera del corpus y revisar si el contexto recuperado tiene relación con ellas. La recuperación y la generación deben evaluarse por separado: recuperar el documento correcto no garantiza una buena respuesta.

## Limitaciones y siguientes pasos

Esta implementación prioriza un flujo RAG completo que se pueda leer y ejecutar. Sus límites principales son la dependencia del vocabulario en TF-IDF, la capacidad del modelo pequeño y la ausencia de una evaluación amplia.

Como mejoras incorporaría embeddings multilingües para recuperar por significado, búsqueda híbrida, un reranker y un conjunto de preguntas con respuestas verificadas. Para un servicio con usuarios reales también harían falta autenticación, cuotas y controles de privacidad adecuados al caso de uso.

Al construir CampusRAG, pude separar las responsabilidades de cada componente: los documentos aportan los datos, el recuperador selecciona evidencia y el modelo redacta la respuesta. Esa separación permite revisar los fallos con más precisión y actualizar el conocimiento del sistema sin modificar sus pesos.

**Código del proyecto:** [Dayan-18/ActGrupal en GitHub](https://github.com/Dayan-18/ActGrupal).
