
from pathlib import Path

# Ruta de la carpeta de infografías
RUTA_BASE = Path(__file__).resolve().parent
RUTA_INFOGRAFIAS = RUTA_BASE / "infografias"

# Diccionario de imágenes
imagenes_tramites = {
    "constancia": "Diapositiva1.png",
    "certificado_parcial": "Diapositiva2.png",
    "duplicado_certificado": "Diapositiva3.png",
    "recuperacion_documentos": "Diapositiva4.png",
    "historial_academico": "Diapositiva5.png",
    "transcript": "Diapositiva6.png",
    "constancia_autenticidad": "Diapositiva7.png",
    "apostilla": "Diapositiva8.png",
    "transferencia": "Diapositiva9.png",
    "cambio_programa": "Diapositiva10.png",
    "baja_definitiva": "Diapositiva11.png",
    "reposicion_credencial": "Diapositiva12.png",
    "reposicion_marbete": "Diapositiva13.png"
}


# Obtener la infografía correspondiente
def obtener_infografia(intencion):

    nombre_imagen = imagenes_tramites.get(intencion)

    if nombre_imagen is None:
        return None

    ruta_imagen = RUTA_INFOGRAFIAS / nombre_imagen

    if ruta_imagen.is_file():
        return ruta_imagen

    return None


# Pruebas del módulo
if __name__ == "__main__":

    for intencion in imagenes_tramites:

        ruta = obtener_infografia(intencion)

        if ruta is not None:
            print(f"OK | {intencion}: {ruta.name}")
        else:
            print(f"ERROR | {intencion}: Imagen no encontrada")
