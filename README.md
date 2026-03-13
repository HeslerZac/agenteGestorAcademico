# Agente de Gestión Académica

Este es el código del laboratorio para la construcción del Agente. Básicamente, es un script en Python que lee un archivo CSV con las tareas, analiza las fechas usando Gemini 2.5 Flash, y automáticamente te crea los eventos en Google Calendar o te manda un correo de alerta si el tiempo se acaba.

## ¿Qué hace el sistema exactamente?
- Revisa el archivo `tareas.csv` donde están los proyectos y exámenes.
- Agenda un evento en Calendar 60 minutos antes de la entrega para cualquier tarea que esté pendiente.
- Si la fecha límite ya pasó (o está muy cerca) y el estado no es "Entregado", lanza un correo de emergencia vía Gmail.

## Detalles de la Arquitectura
**Nota técnica importante:** Para hacer el sistema más eficiente, en lugar de levantar servidores MCP separados para cada servicio (lo cual consume más memoria y recursos locales), integré las herramientas directamente en el código mediante *Native Function Calling*. De esta forma, el modelo interactúa de forma directa y síncrona con las funciones de Python para controlar el Calendar y Gmail sin intermediarios innecesarios.

## Configuración para probarlo (Setup)
Por cuestiones de seguridad (y buenas prácticas), los archivos `.env` y `credentials.json` están excluidos en el `.gitignore`. Para hacerlo correr en otro equipo, hay que crear un archivo `.env` en la raíz con la siguiente estructura:

```env
GOOGLE_API_KEY=tu_clave_de_gemini
GMAIL_USER=tu_correo_remitente@gmail.com
GMAIL_APP_PASSWORD=password_de_aplicacion_de_16_caracteres
USER_EMAIL=correo_donde_recibir_las_alertas@gmail.com

También hay que poner el archivo credentials.json de Google Cloud en la misma carpeta principal.

Cómo ejecutarlo
Una vez configurado el entorno, solo hay que correr el script principal desde la terminal:

python agent/main.py