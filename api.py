
import logging
import tempfile
import time
import os
import hmac

from pathlib import Path
from threading import RLock

from flask import Flask, request, jsonify
from werkzeug.exceptions import RequestEntityTooLarge
from agente import AgenteMultimodal


# Configuracion de Flask
app = Flask(__name__)


# Configuracion de seguridad
API_KEY = os.getenv("API_KEY")

if not API_KEY:
    raise RuntimeError(
        "La variable de entorno API_KEY no esta configurada."
    )


@app.before_request
def validar_api_key():
    clave_recibida = request.headers.get("X-API-Key", "")

    if not hmac.compare_digest(
        clave_recibida.encode("utf-8"),
        API_KEY.encode("utf-8")
    ):
        return jsonify({
            "error": "Acceso no autorizado."
        }), 401


app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


# Configuracion del monitoreo
RUTA_BASE = Path(__file__).resolve().parent

RUTA_LOGS = RUTA_BASE / "logs"
RUTA_LOGS.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(
            RUTA_LOGS / "api.log",
            encoding="utf-8"
        ),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


# Gestion de sesiones
sesiones = {}
bloqueo = RLock()

MAX_SESIONES = 100
DURACION_SESION = 1800

EXTENSIONES_PERMITIDAS = {
    ".png",
    ".jpg",
    ".jpeg"
}


def obtener_agente(id_sesion):

    ahora = time.monotonic()

    # Eliminar sesiones inactivas
    for clave in list(sesiones):

        if ahora - sesiones[clave]["actividad"] > DURACION_SESION:
            del sesiones[clave]

    # Crear una nueva sesion
    if id_sesion not in sesiones:

        if len(sesiones) >= MAX_SESIONES:

            antigua = min(
                sesiones,
                key=lambda clave: sesiones[clave]["actividad"]
            )

            del sesiones[antigua]

        sesiones[id_sesion] = {
            "agente": AgenteMultimodal(),
            "actividad": ahora
        }

    sesiones[id_sesion]["actividad"] = ahora

    return sesiones[id_sesion]["agente"]


# Endpoint de disponibilidad
@app.route("/salud", methods=["GET"])
def salud():

    return jsonify({
        "estado": "activo",
        "servicio": "Chatbot Multimodal",
        "version": "1.0",
        "modelo_nlp": "SVM + TF-IDF",
        "modelo_visual": "ResNet50"
    }), 200


# Endpoint principal
@app.route("/consulta", methods=["POST"])
def consulta():

    inicio = time.perf_counter()

    try:

        # Recibir JSON o formulario con imagen
        if request.is_json:

            datos = request.get_json(silent=True)

            if not isinstance(datos, dict):

                return jsonify({
                    "error": "JSON invalido"
                }), 400

            mensaje = datos.get("mensaje", "")
            id_sesion = datos.get("id_sesion", "")
            imagen = None

        else:

            mensaje = request.form.get("mensaje", "")
            id_sesion = request.form.get("id_sesion", "")
            imagen = request.files.get("imagen")

        # Validar datos recibidos
        if not isinstance(mensaje, str):

            return jsonify({
                "error": "El mensaje debe ser texto"
            }), 400

        if (
            not isinstance(id_sesion, str)
            or not id_sesion.strip()
            or len(id_sesion) > 128
        ):

            return jsonify({
                "error": "Identificador de sesion invalido"
            }), 400

        mensaje = mensaje.strip()
        id_sesion = id_sesion.strip()

        if len(mensaje) > 2000:

            return jsonify({
                "error": "El mensaje es demasiado largo"
            }), 400

        if not mensaje and not imagen:

            return jsonify({
                "error": "Envia un mensaje o una imagen"
            }), 400

        # Procesamiento de la consulta
        if imagen:

            extension = Path(imagen.filename).suffix.lower()

            if extension not in EXTENSIONES_PERMITIDAS:

                return jsonify({
                    "error": "Formato de imagen no permitido"
                }), 400

            # Almacenamiento temporal de la imagen
            with tempfile.TemporaryDirectory() as carpeta:

                ruta_imagen = (
                    Path(carpeta) / f"documento{extension}"
                )

                imagen.save(ruta_imagen)

                with bloqueo:

                    agente = obtener_agente(id_sesion)

                    resultado = agente.procesar(
                        mensaje,
                        ruta_imagen
                    )

        else:

            with bloqueo:

                agente = obtener_agente(id_sesion)

                resultado = agente.procesar(mensaje)

        # Medicion del tiempo de respuesta
        tiempo = round(
            time.perf_counter() - inicio,
            4
        )

        resultado["tiempo_respuesta_segundos"] = tiempo

        # Registro sin almacenar datos personales
        logger.info(
            "Consulta procesada | Modalidad: %s | Tiempo: %.4f s",
            resultado["modalidad"],
            tiempo
        )

        return jsonify(resultado), 200

    except RequestEntityTooLarge:

        raise

    except Exception:

        logger.error("Error interno al procesar consulta")

        return jsonify({
            "error": "No fue posible procesar la consulta"
        }), 500


# Endpoint para reiniciar conversaciones
@app.route("/reiniciar", methods=["POST"])
def reiniciar():

    datos = request.get_json(silent=True)

    if not isinstance(datos, dict):

        return jsonify({
            "error": "JSON invalido"
        }), 400

    id_sesion = datos.get("id_sesion", "")

    if not isinstance(id_sesion, str) or not id_sesion.strip():

        return jsonify({
            "error": "Identificador de sesion invalido"
        }), 400

    with bloqueo:

        sesiones.pop(id_sesion.strip(), None)

    return jsonify({
        "estado": "conversacion reiniciada"
    }), 200


# Manejo de archivos demasiado grandes
@app.errorhandler(413)
def archivo_demasiado_grande(error):

    return jsonify({
        "error": "El archivo supera el limite permitido de 10 MB"
    }), 413


# Iniciar servidor
if __name__ == "__main__":

    logger.info("Iniciando API REST del chatbot")

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
