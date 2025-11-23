import requests
import time
import psutil
import os
import json


# CONFIGURACIÓN DE LA PRUEBA


# URL local del servidor Flask (asegúrate de tenerlo ejecutando con "python app.py")
API_URL = "http://127.0.0.1:5000/predict"

# Ruta de la imagen de prueba (debe existir en tu carpeta)
TEST_IMAGE_PATH = "static/uploads/captura.png"  # cambia el nombre si usas otro archivo



# EJECUCIÓN DE LA PRUEBA


def run_poc_test():
    # Medición inicial
    start_time = time.time()
    process = psutil.Process(os.getpid())

    print("📤 Subiendo imagen para análisis IA...")
    if not os.path.exists(TEST_IMAGE_PATH):
        print(f"❌ Error: No se encontró el archivo {TEST_IMAGE_PATH}")
        return

    # Enviar archivo al endpoint Flask
    with open(TEST_IMAGE_PATH, "rb") as f:
        files = {"file": f}
        response = requests.post(API_URL, files=files)

    # Medir tiempo total y uso de memoria
    elapsed_time = time.time() - start_time
    mem_usage_mb = process.memory_info().rss / (1024 ** 2)

    print("\n===============================")
    print("RESULTADOS DE LA PRUEBA PoC")
    print("===============================")
    print(f"⏱ Tiempo total de análisis: {elapsed_time:.2f} segundos")
    print(f"💾 Memoria utilizada: {mem_usage_mb:.2f} MB")

    try:
        data = response.json()
        print("\n📊 Resumen del análisis IA:")
        print(json.dumps(data, indent=4, ensure_ascii=False)[:800] + "...\n")

        if "analisis_ia" in data:
            print("🧠 Primeras líneas del análisis IA:\n")
            print(data["analisis_ia"][:500] + "...\n")

        print("===============================")
        print("🟢 Prueba PoC completada correctamente")
        print("===============================")

    except Exception as e:
        print("\n❌ Error procesando la respuesta:")
        print(e)
        print("Texto de respuesta cruda:")
        print(response.text)



# PUNTO DE ENTRADA

if __name__ == "__main__":
    print("🚀 Iniciando prueba técnica de la PoC (Flask + YOLO + Gemini)...\n")
    run_poc_test()
