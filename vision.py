
import json
import numpy as np
import tensorflow as tf
from pathlib import Path

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent

RUTA_MODELO = RUTA_BASE / "modelo" / "modelo_visual.keras"
RUTA_CONFIG = RUTA_BASE / "modelo" / "categorias_visual.json"

# Cargar configuracion
with open(RUTA_CONFIG, "r", encoding="utf-8") as archivo:
    configuracion = json.load(archivo)

CATEGORIAS = configuracion["categorias"]
TAMANO_IMAGEN = tuple(configuracion["tamano_imagen"])

# Cargar modelo entrenado
modelo_visual = tf.keras.models.load_model(
    RUTA_MODELO,
    compile=False
)

# Funcion de clasificacion
def clasificar_documento(ruta_imagen):

    archivo = tf.io.read_file(str(ruta_imagen))

    imagen = tf.io.decode_image(
        archivo,
        channels=configuracion["canales"],
        expand_animations=False
    )

    imagen = tf.image.resize(
        imagen,
        TAMANO_IMAGEN,
        method=configuracion["interpolacion"]
    )

    arreglo = tf.expand_dims(imagen, axis=0)

    probabilidades = modelo_visual.predict(
        arreglo,
        verbose=0
    )[0]

    indice = np.argmax(probabilidades)

    return {
        "categoria": CATEGORIAS[indice],
        "confianza": float(probabilidades[indice]),
        "probabilidades": {
            nombre: float(probabilidad)
            for nombre, probabilidad in zip(
                CATEGORIAS,
                probabilidades
            )
        }
    }


# Prueba independiente del modulo
if __name__ == "__main__":

    print("Modelo visual cargado correctamente")

    for categoria in CATEGORIAS:

        ruta = (
            RUTA_BASE
            / "documentos_demo"
            / f"demo_{categoria}.png"
        )

        resultado = clasificar_documento(ruta)

        print("-" * 50)
        print(f"Documento real: {categoria}")
        print(f"Prediccion: {resultado['categoria']}")
        print(f"Confianza: {resultado['confianza']:.2%}")

        correcto = categoria == resultado["categoria"]

        print(
            f"Resultado: "
            f"{'CORRECTO' if correcto else 'INCORRECTO'}"
        )
