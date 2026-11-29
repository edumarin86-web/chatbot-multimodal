
import os
import uuid
import requests
import streamlit as st
from infografias import obtener_infografia


# Configuracion general
st.set_page_config(
    page_title="Asistente de Servicios Escolares",
    page_icon="🎓",
    layout="wide"
)

# Configuracion de la conexion con el backend
try:
    API_URL = st.secrets.get(
        "API_URL",
        os.getenv("API_URL", "http://127.0.0.1:5001")
    )
except FileNotFoundError:
    API_URL = os.getenv(
        "API_URL",
        "http://127.0.0.1:5001"
    )

API_URL = API_URL.rstrip("/")

# Credenciales de acceso al backend
API_KEY = st.secrets["API_KEY"]

HEADERS = {
    "X-API-Key": API_KEY
}


# Estado de la conversacion
if "id_sesion" not in st.session_state:
    st.session_state.id_sesion = str(uuid.uuid4())

if "mensajes" not in st.session_state:
    st.session_state.mensajes = []

if "version_carga" not in st.session_state:
    st.session_state.version_carga = 0


# Verificar disponibilidad de la API

def verificar_api():
    try:
        respuesta = requests.get(
            f"{API_URL}/salud",
            headers=HEADERS,
            timeout=5
        )
        return respuesta.status_code == 200

    except requests.RequestException:
        return False



# Enviar consulta al agente

def enviar_consulta(mensaje, imagen=None):
    datos = {
        "mensaje": mensaje,
        "id_sesion": st.session_state.id_sesion
    }

    try:
        if imagen is not None:
            archivos = {
                "imagen": (
                    imagen.name,
                    imagen.getvalue(),
                    imagen.type
                )
            }

            respuesta = requests.post(
                f"{API_URL}/consulta",
                data=datos,
                files=archivos,
                headers=HEADERS,
                timeout=60
            )

        else:
            respuesta = requests.post(
                f"{API_URL}/consulta",
                json=datos,
                headers=HEADERS,
                timeout=60
            )

        resultado = respuesta.json()

        if respuesta.status_code != 200:
            return {
                "respuesta": resultado.get(
                    "error",
                    "Ocurrio un error en la consulta."
                )
            }

        return resultado

    except (requests.RequestException, ValueError):
        return {
            "respuesta": (
                "No fue posible establecer "
                "comunicacion con el servidor."
            )
        }

# Barra lateral
with st.sidebar:

    st.header("Panel de control")

    if verificar_api():
        st.success("Servicio disponible")
    else:
        st.error("Servicio no disponible")

    st.divider()

    confirmar = st.checkbox(
        "Confirmar reinicio de conversación"
    )

    if st.button(
        "Nueva conversación",
        use_container_width=True,
        disabled=not confirmar
    ):

        try:            
            requests.post(
                f"{API_URL}/reiniciar",
                json={"id_sesion": st.session_state.id_sesion},
                headers=HEADERS,
                timeout=5
            )

        except requests.RequestException:
            pass

        st.session_state.id_sesion = str(uuid.uuid4())
        st.session_state.mensajes = []
        st.session_state.version_carga += 1

        st.rerun()

    st.divider()

    st.subheader("Información")

    with st.expander("Tecnologías utilizadas"):

        st.markdown("""
        - SVM y TF-IDF
        - ResNet50
        - Agente inteligente híbrido
        - Flask REST
        - Streamlit
        """)

    st.divider()

    st.caption("Versión 1.0")
    st.caption("Prototipo académico")


# Encabezado principal
st.markdown("""
<style>

.block-container {
    padding-top: 2.5rem;
    padding-bottom: 2rem;
    max-width: 1100px;
}

.encabezado {
    background: linear-gradient(
        120deg, #006B54, #009B77
    );
    padding: 28px;
    border-radius: 16px;
    margin-bottom: 20px;
    color: white;
}

.encabezado h1 {
    font-size: 30px;
    color: white;
    margin: 8px 0;
    padding: 0;
}

.encabezado p {
    color: #E0F5ED;
    margin: 5px 0;
}

.institucion {
    font-size: 12px;
    letter-spacing: 2px;
    font-weight: 600;
}

.aviso-privacidad {
    background: #F4F7F6;
    border-left: 4px solid #006B54;
    padding: 14px;
    border-radius: 8px;
    margin-bottom: 20px;
    font-size: 14px;
    color: #263832;
}

</style>

<div class="encabezado">
    <div class="institucion">
        TECMILENIO | CAMPUS CANCÚN
    </div>
    <h1>Asistente de Servicios Escolares</h1>
    <p>Inteligencia artificial multimodal</p>
</div>

<div class="aviso-privacidad">
    <strong>Prototipo académico</strong><br>
    Realiza consultas sobre trámites escolares.
    Utiliza únicamente documentos de prueba
    sin datos personales.
</div>
""", unsafe_allow_html=True)



# Mostrar respuesta del agente
def mostrar_respuesta(resultado):

    st.markdown(resultado["respuesta"])

    # Mostrar la infografía correspondiente
    if resultado.get("mostrar_infografia", False):

        intencion = resultado.get("intencion")
        ruta_imagen = obtener_infografia(intencion)

        if ruta_imagen is not None:

            st.image(
                str(ruta_imagen),
                caption="Información del trámite",
                width="stretch"
            )

    documento = resultado.get("documento")

    if documento:

        with st.expander("Análisis visual del documento"):

            st.metric(
                "Confianza visual",
                f"{documento['confianza']:.2%}"
            )

            for categoria, probabilidad in (
                documento["probabilidades"].items()
            ):

                nombre = categoria.replace("_", " ").capitalize()

                st.write(
                    f"{nombre}: {probabilidad:.2%}"
                )

                st.progress(float(probabilidad))

    tiempo = resultado.get("tiempo_respuesta_segundos")

    if tiempo is not None:

        st.caption(
            f"Tiempo de respuesta: {tiempo:.4f} segundos"
        )


# Mensaje inicial
if not st.session_state.mensajes:

    with st.chat_message("assistant", avatar="🎓"):

        st.write(
            "¡Hola! Soy el asistente de Servicios Escolares. "
            "¿En qué puedo ayudarte?"
        )


# Mostrar historial
for elemento in st.session_state.mensajes:

    avatar = "🎓" if elemento["rol"] == "assistant" else "👤"

    with st.chat_message(elemento["rol"], avatar=avatar):

        if elemento["rol"] == "usuario":

            st.write(elemento["contenido"])

            if elemento.get("archivo"):
                st.caption(
                    f"Documento adjunto: {elemento['archivo']}"
                )

        else:

            mostrar_respuesta(elemento["resultado"])


# Carga de documentos
imagen = st.file_uploader(
    "Adjuntar documento",
    type=["png", "jpg", "jpeg"],
    key=f"imagen_{st.session_state.version_carga}"
)

if imagen is not None:

    st.image(
        imagen,
        caption="Documento seleccionado",
        width=200
    )


# Entrada de texto
mensaje = st.chat_input(
    "Escribe tu consulta..."
)


# Permitir consultas exclusivamente visuales
enviar_imagen = False

if imagen is not None:

    enviar_imagen = st.button(
        "Analizar documento"
    )


# Procesar consulta
if mensaje or enviar_imagen:

    texto = mensaje or ""

    if imagen is not None:

        nombre_archivo = imagen.name

    else:

        nombre_archivo = None

    st.session_state.mensajes.append({
        "rol": "usuario",
        "contenido": texto or "Analizar documento adjunto",
        "archivo": nombre_archivo
    })

    with st.spinner("Procesando consulta..."):

        resultado = enviar_consulta(
            texto,
            imagen
        )

    st.session_state.mensajes.append({
        "rol": "assistant",
        "resultado": resultado
    })

    st.session_state.version_carga += 1

    st.rerun()
