from flask import Flask, request, jsonify
import os
from PIL import Image
import cv2  # para manejar videos
import torch
from ultralytics import YOLO
import google.generativeai as genai
from flask_cors import CORS


# CONFIGURACIÓN GENERAL

app = Flask(__name__)
CORS(app)
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Configura tu clave API de Gemini
genai.configure(api_key="AIzaSyCU2SPPzzTj2nQmrHqg5nFV4ur0QZIMtvk")

# Cargar modelo YOLO
yolo_model = YOLO("best.pt")  # modelo rápido y liviano

 
# RUTAS FLASK

@app.route('/')
def home():
    return "Servidor Flask de análisis de voleibol activo 🏐"


@app.route('/predict', methods=['POST'])
def predict():
    try:
        if 'file' not in request.files:
            return jsonify({"error": "No se subió ningún archivo"}), 400

        file = request.files['file']
        filename = file.filename
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        
        # MODO 1: Procesar imagen
        
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            results = yolo_model(filepath)
            detections = len(results[0].boxes)

            # Prompt específico para imagen
            prompt = (
    "Eres un analista táctico profesional especializado en voleibol competitivo. "
    "Analiza brevemente una imagen o secuencia que representa una jugada de voleibol. "
    "Tu objetivo es ofrecer una interpretación táctica precisa, breve (máximo 5 líneas) y enfocada en el rendimiento colectivo. "
    "Redacta en español técnico y con tono profesional, como un comentarista deportivo. "
    "Estructura la respuesta en tres partes: "
    "Situación: describe brevemente la acción observada. "
    "Evaluación: analiza la formación, coordinación y posibles errores o aciertos tácticos. "
    "Recomendación: sugiere un ajuste o mejora estratégica concreta. "
    "No repitas información ni menciones conteos de jugadores o frames detectados. "
    "No uses formato Markdown, listas ni saltos de línea. "
    "Responde todo en un solo párrafo, siguiendo el formato: "
    "‘Situación: … Evaluación: … Recomendación: …’"
)


            model = genai.GenerativeModel("models/gemini-2.5-flash")
            with open(filepath, "rb") as f:
                image_data = f.read()

            response = model.generate_content([
                prompt,
                {"mime_type": "image/png", "data": image_data}
            ])

            return jsonify({
                "analisis_ia": response.text,
                "detecciones": detections,
                "output_file": filepath
            })

        
        # MODO 2: Procesar video
        
        elif filename.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
            cap = cv2.VideoCapture(filepath)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_interval = int(fps * 0.5)  # analizar cada 0.5 segundos (~2 fps)
            frame_count = 0
            summary = []

            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                if frame_count % frame_interval == 0:
                    temp_frame_path = os.path.join(UPLOAD_FOLDER, f"frame_{frame_count}.jpg")
                    cv2.imwrite(temp_frame_path, frame)
                    results = yolo_model(temp_frame_path)
                    detections = len(results[0].boxes)
                    summary.append(f"Frame {frame_count}: {detections} elementos detectados.")
                frame_count += 1

            cap.release()

            # Prompt basado en resumen del video
            prompt = (
    "Eres un analista táctico profesional especializado en voleibol competitivo. "
    "A continuación tienes un resumen frame a frame de una secuencia de jugada. "
    "Tu tarea es ofrecer un análisis técnico conciso (máximo 6 líneas) enfocado en la dinámica colectiva del punto. "
    "Redacta en español técnico con tono profesional, como un comentarista deportivo experto. "
    "Estructura la respuesta en tres partes: "
    "Situación: resume la acción principal del rally. "
    "Evaluación: analiza la organización defensiva, ofensiva y la toma de decisiones. "
    "Recomendación: sugiere una mejora táctica o estratégica específica. "
    "No incluyas listas, saltos de línea ni menciones a conteos o frames. "
    "Responde en un solo párrafo con el formato: "
    "‘Situación: … Evaluación: … Recomendación: …’\n\n"
    + "\n".join(summary)
)

            model = genai.GenerativeModel("models/gemini-2.5-flash")
            response = model.generate_content(prompt)

            return jsonify({
                "analisis_ia": response.text,
                "resumen_detecciones": summary,
                "output_file": filepath
            })

       
        # Archivos no soportados
        
        else:
            return jsonify({"error": "Formato de archivo no compatible. Usa imagen o video corto."}), 400

    except Exception as e:
        return jsonify({"error": str(e)}), 500



# EJECUCIÓN LOCAL

if __name__ == "__main__":
    print("Servidor Flask ejecutándose en http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
