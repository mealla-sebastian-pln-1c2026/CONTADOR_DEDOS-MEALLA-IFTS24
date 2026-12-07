# ✋ Contador de dedos con MediaPipe

Aplicación que mira la mano por la webcam y **cuenta cuántos dedos están levantados, en tiempo real**.

Usa un modelo de inteligencia artificial ya entrenado (**MediaPipe Hand Landmarker**, de Google) que detecta 21 puntos de la mano. Sobre esos puntos escribí una **regla propia** para decidir qué dedos están levantados.

> Laboratorio práctico – IFTS N° 24
> Consigna: investigar una tecnología de IA y desarrollar una primera aplicación que responda a imágenes, sonidos, gestos o movimientos.

<!-- Cuando tengas una captura o un GIF de la app funcionando, guardalo en docs/ y descomentá la línea de abajo:
![Demo](docs/demo.gif)
-->

---

## 🚀 Cómo usarlo

### Requisitos
- Windows, Linux o macOS con **webcam**
- [`uv`](https://docs.astral.sh/uv/) (gestor de entornos de Python)
- No necesita GPU: corre en CPU

### Instalación
```bash
git clone https://github.com/mealla-sebastian-pln-1c2026/CONTADOR_DEDOS-MEALLA-IFTS24.git
cd CONTADOR_DEDOS-MEALLA-IFTS24
uv sync
```
`uv sync` crea el entorno virtual e instala las versiones exactas de `uv.lock` (Python 3.12, `mediapipe`, `opencv-python`).
El modelo (`models/hand_landmarker.task`) ya viene incluido en el repositorio.

### Ejecución
```bash
uv run main.py
```
- Mostrá la mano **con la palma hacia la cámara**.
- Arriba a la izquierda aparece cuántos dedos detecta y qué mano es (`Right` / `Left`).
- Para salir, hacé clic en la ventana y apretá **`q`**.

---

## 🧠 Cómo funciona

```
webcam ──▶ cuadro (BGR) ──▶ espejo + conversión a RGB ──▶ MediaPipe Hand Landmarker
                                                                │
                                                                ▼
                                            21 puntos (x, y, z) + mano derecha/izquierda
                                                                │
                                                                ▼
                                          mi regla: ¿qué dedos están levantados?
                                                                │
                                                                ▼
                                                     "Dedos: N" en pantalla
```

### 1. Lo que hace el modelo
No clasifica la imagen entera: hace **detección de puntos clave (landmarks)**, una tarea de **regresión**. Por cada mano devuelve:
- **21 puntos** con coordenadas `x`, `y` (de 0 a 1, proporción de la imagen) y `z` (profundidad relativa).
- Una **clasificación** de si es mano derecha o izquierda (*handedness*).

```
        8   12  16  20      ← puntas
        7   11  15  19
        6   10  14  18      ← articulación del medio
   4    5    9  13  17      ← nudillos
   3
   2
   1
            0               ← muñeca
 pulgar índice medio anular meñique
```

### 2. Lo que decido yo: la regla de los dedos
MediaPipe **no sabe contar dedos**. Solo dice dónde está cada punto. El conteo es lógica propia:

**Índice, medio, anular y meñique:** un dedo está levantado si la `y` de la **punta** es **menor** que la `y` de su **articulación del medio**.
En las imágenes la `y` crece hacia abajo (arriba es `y = 0`), así que "más arriba" significa "`y` más chica".

| Dedo | Punta | Articulación | Levantado si |
|---|---|---|---|
| Índice | 8 | 6 | `y[8] < y[6]` |
| Medio | 12 | 10 | `y[12] < y[10]` |
| Anular | 16 | 14 | `y[16] < y[14]` |
| Meñique | 20 | 18 | `y[20] < y[18]` |

**Pulgar:** no se dobla hacia abajo sino **hacia el costado**, así que se compara la `x` de la punta (4) con la de su articulación (3). La dirección depende de la mano:
- Mano derecha: `x[4] < x[3]`
- Mano izquierda: `x[4] > x[3]`

---

## 🛠️ Por qué estas tecnologías

| Elegí | En lugar de | Por qué |
|---|---|---|
| **MediaPipe** | Entrenar una CNN propia | Ya viene entrenado y corre en tiempo real en CPU (mi PC no tiene GPU NVIDIA). |
| **MediaPipe** | Teachable Machine / YOLO | Necesito la posición de **cada dedo**, no solo "hay una mano" o una caja alrededor. |
| **Python + OpenCV** | Gradio | Gradio manda la webcam cuadro por cuadro al servidor y se ve a tirones. |
| **Python + OpenCV** | JavaScript | Es el lenguaje que conozco; JavaScript queda como idea para una versión futura. |
| **`uv`** | `pip` + `venv` | Entorno reproducible con versiones fijadas en `uv.lock`. |

> **Nota técnica:** desde las versiones nuevas de MediaPipe (acá se usa la 1.3.0) ya no existe la API vieja `mp.solutions.hands` que aparece en la mayoría de los tutoriales. Este proyecto usa la API **MediaPipe Tasks** (`HandLandmarker`) con el modelo descargado aparte.

---

## 🗺️ Versiones

| Versión | Qué hace | Estado |
|---|---|---|
| v1 | Cuenta 4 dedos (sin pulgar) | ✅ |
| v1.1 | Suma el pulgar usando `x` y la mano detectada | ✅ |
| v2 | Selector de modo según la cantidad de dedos | pendiente |
| v3 | Pizarra en el aire (dibujar con el índice) | pendiente |
| v4 | Control de volumen (distancia pulgar–índice) | pendiente |
| v5 | Pasar diapositivas con un gesto de la mano | pendiente |

---

## ⚠️ Límites conocidos
- La regla supone la mano **vertical y con la palma hacia la cámara**. Con la mano acostada, apuntando hacia abajo o de dorso, el conteo falla.
- Detecta **una sola mano** (`num_hands=1`).
- El resultado depende de la luz y de la distancia a la cámara.

Las pruebas detalladas, los errores que cometí y los sesgos que observé están en la **[bitácora](BITACORA.md)**.

---

## 📁 Estructura

```
├── main.py                      # la aplicación
├── models/
│   └── hand_landmarker.task     # modelo preentrenado de MediaPipe
├── BITACORA.md                  # proceso, decisiones, pruebas y sesgos
├── pyproject.toml / uv.lock     # dependencias (uv)
└── README.md
```

---

## 🤖 Uso de agentes de IA
Planifiqué el proyecto con un agente de IA (Claude) que actuó como mentor: me hizo preguntas de a una para definir qué construir y con qué tecnología, antes de escribir código. El código lo fui construyendo por pasos con su guía, y lo ejecuté y probé yo. El borrador de este README y de la bitácora los redactó el agente a mi pedido.

## 📚 Referencias
- [MediaPipe Hand Landmarker – documentación oficial](https://ai.google.dev/edge/mediapipe/solutions/vision/hand_landmarker)
- [OpenCV – documentación](https://docs.opencv.org/)
- [uv – documentación](https://docs.astral.sh/uv/)

## 👤 Autor
**Diego Mealla** – IFTS N° 24
