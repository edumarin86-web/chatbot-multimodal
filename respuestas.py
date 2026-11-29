
# Base de conocimiento del chatbot

respuestas = {
    "saludo": "¡Hola! Soy el asistente de Servicios Escolares de Tecmilenio Campus Cancún. ¿En qué puedo ayudarte?",

    "constancia": "Puedo orientarte sobre el trámite de constancias de estudios.",

    "certificado_parcial": "Has seleccionado el trámite de certificado parcial. Puedo proporcionarte información sobre sus requisitos, costo y tiempo de emisión.",

    "duplicado_certificado": "Has seleccionado el trámite de duplicado de certificado total. Puedo proporcionarte información sobre sus requisitos, costo y tiempo de emisión.",

    "certificado_terminacion": "Has seleccionado el certificado de terminación de estudios. Puedo orientarte sobre este documento.",

    "certificado": (
        "¿Qué tipo de certificado necesitas?\n"
        "1. Certificado parcial.\n"
        "2. Duplicado de certificado total.\n"
        "3. Certificado de terminación."
    ),

    "titulacion": "Puedo orientarte sobre el proceso de titulación.",

    "despedida": "¡Gracias por comunicarte con Servicios Escolares!",

    "recuperacion_documentos": "Aquí tienes la información para recuperar tus documentos de terminación electrónicos:",

    "historial_academico": "Aquí tienes la información para solicitar tu historial académico:",

    "transcript": "Aquí tienes la información para solicitar tu transcript:",

    "constancia_autenticidad": "Aquí tienes la información de la constancia de autenticidad:",

    "apostilla": "Aquí tienes la información del trámite de apostilla:",

    "transferencia": "Aquí tienes la información del trámite de transferencia:",

    "cambio_programa": "Aquí tienes la información para solicitar un cambio de programa:",

    "baja_definitiva": "Aquí tienes la información para solicitar una baja definitiva:",

    "reposicion_credencial": "Aquí tienes la información para reponer tu credencial:",

    "reposicion_marbete": "Aquí tienes la información para reponer tu marbete:"
}


# Opciones del menu contextual
OPCIONES_CERTIFICADO = {
    "1": "certificado_parcial",
    "2": "duplicado_certificado",
    "3": "certificado_terminacion"
}


# Respuesta para consultas desconocidas
RESPUESTA_DESCONOCIDA = (
    "No comprendí tu consulta. Puedes preguntar "
    "sobre constancias, certificados o titulación."
)


# Recuperar respuesta
def obtener_respuesta(intencion):

    return respuestas.get(
        intencion,
        RESPUESTA_DESCONOCIDA
    )


# Pruebas independientes
if __name__ == "__main__":

    print("Base de conocimiento cargada correctamente")
    print("Respuestas disponibles:", len(respuestas))

    print("\nPRUEBA DE RESPUESTA")
    print(obtener_respuesta("constancia"))

    print("\nPRUEBA DE MENU")
    print(obtener_respuesta("certificado"))

    print("\nPRUEBA DE CONSULTA DESCONOCIDA")
    print(obtener_respuesta("desconocida"))
