import time
import cv2
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions

# Cargo el modelo una sola vez, antes del bucle
RUTA_MODELO = "models/hand_landmarker.task"
opciones = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=RUTA_MODELO),
    running_mode=vision.RunningMode.VIDEO,   # le paso cuadros seguidos de un video
    num_hands=1,                             # por ahora, una sola mano
)
detector = vision.HandLandmarker.create_from_options(opciones)
inicio = time.time()

# Abro la cámara (0 = la primera cámara de la PC)
camara = cv2.VideoCapture(0)

while True:
    ok, cuadro = camara.read()
    if not ok:
        print("No pude leer la cámara")
        break

    cuadro = cv2.flip(cuadro, 1)   # espejo, para que se vea natural

    # Le paso el cuadro al modelo (OpenCV usa BGR, MediaPipe espera RGB)
    rgb = cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB)
    imagen_mp = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    milisegundos = int((time.time() - inicio) * 1000)
    resultado = detector.detect_for_video(imagen_mp, milisegundos)

    alto, ancho, _ = cuadro.shape
    for mano, lado in zip(resultado.hand_landmarks, resultado.handedness):

        # Dibujo los 21 puntos con su número
        for numero, punto in enumerate(mano):
            x = int(punto.x * ancho)               # de proporción (0-1) a píxeles
            y = int(punto.y * alto)
            cv2.circle(cuadro, (x, y), 5, (0, 255, 0), -1)
            cv2.putText(cuadro, str(numero), (x + 6, y - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        # Cuento los 4 dedos: levantado si la punta está más arriba (y menor)
        dedos = 0
        for punta in [8, 12, 16, 20]:
            articulacion = punta - 2
            if mano[punta].y < mano[articulacion].y:
                dedos = dedos + 1

        # Pulgar: se mueve hacia el costado, así que comparo la x según la mano
        etiqueta = lado[0].category_name           # "Right" o "Left"
        if etiqueta == "Right":
            pulgar_arriba = mano[4].x < mano[3].x
        else:
            pulgar_arriba = mano[4].x > mano[3].x
        if pulgar_arriba:
            dedos = dedos + 1

        # Muestro el resultado en pantalla
        cv2.putText(cuadro, f"Dedos: {dedos}  ({etiqueta})", (20, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)

    cv2.imshow("Contador de dedos", cuadro)

    # Salgo con la tecla q
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Libero la cámara, la ventana y el modelo
camara.release()
cv2.destroyAllWindows()
detector.close()