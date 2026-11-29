
import os
import shutil
import re
import unicodedata
import pytesseract

from pathlib import Path
from PIL import Image, ImageOps


# Localizar el motor Tesseract
pytesseract.pytesseract.tesseract_cmd = (
    os.getenv("TESSERACT_CMD")
    or shutil.which("tesseract")
    or "/opt/homebrew/bin/tesseract"
)


# Extraer texto de una imagen
def extraer_texto(ruta_imagen):

    with Image.open(ruta_imagen) as original:

        imagen = ImageOps.exif_transpose(original)
        imagen = ImageOps.grayscale(imagen)
        imagen = ImageOps.autocontrast(imagen)

        if imagen.width < 1600:

            factor = 1600 / imagen.width

            imagen = imagen.resize(
                (
                    int(imagen.width * factor),
                    int(imagen.height * factor)
                ),
                Image.Resampling.LANCZOS
            )

        texto = pytesseract.image_to_string(
            imagen,
            lang="spa",
            config="--psm 11",
            timeout=15
        )

    return texto


# Normalizar el texto reconocido
def normalizar_texto_ocr(texto):

    texto = texto.lower()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    texto = re.sub(r"[^a-z0-9\s]", " ", texto)

    return " ".join(texto.split())


# Identificar el documento mediante su texto
def identificar_documento_ocr(ruta_imagen):

    texto = extraer_texto(ruta_imagen)
    texto = normalizar_texto_ocr(texto)

    patrones = {
        "certificado_parcial": (
            "certificado parcial",
        ),
        "certificado_terminacion": (
            "certificado de terminacion",
            "certificado total de estudios",
            "certificado de estudios totales"
        ),
        "constancia_estudios": (
            "constancia de estudios",
        ),
        "historial_academico": (
            "historial academico",
            "kardex"
        )
    }

    coincidencias = []

    for categoria, frases in patrones.items():

        if any(frase in texto for frase in frases):
            coincidencias.append(categoria)

    if len(coincidencias) == 1:
        return coincidencias[0]

    return None


# Pruebas del módulo
if __name__ == "__main__":

    carpeta = Path(__file__).resolve().parent / "documentos_demo"

    for ruta in sorted(carpeta.glob("*.png")):

        categoria = identificar_documento_ocr(ruta)

        print("-" * 60)
        print(f"Archivo: {ruta.name}")
        print(f"Categoria OCR: {categoria}")
