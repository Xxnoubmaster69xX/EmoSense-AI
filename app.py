from flask import Flask, render_template, Response, jsonify, request, redirect
import cv2
from deepface import DeepFace
import os
from collections import deque, Counter

app = Flask(__name__)

# --- CONFIGURACIÓN MEJORADA ---
UPLOAD_FOLDER = 'static/uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

camera = None

# Buffer para suavizar las emociones (guarda las ultimas 5 predicciones)
emotion_buffer = deque(maxlen=5)

# Datos actuales para enviar al HTML
current_emotion_data = {
    "emotion": "ESPERANDO...", 
    "emoji": "⌛", 
    "color": "#cccccc"
}

# Mapeo de emociones
# TRUCO: Mapeamos 'disgust' (asco) al emoji de neutral para evitar falsos positivos por sombras.
EMOTION_MAP = {
    'angry': {'text': 'ENOJO', 'emoji': '😡', 'color': '#ef4444'},
    'disgust': {'text': 'SERIO / NEUTRAL', 'emoji': '😐', 'color': '#94a3b8'}, # <--- CAMBIO CLAVE
    'fear': {'text': 'MIEDO', 'emoji': '😱', 'color': '#a855f7'},
    'happy': {'text': 'FELICIDAD', 'emoji': '😄', 'color': '#eab308'},
    'sad': {'text': 'TRISTEZA', 'emoji': '😢', 'color': '#3b82f6'},
    'surprise': {'text': 'SORPRESA', 'emoji': '😲', 'color': '#ec4899'},
    'neutral': {'text': 'NEUTRAL', 'emoji': '😐', 'color': '#94a3b8'}
}

def get_camera():
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
    return camera

def stop_camera():
    global camera
    if camera is not None:
        camera.release()
        camera = None

def get_stable_emotion(new_emotion):
    """
    Esta función recibe la emoción nueva, la guarda en una lista
    y devuelve la emoción que más se repite en esa lista.
    Esto evita que el resultado 'parpadee'.
    """
    emotion_buffer.append(new_emotion)
    # Contar cuál es la más común en el buffer
    most_common = Counter(emotion_buffer).most_common(1)[0][0]
    return most_common

def generate_frames():
    global current_emotion_data
    cam = get_camera()
    frame_count = 0

    while True:
        success, frame = cam.read()
        if not success:
            break
        
        frame = cv2.flip(frame, 1)
        frame_count += 1

        # Analizar cada 4 cuadros (más rápido que antes)
        if frame_count % 4 == 0:
            try:
                # Usamos el backend 'opencv' que es ligero
                # enforce_detection=False evita errores si tapas la cámara
                objs = DeepFace.analyze(frame, 
                                      actions=['emotion'], 
                                      enforce_detection=False,
                                      silent=True,
                                      detector_backend='opencv')
                
                if objs:
                    raw_emotion = objs[0]['dominant_emotion']
                    
                    # ESTABILIZADOR: Usamos el promedio temporal
                    stable_emotion = get_stable_emotion(raw_emotion)
                    
                    # Actualizar datos globales
                    current_emotion_data = EMOTION_MAP.get(stable_emotion, EMOTION_MAP['neutral'])
            except:
                pass

        # Codificar imagen para web
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()

        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# --- RUTAS ---
@app.route('/')
def index():
    stop_camera()
    return render_template('index.html')

@app.route('/monitor')
def monitor():
    return render_template('monitor.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    stop_camera()
    data = None
    filename = None
    
    if request.method == 'POST':
        if 'file' not in request.files: return redirect(request.url)
        file = request.files['file']
        if file.filename == '': return redirect(request.url)
        
        if file:
            filename = file.filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            try:
                analysis = DeepFace.analyze(img_path=filepath, actions=['emotion'], enforce_detection=False)
                top = analysis[0]['dominant_emotion']
                data = EMOTION_MAP.get(top, EMOTION_MAP['neutral'])
            except:
                data = {'text': 'ERROR', 'emoji': '❌', 'color': 'red'}
                
    return render_template('upload.html', result=data, image=filename)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():
    return jsonify(current_emotion_data)

if __name__ == "__main__":
    app.run(debug=True, port=5000)