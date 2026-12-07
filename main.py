import time                                          
import cv2
import mediapipe as mp                               
from mediapipe.tasks.python import vision, BaseOptions 

# Cargar el modelo (una sola vez, antes del bucle)
RUTA_MODELO = "models/hand_landmarker.task"
opciones = vision.HandLandmarkerOptions(
    base_options=BaseOptions(model_asset_path=RUTA_MODELO),
    running_mode=vision.RunningMode.VIDEO,   # vamos a pasarle cuadros de un video
    num_hands=1,                             # por ahora, una sola mano
)
detector = vision.HandLandmarker.create_from_options(opciones)
inicio = time.time()

camara = cv2.VideoCapture(0)

while True:
    ok, cuadro = camara.read()
    if not ok:
        print("No pude leer la cámara")
        break

    cuadro = cv2.flip(cuadro, 1)

    # Pasarle el cuadro al modelo
    rgb = cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB)                 # OpenCV usa BGR, MediaPipe RGB
    imagen_mp = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    milisegundos = int((time.time() - inicio) * 1000)
    resultado = detector.detect_for_video(imagen_mp, milisegundos)

    # Dibujar cada punto con su número
    alto, ancho, _ = cuadro.shape
    for mano in resultado.hand_landmarks:          # por cada mano detectada
        for numero, punto in enumerate(mano):      # sus 21 puntos (0 a 20)
            x = int(punto.x * ancho)               # de proporción (0-1) a píxeles
            y = int(punto.y * alto)
            cv2.circle(cuadro, (x, y), 5, (0, 255, 0), -1)
            cv2.putText(cuadro, str(numero), (x + 6, y - 6),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        # Contar dedos levantados (sin pulgar por ahora)
        dedos = 0
        for punta in [8, 12, 16, 20]:
            articulacion = punta - 2
            if mano[punta].y < mano[articulacion].y:   # mi regla: punta más arriba = y menor
                dedos = dedos + 1

        # Mostrar el número grande en pantalla
        cv2.putText(cuadro, f"Dedos: {dedos}", (20, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)

    cv2.imshow("Contador de dedos", cuadro)

    cv2.imshow("Contador de dedos", cuadro)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camara.release()
cv2.destroyAllWindows()
detector.close()                                   #liberar el modelo