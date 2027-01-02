# 19 — Palabra de activación «Ordenador»
Prisma se despierta al oír **«Ordenador»** (D040). La detecta **openWakeWord** en la Pi, siempre escuchando y sin Internet. Como no existe un modelo ya hecho para esa palabra en español, se entrena uno propio, igual que hizo el autor de Atlas con la suya: miles de muestras sintéticas y unas cuantas reales.

Los programas están en `software/palabra_clave/`.

## Cómo se entrena
| Paso | Dónde | Programa | Tiempo |
|---|---|---|---|
| 1. Grabaciones reales de casa | Pi, con el ReSpeaker montado | `graba_muestras.py` | 10 min por persona + 10 min de ambiente |
| 2. Muestras sintéticas, datos de fondo y entrenamiento | Google Colab con GPU (gratis) | `entrena_ordenador.ipynb` | 1–2 h, casi todo desatendido |
| 3. Prueba y ajuste del umbral | Pi | `prueba_deteccion.py` | 10 min |

### 1. Grabar en casa (recomendable)
Con Prisma montado, para que el modelo aprenda **ese micrófono en esa habitación**. Fue lo que le falló a Atlas: el modelo entrenado sin el micrófono del aparato no funcionaba bien.
```bash
cd ~/prisma/software/palabra_clave
python3 graba_muestras.py --persona josep          # 40 «Ordenador» + 20 frases que no deben despertarlo
python3 graba_muestras.py --persona marimar
python3 graba_muestras.py --persona gemma
python3 graba_muestras.py --ambiente 10            # 10 min de ruido normal de casa: tele, cocina, conversación
python3 graba_muestras.py --empaqueta              # crea ~/muestras_prisma.zip
```
- Varía la distancia, el tono y el volumen; el programa te sugiere cómo decirlo en cada toma.
- Di la palabra sola, como la dirías para llamar a Prisma.
- Al grabar el ambiente, nadie debe decir «Ordenador».

### 2. Entrenar en Colab
1. Abre `software/palabra_clave/entrena_ordenador.ipynb` en [Google Colab](https://colab.research.google.com): *Archivo → Subir cuaderno*.
2. *Entorno de ejecución → Cambiar tipo de entorno → GPU (T4)*, y luego *Ejecutar todo*.
3. Cuando lo pida, sube `muestras_prisma.zip`. Si no hay grabaciones, cancela y entrenará solo con voces sintéticas.
4. Al final se descarga **`ordenador.onnx`**, de unos 200 kB.

Qué hace el cuaderno:
- **6000 «ordenador» sintéticos** con las voces en español de Piper (España, México y Argentina). Cada muestra varía la velocidad, la entonación y el tono, porque hay pocas voces.
- **6000 negativas**, sobre todo palabras que suenan parecido: *ordenar, ordenado, comedor, ventilador, hora de nadar…*, y también frases normales de casa (`frases.py`).
- Las grabaciones reales entran en el entrenamiento **multiplicadas ×5**, y un 10 % se reserva para comprobar el resultado.
- Reverberación (respuestas de sala del MIT, o sintéticas si no se pueden descargar) y ruido de fondo: el ambiente grabado en casa y ruido de colores.
- Las **2000 horas de habla negativa** que openWakeWord ya tiene precalculadas, unos 17 GB que se descargan en Colab, no en casa.

### 3. Probar en la Pi
```bash
pip install --no-deps openwakeword==0.6.0 && pip install onnxruntime scipy tqdm requests
cp ordenador.onnx ~/.config/prisma/
python3 prueba_deteccion.py ~/.config/prisma/ordenador.onnx                 # en vivo: barra con la puntuación
python3 prueba_deteccion.py ~/.config/prisma/ordenador.onnx --evalua        # con las grabaciones
```
`--evalua` da tres números: qué porcentaje de las positivas detecta, cuántas frases normales lo despiertan y cuántas falsas alarmas hay con el ruido de casa.

**Objetivo:** detectar más del 90 % de las positivas y tener menos de 1 falsa alarma por hora. Se ajusta con `--umbral`:
- Si no te oye, **baja** el umbral (0,4).
- Si se despierta solo, **súbelo** (0,6–0,7).

Si ni así va bien, graba más tomas de quien falle y vuelve a entrenar.

## Lo que queda comprobado y lo que no
- La cadena completa (generar → aumentar datos → entrenar → exportar `.onnx` → cargarlo y puntuar) se ha probado con datos de prueba en Python 3.12 y con las mismas versiones de librerías que instala el cuaderno.
- **No** se ha podido probar con las voces reales de Piper ni con los 17 GB de openWakeWord (desde el entorno de desarrollo no se llega a Hugging Face). La primera ejecución en Colab es la prueba real.
- Al terminar, openWakeWord intenta convertir el modelo también a TFLite y da un error que se puede ignorar: la Pi usa el `.onnx`.

## Satélites (más adelante)
Para un ESP32-S3 como el de Atlas, el equivalente es **microWakeWord**, que tiene su propio entrenamiento. Se pueden aprovechar las mismas muestras: las sintéticas y las grabaciones de `~/prisma_muestras`.
