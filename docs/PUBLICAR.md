# Publicar CampusRAG y el artículo

## 1. Subir a GitHub

El repositorio local ya tiene rama `main`, un commit y la identidad de Git configurada solo para este proyecto:

- Usuario: `Dayan-18`
- Correo: `dj2022075749@virtual.upt.pe`

Crea un repositorio **público** en <https://github.com/new> llamado **ActGrupal**. Déjalo vacío: no agregues README, licencia ni `.gitignore` desde GitHub.

Después pega estos comandos en PowerShell:

```powershell
cd C:\Users\LENOVO\Downloads\ActGrupal
git remote add origin https://github.com/Dayan-18/ActGrupal.git
git push -u origin main
```

Si GitHub solicita iniciar sesión, usa tu cuenta `Dayan-18`. Configurar el autor del commit no inicia sesión en GitHub.

Si elegiste otro nombre para el repositorio, cambia la URL anterior y el enlace del apartado “Código del proyecto” del artículo antes de publicarlo.

## 2. Activar el despliegue en la nube

1. En <https://huggingface.co/join>, inicia sesión o crea una cuenta.
2. En <https://huggingface.co/new-space>, crea `campusrag` como **Public**, SDK **Docker**, plantilla vacía y hardware CPU disponible en tu cuenta. No hace falta que el usuario de Hugging Face coincida con `Dayan-18`.
3. Copia el identificador del Space: por ejemplo, `miusuario/campusrag`. Usa tu usuario real, no el ejemplo.
4. En <https://huggingface.co/settings/tokens>, crea un token con permiso de escritura para tu Space. Un token de solo lectura no sirve para desplegar.
5. En GitHub abre tu repositorio → **Settings → Secrets and variables → Actions**.
6. Pestaña **Secrets** → **New repository secret**: nombre `HF_TOKEN`; valor: tu token. No lo pegues en código ni en el artículo.
7. Pestaña **Variables** → **New repository variable**: nombre `HF_SPACE_ID`; valor: el identificador copiado, sin `https://`.
8. Abre **Actions → Test and deploy CampusRAG → Run workflow → main → Run workflow**.
9. Verifica que los trabajos `test` y `deploy` terminen correctamente. Después abre tu Space y espera el estado **Running**. Prueba la pregunta de la biblioteca; la primera consulta descarga el modelo.

La URL de tu app será `https://huggingface.co/spaces/TU_USUARIO_HF/campusrag`. No compartas esa URL como una demo funcionando hasta haber comprobado una respuesta real.

Cada siguiente `git push` a `main` ejecutará las pruebas y actualizará el Space. Si está inactivo, el servicio puede suspender la app según las condiciones vigentes del proveedor; vuelve a abrirlo antes de presentar la actividad.

## 3. Copiar y pegar en Dev.to

En <https://dev.to/new>:

**Título** (campo de título, separado del cuerpo):

```text
Construí una aplicación RAG con Python y preparé su despliegue automático en Hugging Face
```

**Etiquetas** (agrégalas en el campo de tags; Dev.to admite hasta cuatro):

```text
python, ai, beginners, tutorial
```

**Cuerpo:** copia todo el contenido de `docs/articulo-devto.md` y pégalo en el editor. El archivo contiene únicamente el cuerpo; no lleva front matter ni instrucciones privadas. El artículo describe la implementación y enseña el despliegue sin afirmar una publicación que todavía no ha ocurrido.

Cuando la demo funcione, puedes agregar al inicio del cuerpo una línea con tu enlace real:

```markdown
**Demo pública:** [Probar CampusRAG](PEGA_AQUI_LA_URL_REAL_DE_TU_SPACE)
```

Reemplaza el texto entre paréntesis antes de pegar esa línea opcional. Revisa la vista previa y publica desde tu cuenta. Cada integrante debe publicar desde su propia cuenta si así lo pide la actividad.

## 4. Guardar los enlaces para entregar

Después de publicar, este comando crea un ZIP con los enlaces del artículo, repositorio y aplicación. Sustituye únicamente las dos URLs indicadas por los enlaces reales:

```powershell
cd C:\Users\LENOVO\Downloads\ActGrupal
.\scripts\Preparar-Entrega.ps1 -ArticuloUrl "https://dev.to/TU_USUARIO/TU_ARTICULO" -DemoUrl "https://huggingface.co/spaces/TU_USUARIO_HF/campusrag"
```

Obtendrás `entrega/Actividad-RAG-Dayan-18.zip`. Comparte los enlaces y sube ese ZIP donde corresponda. El artículo, la aplicación y el ZIP final requieren que completes esas publicaciones con tus cuentas.
