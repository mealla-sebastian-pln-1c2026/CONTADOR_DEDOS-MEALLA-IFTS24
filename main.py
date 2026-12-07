def main():
    print("Hello from contador-dedos!")

import cv2

camara = cv2.VideoCapture(0)


while True:
    ok, cuadro = camara.read()       
    if not ok:
        print("No pude leer la cámara")
        break

    cuadro = cv2.flip(cuadro, 1)    

    cv2.imshow("Contador de dedos", cuadro)

    # 3. Salir con la tecla q
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break


camara.release()
cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
