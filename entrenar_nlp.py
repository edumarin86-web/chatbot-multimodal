
import unicodedata
import pandas as pd
import nltk
import joblib

from pathlib import Path
from nltk.tokenize import wordpunct_tokenize
from nltk.corpus import stopwords
from nltk.stem import SnowballStemmer
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.svm import LinearSVC
from sklearn.metrics import accuracy_score, classification_report

# Rutas del proyecto
RUTA_BASE = Path(__file__).resolve().parent
RUTA_DATASETS = RUTA_BASE / "datasets"
RUTA_MODELOS = RUTA_BASE / "modelo"

RUTA_MODELOS.mkdir(exist_ok=True)

# Cargar los tres bloques del dataset
df_bloque1 = pd.read_csv(
    RUTA_DATASETS / "dataset_intenciones_bloque1.csv"
)

df_bloque2 = pd.read_csv(
    RUTA_DATASETS / "dataset_intenciones_bloque2.csv"
)

df_bloque3 = pd.read_csv(
    RUTA_DATASETS / "dataset_intenciones_bloque3.csv"
)

df_entrenamiento = pd.concat(
    [df_bloque1, df_bloque2, df_bloque3],
    ignore_index=True
)

print("Total de consultas:", len(df_entrenamiento))
print("Total de intenciones:",
      df_entrenamiento["intencion"].nunique())

# Validar datos
assert not df_entrenamiento["texto"].isna().any()
assert not df_entrenamiento["intencion"].isna().any()

# Normalizacion de texto
def normalizar_texto(texto):

    texto = texto.lower().strip()

    texto = unicodedata.normalize("NFD", texto)

    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )

    return texto


# Configuracion de NLTK
nltk.download("stopwords", quiet=True)

palabras_vacias = set(stopwords.words("spanish"))
stemmer = SnowballStemmer("spanish")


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


df_entrenamiento["texto_procesado"] = (
    df_entrenamiento["texto"].apply(preprocesar_texto)
)

# Variables de entrada y etiquetas
X = df_entrenamiento["texto_procesado"]
y = df_entrenamiento["intencion"]

# Division estratificada 80/20
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# Vectorizacion TF-IDF
vectorizador = TfidfVectorizer()

X_train_tfidf = vectorizador.fit_transform(X_train)
X_test_tfidf = vectorizador.transform(X_test)

# Entrenamiento SVM
modelo_svm = LinearSVC(random_state=42)

modelo_svm.fit(X_train_tfidf, y_train)

# Evaluacion
predicciones = modelo_svm.predict(X_test_tfidf)

exactitud = accuracy_score(y_test, predicciones)

print("\nRESULTADOS DEL ENTRENAMIENTO")
print("-" * 50)
print("Consultas de entrenamiento:", len(X_train))
print("Consultas de prueba:", len(X_test))
print("Terminos identificados:",
      len(vectorizador.get_feature_names_out()))
print(f"Accuracy: {exactitud:.2%}")

reporte = classification_report(
    y_test,
    predicciones,
    digits=4,
    zero_division=0
)

print("\nREPORTE DE CLASIFICACION")
print(reporte)

# Exportar modelo y vectorizador
joblib.dump(
    modelo_svm,
    RUTA_MODELOS / "modelo_svm.joblib"
)

joblib.dump(
    vectorizador,
    RUTA_MODELOS / "vectorizador_tfidf.joblib"
)

# Guardar palabras vacias utilizadas
joblib.dump(
    palabras_vacias,
    RUTA_MODELOS / "stopwords_es.joblib"
)

# Guardar evidencia
RUTA_EVIDENCIAS = RUTA_BASE / "evidencias"
RUTA_EVIDENCIAS.mkdir(exist_ok=True)

with open(
    RUTA_EVIDENCIAS / "reporte_clasificacion_nlp.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(f"Accuracy: {exactitud:.2%}\n\n")
    archivo.write(reporte)

print("\nModelo SVM exportado correctamente")
print("Vectorizador TF-IDF exportado correctamente")
print("Stopwords exportadas correctamente")
