
import unicodedata
import joblib

from pathlib import Path
from nltk.tokenize import wordpunct_tokenize
from nltk.stem import SnowballStemmer

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent
RUTA_MODELOS = RUTA_BASE / "modelo"

# Cargar recursos entrenados
modelo_svm = joblib.load(
    RUTA_MODELOS / "modelo_svm.joblib"
)

vectorizador = joblib.load(
    RUTA_MODELOS / "vectorizador_tfidf.joblib"
)

palabras_vacias = joblib.load(
    RUTA_MODELOS / "stopwords_es.joblib"
)

stemmer = SnowballStemmer("spanish")


# Normalizacion de texto
def normalizar_texto(texto):

    texto = texto.lower().strip()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    return texto


# Preprocesamiento de tokens
def preprocesar_tokens(tokens):

    tokens_limpios = [
        palabra for palabra in tokens
        if palabra.isalpha()
        and palabra not in palabras_vacias
    ]

    return [
        stemmer.stem(palabra)
        for palabra in tokens_limpios
    ]


# Preprocesamiento completo
def preprocesar_texto(texto):

    texto_normalizado = normalizar_texto(texto)

    tokens = wordpunct_tokenize(texto_normalizado)

    tokens_procesados = preprocesar_tokens(tokens)

    return " ".join(tokens_procesados)


# Deteccion de intenciones mediante SVM
def detectar_intenciones_svm(mensaje):

    texto_procesado = preprocesar_texto(mensaje)

    vector = vectorizador.transform(
        [texto_procesado]
    )

    # Verificar si existen terminos conocidos
    if vector.nnz == 0:
        return []

    prediccion = modelo_svm.predict(vector)[0]

    return [str(prediccion)]


# Pruebas independientes del modulo
if __name__ == "__main__":

    print("Modelo NLP cargado correctamente")
    print("Intenciones disponibles:",
          len(modelo_svm.classes_))

    consultas = [
        "Hola, buenos dias",
        "Necesito una constancia de estudios",
        "Quiero solicitar mi certificado parcial",
        "Como puedo tramitar mi titulo",
        "Necesito mi historial academico",
        "Quiero cambiar de carrera",
        "Como solicito mi baja definitiva",
        "Quiero apostillar mi certificado",
        "Muchas gracias, hasta luego",
        "xyzabc"
    ]

    for consulta in consultas:

        resultado = detectar_intenciones_svm(
            consulta
        )

        print("-" * 50)
        print(f"Consulta: {consulta}")
        print(f"Intencion: {resultado}")
