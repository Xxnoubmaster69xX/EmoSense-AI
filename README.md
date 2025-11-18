# 🧠 EmoSense AI (Human Sense)

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Flask](https://img.shields.io/badge/Framework-Flask-green) ![OpenCV](https://img.shields.io/badge/Vision-OpenCV-red) ![DeepLearning](https://img.shields.io/badge/AI-DeepFace-orange)

> **Sistema de Computación Afectiva y Reconocimiento Facial en Tiempo Real.**

**EmoSense AI** es una aplicación web diseñada para cerrar la brecha emocional entre humanos y computadoras. Utilizando Redes Neuronales Convolucionales (CNN) y una arquitectura Cliente-Servidor optimizada, el sistema es capaz de detectar, clasificar y visualizar 7 emociones humanas fundamentales en tiempo real a través de una cámara web o mediante análisis estático de imágenes.

---

## ✨ Características Principales

* **🎥 Análisis en Tiempo Real:** Detección de emociones a través de la webcam con feedback instantáneo.
* **📂 Análisis Estático:** Módulo para subir y procesar fotografías individuales (`.jpg`, `.png`).
* **⚡ Rendimiento Optimizado:**
    * **Frame Skipping:** Analiza solo 1 de cada 4 cuadros para reducir el uso de CPU.
    * **Estabilización Temporal:** Algoritmo de *Buffer* (Cola FIFO) para evitar el "parpadeo" de emociones y ofrecer resultados consistentes.
* **🎨 UI Glassmorphism:** Interfaz moderna y responsiva con efectos de desenfoque y transparencias.
* **🎛️ Filtros Visuales:** Ajuste de brillo, contraste y saturación en tiempo real mediante aceleración por hardware (CSS Filters).
* **🔄 AJAX Polling:** Separación del flujo de video (MJPEG) y los datos (JSON) para una experiencia fluida.

---

## 🛠️ Arquitectura del Proyecto

El proyecto sigue el patrón **MVC (Modelo-Vista-Controlador)** adaptado a Flask:

```text
proyecto_ia_imagenes/
│
├── app.py              # EL CEREBRO (Backend): Lógica, Rutas, IA y Control de Cámara
├── .venv/              # Entorno Virtual (Librerías)
│
├── static/             # FRONTEND (Archivos Públicos)
│   ├── style.css       # Estilos Glassmorphism
│   └── uploads/        # Almacenamiento temporal de imágenes subidas
│
└── templates/          # VISTAS (HTML)
    ├── index.html      # Portada / Menú
    ├── monitor.html    # Interfaz de Cámara + Panel de Datos
    └── upload.html     # Formulario de subida de archivos
