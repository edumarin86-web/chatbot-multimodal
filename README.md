
# Chatbot Multimodal de Servicios Escolares

## Descripción

Prototipo académico de un asistente inteligente multimodal
orientado a la atención de consultas sobre trámites escolares,
desarrollado en el contexto de Universidad Tecmilenio,
Campus Cancún.

El sistema permite procesar consultas textuales e imágenes
de documentos escolares mediante técnicas de inteligencia
artificial y reglas de decisión.

## Objetivo

Facilitar el acceso a información sobre trámites escolares
mediante una interfaz conversacional que integra procesamiento
del lenguaje natural, visión computacional y un agente
inteligente híbrido.

## Tecnologías utilizadas

- Python 3.13
- TF-IDF
- Support Vector Machine (SVM)
- ResNet50
- TensorFlow y Keras
- Tesseract OCR
- Pytesseract
- Scikit-learn
- Flask REST API
- Streamlit
- Cloudflare Tunnel
- Git y GitHub

## Funcionalidades

- Reconocimiento de 18 intenciones textuales.
- Clasificación de cuatro tipos de documentos escolares.
- Procesamiento de consultas multimodales.
- Reconocimiento óptico de caracteres.
- Detección de discrepancias entre OCR y ResNet50.
- Gestión de conversaciones independientes.
- Presentación de 13 infografías informativas.
- Monitoreo de tiempos de respuesta.
- Validación de archivos y gestión de errores.
- Autenticación de solicitudes a la API mediante API Key.
- Gestión temporal de archivos adjuntos.

## Arquitectura

```text
Usuario
   |
Streamlit
   |
Solicitud HTTP + API Key
   |
API REST Flask
   |
Agente inteligente híbrido
   |
   |-- NLP: TF-IDF + SVM
   |-- Visión computacional: ResNet50
   |-- Reconocimiento textual: Tesseract OCR
   |-- Reglas de decisión
   |
Respuesta e infografía
```

## Resultados experimentales

### Procesamiento del lenguaje natural

- Dataset: 360 consultas sintéticas.
- Intenciones: 18.
- Entrenamiento: 288 consultas.
- Prueba: 72 consultas.
- Exactitud: 83.33%.

### Visión computacional

- Dataset: 200 documentos sintéticos.
- Categorías: 4.
- Entrenamiento: 120 imágenes.
- Validación: 40 imágenes.
- Prueba: 40 imágenes.
- Exactitud de validación: 90%.
- Exactitud de prueba: 100%.

Los resultados corresponden a conjuntos de datos sintéticos
y no garantizan el mismo desempeño con documentos reales.

### Reconocimiento óptico de caracteres

El OCR se incorporó como mecanismo complementario para
mitigar errores de clasificación visual.

Cuando existe una discrepancia entre ResNet50 y OCR,
el agente solicita confirmación al usuario antes de
mostrar información del trámite.

El OCR no modifica las predicciones originales de ResNet50
ni las métricas obtenidas durante su evaluación.

## Estructura del proyecto

```text
Chatbot_Multimodal/
|-- app.py
|-- api.py
|-- agente.py
|-- nlp.py
|-- vision.py
|-- ocr.py
|-- respuestas.py
|-- infografias.py
|-- entrenar_nlp.py
|-- requirements.txt
|-- requirements_backend.txt
|-- modelo/
|-- datasets/
|-- dataset_visual/
|-- documentos_demo/
|-- infografias/
|-- .streamlit/
|   |-- config.toml
|-- .gitignore
|-- README.md
```

## Instalación local

### 1. Clonar el repositorio

```bash
git clone https://github.com/edumarin86-web/chatbot-multimodal.git
cd chatbot-multimodal
```

Si el repositorio es privado, se requiere acceso autorizado.

### 2. Crear un entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar las dependencias

```bash
python -m pip install -r requirements_backend.txt
python -m pip install -r requirements.txt
```

### 4. Instalar Tesseract OCR

En macOS, mediante Homebrew:

```bash
brew install tesseract tesseract-lang
```

Verificar la instalación:

```bash
tesseract --version
tesseract --list-langs
```

El idioma español (spa) debe estar disponible.

## Configuración de seguridad

### 1. Generar una clave privada

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 2. Configurar los secretos de Streamlit

Crear el archivo local:

```text
.streamlit/secrets.toml
```

Agregar el siguiente contenido:

```toml
API_URL = "http://127.0.0.1:5001"
API_KEY = "REEMPLAZAR_CON_CLAVE_GENERADA"
```

La clave debe sustituirse por el valor generado anteriormente.

Este archivo está excluido del repositorio mediante
.gitignore y no debe compartirse públicamente.

## Ejecución

### Backend

En la primera terminal, activar el entorno virtual:

```bash
source .venv/bin/activate
```

Cargar la clave privada como variable de entorno:

```bash
export API_KEY="$(python -c 'import tomllib; print(tomllib.load(open(".streamlit/secrets.toml", "rb"))["API_KEY"])')"
```

Iniciar el servidor:

```bash
python api.py
```

### Frontend

En una segunda terminal, activar el entorno virtual:

```bash
source .venv/bin/activate
```

Iniciar Streamlit:

```bash
python -m streamlit run app.py
```

### Direcciones locales

- Backend: http://127.0.0.1:5001
- Frontend: http://localhost:8501

## API REST

| Método | Endpoint | Función |
|--------|----------|---------|
| GET | /salud | Verificar disponibilidad del servicio |
| POST | /consulta | Procesar consultas textuales y multimodales |
| POST | /reiniciar | Reiniciar una sesión de conversación |

Todos los endpoints requieren una clave válida mediante
el encabezado HTTP X-API-Key.

Las solicitudes sin una clave válida reciben una respuesta
HTTP 401 (acceso no autorizado).


## Despliegue

La aplicación se encuentra desplegada en Streamlit Community
Cloud, utilizando GitHub como repositorio de código fuente
y Cloudflare Tunnel para establecer la comunicación segura
con el backend Flask ejecutado localmente.

### URL pública de la aplicación

https://chatbot-multimodal-tecmilenio.streamlit.app

### Arquitectura de despliegue

```text
Usuario (computadora o dispositivo móvil)
   |
Internet
   |
Streamlit Community Cloud
   |
HTTPS + API Key
   |
Cloudflare Tunnel
   |
Backend Flask local
   |
Agente inteligente híbrido
   |-- NLP: TF-IDF + SVM
   |-- Visión computacional: ResNet50
   |-- Tesseract OCR
   |-- Reglas de decisión
   |
Respuesta e infografía
```

### Configuración del despliegue

El frontend se encuentra vinculado al repositorio GitHub
y utiliza las siguientes variables en el apartado de secretos
de Streamlit Community Cloud:

- API_URL: dirección HTTPS proporcionada por Cloudflare Tunnel.
- API_KEY: clave privada de autenticación del backend.

Las credenciales no se encuentran almacenadas en el
repositorio de código fuente.

### Pruebas funcionales del despliegue

| Prueba | Resultado |
|--------|-----------|
| Conectividad con la API REST | Satisfactorio |
| Rechazo de solicitudes sin API Key | Satisfactorio |
| Consulta mediante texto | Satisfactorio |
| Clasificación de imágenes | Satisfactorio |
| Consulta multimodal | Satisfactorio |
| Detección de discrepancias entre texto e imagen | Satisfactorio |
| Presentación de infografías | Satisfactorio |
| Reinicio de conversación | Satisfactorio |
| Acceso público sin inicio de sesión | Satisfactorio |
| Acceso desde un dispositivo con datos móviles | Satisfactorio |
| Adaptación de infografías a dispositivos móviles | Satisfactorio |

### Disponibilidad del servicio

El despliegue utiliza una arquitectura distribuida en la
que el frontend se encuentra alojado en la nube y el
backend se ejecuta en un equipo local.

Para mantener disponible el servicio, el equipo local debe
permanecer encendido, conectado a internet y con Flask y
Cloudflare Tunnel en ejecución.

La dirección del túnel temporal puede cambiar al reiniciarlo.
En ese caso, será necesario actualizar la variable API_URL
en los secretos de Streamlit Community Cloud.

Como mejora futura, se contempla migrar el backend a una
infraestructura permanente en la nube para eliminar la
dependencia del equipo local.

### Estado actual

- Despliegue realizado y validado.
- Aplicación pública funcional.
- Acceso remoto comprobado desde una red móvil.
- Integración multimodal operativa.
- Versión funcional: 1.0.
- Fecha de validación: 29 de noviembre de 2026.

La aplicación constituye un prototipo académico y no
un servicio institucional en producción.


## Seguridad, privacidad y ética

- Uso de datos sintéticos para el entrenamiento.
- Uso de documentos sintéticos para demostraciones públicas.
- Procesamiento temporal de imágenes.
- Eliminación de archivos temporales después del procesamiento.
- Autenticación de solicitudes a la API mediante API Key.
- Comparación segura de claves mediante HMAC compare_digest.
- Validación de extensiones y tamaño de archivos.
- Exclusión de credenciales y registros privados del repositorio.
- Exclusión de documentos reales utilizados en pruebas locales.
- Separación de conversaciones mediante identificadores de sesión.
- Registro de información operativa sin almacenar el contenido
  de las consultas ni el texto extraído mediante OCR.
- La clasificación no acredita la autenticidad ni la validez
  oficial de los documentos.

El sistema constituye un prototipo académico y no representa
un servicio institucional oficial.

No deben cargarse documentos que contengan datos personales
o información confidencial en la demostración pública.

## Limitaciones

- Dataset visual de tamaño reducido.
- Capacidad de generalización a documentos reales no validada.
- Posibles errores de clasificación de intenciones textuales.
- Dependencia de la calidad de las imágenes.
- Posibles errores de reconocimiento textual y visual.
- Dependencia de la disponibilidad del backend local.
- Dependencia de un túnel temporal para el despliegue.
- Ausencia de autenticación individual de usuarios finales.
- Ausencia de mecanismos avanzados de limitación de solicitudes.
- Uso de un servidor Flask de desarrollo.
- Arquitectura experimental no destinada a producción.

## Mejoras futuras

- Ampliación y diversificación de los datasets.
- Evaluación con documentos anonimizados independientes.
- Calibración de la confianza del modelo visual.
- Fortalecimiento de la seguridad y escalabilidad.
- Implementación de autenticación de usuarios.
- Implementación de límites de solicitudes.
- Despliegue permanente del backend.
- Implementación de un servidor adecuado para producción.

## Autor

Eduardo Enrique Marin Barrios

Universidad Tecmilenio - Campus Cancún

Proyecto académico, 2026.
