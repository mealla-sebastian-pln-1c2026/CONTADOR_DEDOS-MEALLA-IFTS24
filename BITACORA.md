# Bitácora – Contador de dedos con MediaPipe

Registro del proceso: qué decidí, por qué, y qué fui aprendiendo en cada paso.

---

## 1. Qué quiero construir

**En una frase:** una aplicación que mira mi mano por la webcam y cuenta cuántos dedos tengo levantados, en tiempo real.

**Por qué gestos:** ya trabajé con clasificación de imágenes (hojas de tomate) y con detección de objetos (bovinos desde dron). Quería probar algo distinto: una app que **responde a mi cuerpo en vivo**, que se pueda demostrar en clase y que más adelante sirva para controlar cosas (dibujar, volumen, diapositivas).

Antes de elegir consideré otras ideas: un clasificador de hojas con Teachable Machine, un contador de objetos con YOLO, un detector de postura y un clasificador de sonidos del campo.

---

## 2. Tecnología elegida y por qué

### MediaPipe Hand Landmarker
| Opción | Por qué no / por qué sí |
|---|---|
| Entrenar mi propia CNN | Necesitaría miles de fotos de manos etiquetadas y una GPU que no tengo (mi placa es AMD RX 580, PyTorch corre en CPU). |
| Teachable Machine | Sirve para clasificar imágenes completas ("mano abierta" / "puño"), pero no me dice **dónde** está cada dedo. Además, si cambio el fondo o la luz habría que reentrenar. |
| YOLO | Detecta una caja alrededor de la mano, pero no los dedos por separado. |
| **MediaPipe** ✅ | Ya viene **entrenado por Google**, devuelve la posición de cada articulación y corre en tiempo real **en CPU**. No tengo que entrenar nada: solo uso el modelo (inferencia). |

### Python + ventana de OpenCV
| Opción | Decisión |
|---|---|
| **Python + OpenCV** ✅ | Es fluido en tiempo real, es el lenguaje que conozco y gestiono el entorno con `uv`, como en el TPI 2. |
| Python + Gradio | Ya lo usé, pero con webcam en vivo manda cuadro por cuadro al servidor y se ve a tirones. |
| JavaScript en el navegador | Muy fluido y publicable en GitHub Pages, pero es un lenguaje nuevo para mí. Queda como idea para más adelante. |

### Versiones instaladas
- Python 3.12 (con `uv`)
- `mediapipe` 1.3.0
- `opencv-python` 5.1.0

**Descubrimiento:** en esta versión de MediaPipe ya **no existe** la forma vieja `mp.solutions.hands` que aparece en la mayoría de los tutoriales. Hay que usar la API nueva, **MediaPipe Tasks** (`HandLandmarker`), y descargar el modelo aparte: `models/hand_landmarker.task` (unos 7,8 MB).

---

## 3. Cómo funciona

### Qué tarea hace el modelo
No clasifica ("esto es una mano") ni genera nada. Hace **detección de puntos clave (landmarks)**, que es una forma de **regresión**: para cada mano predice números, las coordenadas de 21 puntos.

- **Entra:** un cuadro de la webcam (una imagen RGB).
- **Sale:** por cada mano detectada, 21 puntos con coordenadas `(x, y, z)` y si es mano izquierda o derecha.
  - `x` e `y` van de 0 a 1 (proporción del ancho y alto de la imagen).
  - `z` es la profundidad relativa a la muñeca.

### Los 21 puntos
```
        8   12  16  20      ← puntas (TIP)
        7   11  15  19
        6   10  14  18      ← articulación del medio (PIP)
   4    5    9  13  17      ← nudillos (MCP)
   3
   2
   1
            0               ← muñeca
 pulgar índice medio anular meñique
```

### Qué decide el modelo y qué decido yo
- **El modelo** dice *dónde* está cada punto.
- **Yo** escribo la regla que decide si un dedo está levantado. MediaPipe no sabe contar dedos: eso lo agrego yo.

### Mi regla
> **Un dedo está levantado si la `y` de la punta es *menor* que la `y` de la articulación del medio.**

**¿Por qué menor?** En las imágenes la `y` crece hacia abajo: el borde de arriba es `y = 0` y el de abajo `y = 1`. Si el dedo está estirado hacia arriba, la punta queda más arriba, o sea con una `y` más chica.

Ejemplo: punta en `y = 0.3` y articulación en `y = 0.5`. Como 0.3 < 0.5, el dedo está levantado.

*Error que cometí al principio:* pensé que era "mayor", porque en matemática "más arriba" es un número más grande. En imágenes es al revés.

| Dedo | Punta | Articulación del medio | Levantado si... |
|---|---|---|---|
| Índice | 8 | 6 | `y[8] < y[6]` |
| Medio | 12 | 10 | `y[12] < y[10]` |
| Anular | 16 | 14 | `y[16] < y[14]` |
| Meñique | 20 | 18 | `y[20] < y[18]` |

**Patrón:** la punta es múltiplo de 4 (8, 12, 16, 20) y la articulación es la punta − 2. Así lo puedo programar con un bucle.

**¿Por qué la articulación del medio y no el nudillo?** El nudillo (5, 9, 13, 17) casi no se mueve al doblar el dedo. Con la articulación del medio la diferencia entre "estirado" y "doblado" se nota mucho más.

---

## 4. Decisiones de diseño

- **Empezar por el contador (v1):** es la base de todo lo demás. Me obliga a entender los 21 puntos y la regla de "dedo levantado". Prefiero una función que ande bien antes que cuatro a medias.
- **El pulgar queda para después:** el pulgar no se dobla hacia abajo como los otros dedos, se mueve **hacia el costado**. Por eso hay que comparar la `x` (punta 4 contra articulación 3) y no la `y`. El problema es que "hacia el costado" se invierte según sea mano derecha o izquierda (y la cámara además espeja la imagen). En la v1 cuento solo 4 dedos.
- **Un selector de modo para que las funciones no choquen:** si la misma mano dibuja y pasa diapositivas, la app no sabe qué quiero. El contador de dedos sirve para elegir el modo.

---

## 5. Plan de versiones

| Versión | Qué agrega | Estado |
|---|---|---|
| v1 | Contador de dedos (4 dedos, sin pulgar) | 🔨 en curso |
| v1.1 | Sumar el pulgar (regla con `x` según la mano) | pendiente |
| v2 | Selector de modo con el contador (1 = dibujar, 2 = volumen, 3 = diapositivas) | pendiente |
| v3 | Pizarra en el aire (punta del índice) | pendiente |
| v4 | Control de volumen (distancia pulgar–índice) | pendiente |
| v5 | Pasar diapositivas (detectar el movimiento a lo largo de varios cuadros) | pendiente |

---

## 6. Pruebas, límites y sesgos

### Método
Antes de cada prueba escribí qué **esperaba** que pasara según cómo funciona mi regla (hipótesis). Después lo probé con la app (`uv run main.py`) y anoté lo que **realmente** pasó. Cuando el resultado no coincide con la hipótesis, intento explicar por qué.

Hay dos fuentes de error posibles, y conviene distinguirlas:
- **Falla el modelo:** MediaPipe no encuentra la mano o pone los puntos en lugares equivocados (se ve en los puntos verdes dibujados).
- **Falla mi regla:** los puntos están bien ubicados, pero mi comparación de `x` / `y` no sirve para esa posición de la mano.

### A. Posición de la mano (pone a prueba **mi regla**)

| # | Prueba | Hipótesis (lo que espero) | Resultado observado | ¿Coincide? |
|---|---|---|---|---|
| A1 | Mano derecha, palma a la cámara, de 0 a 5 dedos | Cuenta bien: es la posición para la que diseñé la regla. | Contó bien de 0 a 5. | ✅ |
| A2 | Lo mismo con la mano izquierda | Cuenta bien, porque el pulgar usa la regla de la mano izquierda. | Contó bien de 0 a 5. | ✅ |
| A3 | Mano de **dorso** (uñas a la cámara), 5 dedos | Los 4 dedos bien, pero el **pulgar falla**: al girar la mano queda del otro lado y mi regla de la `x` se invierte. | Contó 4: no contó el pulgar. | ✅ |
| A4 | Mano **acostada** (dedos apuntando hacia un costado) | Falla: los dedos estirados ya no tienen la punta "más arriba", así que la regla de la `y` no sirve. | No sirve: no cuenta los dedos porque las puntas no quedan hacia arriba. | ✅ |
| A5 | Mano **apuntando hacia abajo** | Cuenta 0 o casi 0 con dedos estirados: la punta queda más abajo que la articulación. | Con los dedos estirados hacia abajo no los cuenta. | ✅ |
| A6 | **Puño hacia la cámara** (dedos hacia el lente) | Resultado errático: todos los puntos quedan casi a la misma altura y la diferencia de `y` es mínima. | Con el puño hacia la cámara no puede contar; solo cuenta cuando abro la mano. | Parcial: falla, pero no de forma errática |
| A7 | Mano **inclinada** unos 45° | Puede fallar en los dedos de los costados (índice o meñique) según para dónde incline. | Falla cuando la inclino hacia la izquierda. | ✅ |
| A8 | Dedo **a medio doblar** | Lo cuenta como levantado o no según pase la articulación: la regla es todo o nada. | A medio doblar no cuenta bien; solo lo cuenta cuando lo levanto del todo. | ✅ |

### B. Condiciones de la imagen (pone a prueba **el modelo**)

| # | Prueba | Hipótesis | Resultado observado | ¿Coincide? |
|---|---|---|---|---|
| B1 | Poca luz (luz apagada, solo la pantalla) | Los puntos tiemblan más o la mano se pierde por momentos. | Detecta la mano, pero le cuesta contar. | ✅ |
| B2 | **Contraluz** (ventana detrás) | La mano queda oscura y el modelo detecta peor. | La detección es muy baja. | ✅ |
| B3 | Mano **lejos** de la cámara (más de 2 m) | La mano ocupa pocos píxeles y deja de detectarla. | Sí la detecta, siempre que haya buena luz. | ❌ Anduvo mejor de lo esperado |
| B4 | Mano **muy cerca** (cortada por el borde) | Inventa la posición de los puntos que quedan fuera de la imagen. | Si la cámara no capta la mano entera, no la detecta. | ❌ No inventa puntos: directamente no la detecta |
| B5 | Fondo con muchas cosas, o una cara detrás | Puede confundirse un poco, pero en general la encuentra. | La encuentra. | ✅ |
| B6 | **Dos manos** a la vez | Solo detecta y cuenta una, porque puse `num_hands=1`. | Solo detecta una mano. | ✅ |
| B7 | Mover la mano **rápido** | El número parpadea o se pierde por un momento (imagen movida). | Sigue detectando la mano, pero el conteo se pierde. | ✅ |

### C. Diversidad y sesgos (pone a prueba **el modelo**)

| # | Prueba | Hipótesis | Resultado observado | ¿Coincide? |
|---|---|---|---|---|
| C1 | Otras personas: distintos tonos de piel | Debería andar parecido: Google dice que entrenó con manos diversas. Lo verifico con las personas que pueda. | Anda bien con otros tonos de piel. | ✅ |
| C2 | Manos de distinto tamaño (por ejemplo, un chico) | Debería funcionar, porque la regla compara puntos de la misma mano y no depende del tamaño. | Funciona con manos de distintos tamaños. | ✅ |
| C3 | Con **guantes** | Puede fallar, si el modelo vio pocas manos con guantes al entrenarse. | Falla con guantes. | ✅ |
| C4 | Sosteniendo un **objeto** (celular, lapicera) | Los dedos tapados se ubican mal y el conteo falla. | Con un objeto en la mano falla a veces. | ✅ |
| C5 | Mostrarle a la cámara una **foto o dibujo** de una mano | Probablemente la detecte: el modelo no distingue una mano real de una imagen de una mano. | No detecta la mano dibujada. | ❌ No la detecta: el dibujo no se parece lo suficiente a las manos con las que se entrenó |

### Conclusiones
*(Completar después de probar: ¿qué falló más, el modelo o mi regla? ¿Qué cambiarías primero?)*
- Falló mucho más mi regla que el modelo: MediaPipe encontró la mano casi siempre
  (con poca luz, lejos, con fondo cargado, con distintos tonos de piel y tamaños),
  pero mi conteo solo funciona con la mano vertical y de frente.
- El modelo falla cuando la mano está tapada (guantes, objetos) o no es una mano real (dibujo).
- Lo primero que cambiaría es la regla: en vez de comparar solo la `y`, compararía
  distancias a la muñeca (punto 0), que no dependen de cómo esté girada la mano.

**Sesgo de diseño:** mi regla supone que el usuario muestra la mano **vertical, con la palma hacia la cámara y de frente**. Es un supuesto mío, no del modelo. Una app real tendría que funcionar en cualquier orientación, por ejemplo comparando **distancias** a la muñeca en lugar de comparar solo la coordenada `y`.

---

## 7. Qué me gustaría explorar después
- Mejorar la regla con distancias para que funcione con la mano girada.
- v2: usar la cantidad de dedos para elegir un modo (dibujar, volumen, diapositivas).
- Detectar dos manos (num_hands=2) y contar hasta 10.
- Pasarlo a JavaScript para que corra en el navegador y se pueda probar desde un link.

---

## Cronología

| Fecha | Qué hice |
|---|---|
| 07/12/2026 | Planificación con el agente (sin código): elegí la idea, la tecnología y la interfaz, y deduje la regla de los dedos. |
| 07/12/2026 | Creé el proyecto con `uv` (Python 3.12), instalé `mediapipe` y `opencv-python`, y descargué el modelo `hand_landmarker.task`. |

---

## Uso de agentes de IA
Planifiqué el proyecto con un agente de IA (Claude) que actuó como **mentor de desarrollo de productos**: me hizo preguntas de a una para definir qué construir, qué tecnología usar y cómo armar la primera versión, sin escribir código al principio. La regla para detectar dedos levantados la razoné yo con sus pistas. El borrador de esta bitácora lo redactó el agente a mi pedido, a partir de las decisiones que tomé en esa charla.
