
from nlp import detectar_intenciones_svm, normalizar_texto
from nltk.tokenize import wordpunct_tokenize
from vision import clasificar_documento
from ocr import identificar_documento_ocr

from respuestas import (
    obtener_respuesta,
    OPCIONES_CERTIFICADO,
    RESPUESTA_DESCONOCIDA
)

# Umbral provisional de confianza visual
UMBRAL_VISUAL = 0.65

# Relacion entre categorias visuales e intenciones
MAPA_DOCUMENTOS = {
    "certificado_parcial": "certificado_parcial",
    "certificado_terminacion": "certificado_terminacion",
    "constancia_estudios": "constancia",
    "historial_academico": "historial_academico"
}


def detectar_regla_certificado(mensaje):

    texto = normalizar_texto(mensaje)
    tokens = set(wordpunct_tokenize(texto))

    certificados = {
        "certificado",
        "certificados"
    }

    if not tokens.intersection(certificados):
        return None

    # Identificar solicitudes de duplicado
    if tokens.intersection({
        "duplicado",
        "duplicados",
        "reposicion"
    }):
        return "duplicado_certificado"

    # Conservar otros tramites relacionados
    if tokens.intersection({
        "apostilla",
        "apostillar",
        "apostillado",
        "autenticidad",
        "recuperar",
        "recuperacion",
        "validar",
        "validacion"
    }):
        return None

    # Identificar certificado parcial
    if tokens.intersection({
        "parcial",
        "parciales"
    }):
        return "certificado_parcial"

    # Identificar certificado de terminacion
    if tokens.intersection({
        "terminacion",
        "total",
        "final"
    }):
        return "certificado_terminacion"

    # Certificado sin especificar
    return "certificado"

def detectar_consulta_generica(mensaje):

    texto = normalizar_texto(mensaje)

    frases_genericas = (
        "documento como este",
        "documento como el de la imagen",
        "que documento es",
        "que tipo de documento es",
        "tramitar este documento",
        "solicitar este documento",
        "necesito este documento",
        "quiero este documento",
        "obtener este documento"
    )

    return any(
        frase in texto
        for frase in frases_genericas
    )

class AgenteMultimodal:

    def __init__(self):

        self.menu_activo = False

    def procesar(self, mensaje="", ruta_imagen=None):

        mensaje = mensaje.strip()

        intencion = None
        resultado_visual = None

        # Validar entrada
        if not mensaje and ruta_imagen is None:

            return {
                "modalidad": "ninguna",
                "intencion": None,
                "documento": None,
                "respuesta": "Escribe una consulta o adjunta una imagen."
            }

        # Identificar modalidad
        if mensaje and ruta_imagen is not None:
            modalidad = "multimodal"

        elif ruta_imagen is not None:
            modalidad = "imagen"

        else:
            modalidad = "texto"

        # Gestion del menu contextual
        if self.menu_activo and modalidad == "texto":

            if mensaje in OPCIONES_CERTIFICADO:

                intencion = OPCIONES_CERTIFICADO[mensaje]
                self.menu_activo = False

                return {
                    "modalidad": modalidad,
                    "intencion": intencion,
                    "documento": None,
                    "respuesta": obtener_respuesta(intencion),
                    "mostrar_infografia": True
                }

            if mensaje.isdigit():

                return {
                    "modalidad": modalidad,
                    "intencion": "certificado",
                    "documento": None,
                    "respuesta": obtener_respuesta("certificado")
                }

            self.menu_activo = False

        # Procesamiento NLP
        if mensaje:

            intenciones = detectar_intenciones_svm(mensaje)

            if intenciones:
                intencion = intenciones[0]

            # Complementar la prediccion mediante reglas
            intencion_regla = detectar_regla_certificado(
                mensaje
            )

            if intencion_regla is not None:

                intencion = intencion_regla


        # Procesamiento visual
        if ruta_imagen is not None:

            try:

                resultado_visual = clasificar_documento(
                    ruta_imagen
                )

            except Exception:

                return {
                    "modalidad": modalidad,
                    "intencion": intencion,
                    "documento": None,
                    "respuesta": (
                        "No fue posible procesar la imagen. "
                        "Verifica que sea un archivo valido."
                    )
                }

            categoria = resultado_visual["categoria"]
            confianza = resultado_visual["confianza"]


            # Analisis complementario mediante OCR
            try:
                categoria_ocr = identificar_documento_ocr(
                    ruta_imagen
                )
            except Exception:
                categoria_ocr = None

            resultado_visual["categoria_ocr"] = categoria_ocr

            # Resolver discrepancias entre ResNet50 y OCR
            if categoria_ocr is not None:

                if categoria_ocr != categoria:

                    return {
                        "modalidad": modalidad,
                        "intencion": intencion,
                        "documento": resultado_visual,
                        "respuesta": (
                            "He detectado una diferencia entre "
                            "el analisis visual y el reconocimiento "
                            "de texto.\n\n"
                            f"ResNet50: {categoria.replace('_', ' ')}.\n\n"
                            f"OCR: {categoria_ocr.replace('_', ' ')}.\n\n"
                            "¿Sobre cual de estos documentos "
                            "necesitas informacion?"
                        ),
                        "mostrar_infografia": False
                    }


            # Validar confianza visual
            if confianza < UMBRAL_VISUAL:

                return {
                    "modalidad": modalidad,
                    "intencion": intencion,
                    "documento": resultado_visual,
                    "respuesta": (
                        "No tengo suficiente confianza para "
                        "identificar el documento. "
                        "Adjunta una imagen mas clara o "
                        "indica el tipo de documento."
                    )
                }

            intencion_visual = MAPA_DOCUMENTOS.get(
                categoria
            )

            # Fusion multimodal
            if (
                intencion in (None, "saludo")
                or detectar_consulta_generica(mensaje)
            ):
                intencion = intencion_visual

            elif intencion == "certificado":

                if intencion_visual in (
                    "certificado_parcial",
                    "certificado_terminacion"
                ):
                    intencion = intencion_visual
                else:
                    return {
                        "modalidad": modalidad,
                        "intencion": intencion,
                        "documento": resultado_visual,
                        "respuesta": (
                            "La imagen no parece corresponder "
                            "a un certificado. ¿Sobre qué "
                            "documento necesitas información?"
                     ),
                        "mostrar_infografia": False
                    }

            elif (
                intencion in MAPA_DOCUMENTOS.values()
                and intencion != intencion_visual
            ):

                return {
                    "modalidad": modalidad,
                    "intencion": intencion,
                    "documento": resultado_visual,
                    "respuesta": (
                        "La consulta y el documento adjunto "
                        "parecen corresponder a documentos "
                        "diferentes. ¿Sobre cual necesitas "
                        "informacion?"
                    )
                }

        # Generar respuesta
        if intencion is None:

            respuesta = RESPUESTA_DESCONOCIDA

        else:

            respuesta = obtener_respuesta(intencion)

        # Activar menu de certificados
        self.menu_activo = intencion == "certificado"

        # Incorporar informacion visual
        if resultado_visual is not None:

            nombre_documento = (
                resultado_visual["categoria"]
                .replace("_", " ")
            )

            confianza = resultado_visual["confianza"]

            respuesta = (
                f"Documento identificado: {nombre_documento}.\n"
                f"Confianza visual: {confianza:.2%}.\n\n"
                f"{respuesta}\n\n"
                "La clasificacion no acredita la autenticidad "
                "ni la validez oficial del documento."
            )

        return {
            "modalidad": modalidad,
            "intencion": intencion,
            "documento": resultado_visual,
            "respuesta": respuesta,
            "mostrar_infografia": intencion is not None
        }


# Pruebas independientes
if __name__ == "__main__":

    from pathlib import Path

    agente = AgenteMultimodal()

    ruta_base = Path(__file__).resolve().parent

    imagen_demo = (
        ruta_base
        / "documentos_demo"
        / "demo_certificado_parcial.png"
    )

    pruebas = [
        ("Hola, buenos dias", None),
        ("Necesito una constancia de estudios", None),
        ("Necesito un certificado", None),
        ("2", None),
        ("", imagen_demo),
        ("Necesito un certificado", imagen_demo),
        ("Necesito una constancia de estudios", imagen_demo),
        ("xyzabc", None)
    ]

    for mensaje, imagen in pruebas:

        resultado = agente.procesar(mensaje, imagen)

        print("\n" + "-" * 60)
        print("Consulta:", mensaje)
        print("Imagen:", imagen)
        print("Modalidad:", resultado["modalidad"])
        print("Intencion:", resultado["intencion"])
        print("Respuesta:", resultado["respuesta"])
