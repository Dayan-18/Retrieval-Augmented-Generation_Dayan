# Verificación local

Fecha: 6 de diciembre de 2026. Entorno: Windows, Python 3.11.9, PyTorch 2.9.1+cpu, Transformers 4.57.3.

## Resultados comprobados

- **15 pruebas unitarias y de API:** aprobadas con `python -m unittest discover -s tests -v`.
- **Inferencia real:** aprobada con `python scripts/smoke_model.py`, sin doble del generador.
- **Pregunta real:** ¿Cuántos días dura el préstamo de libros?
- **Respuesta real:** El préstamo de libros dura siete días calendario.
- **Fuente recuperada:** `biblioteca.md`, fragmento 1, similitud coseno `0.2635`.
- **Primera consulta:** 104.51 segundos en este entorno, incluyendo descarga y carga inicial. No es un benchmark ni una estimación del tiempo en la nube.
- **Dependencias:** `pip check` sin incompatibilidades declaradas.
- **Interfaz:** captura de escritorio inspeccionada y vista móvil de 390 px inspeccionada sin desbordamiento horizontal.
- **Formulario web:** envío real desde el navegador a la API con vocabulario fuera del corpus; se mostró el mensaje de falta de evidencia y se rehabilitó el botón.
- **Configuración:** sintaxis Python y JavaScript, YAML del workflow, metadatos Docker Spaces, enlaces locales y sintaxis del script PowerShell comprobados.

El modelo no incluyó una cita numérica en la respuesta real anterior, pese a que el prompt la solicita. La aplicación muestra la evidencia recuperada por separado. No se afirma que las citas generadas sean fiables ni que todas las respuestas estén validadas.

## Verificación pendiente al publicar

No se creó ni publicó un repositorio remoto, un Space ni un artículo desde las cuentas del usuario. El usuario hará el push y configurará el Space siguiendo `PUBLICAR.md`.

El contenedor Docker no se construyó localmente porque el motor de Docker Desktop no estaba activo. El Dockerfile está preparado, pero la construcción en Hugging Face y una consulta en su URL pública deben verificarse después de configurar la publicación.

La suite ligera que ejecuta GitHub Actions usa un doble del generador en las pruebas de API. No evalúa el LLM ni certifica el despliegue en la nube.
