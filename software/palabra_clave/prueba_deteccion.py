#!/usr/bin/env python3
"""Prisma — prueba el modelo «Ordenador» en la Pi.

    pip install --no-deps openwakeword==0.6.0 && pip install onnxruntime scipy tqdm requests
    python3 prueba_deteccion.py ordenador.onnx                   # en vivo con el ReSpeaker
    python3 prueba_deteccion.py ordenador.onnx --evalua          # con las grabaciones de ~/prisma_muestras

En vivo muestra la puntuación (0–1) en una barra y avisa al pasar del umbral.
--evalua cuenta: positivas detectadas, negativas que lo despiertan y falsas alarmas por hora de ambiente.
"""
import argparse, subprocess, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import lee_wav, remuestrea, SR   # noqa: E402

TRAMA = 1280                               # 80 ms: lo que procesa openWakeWord de cada vez
RAIZ = Path.home() / "prisma_muestras"


def carga(modelo):
    import openwakeword
    from openwakeword.model import Model
    openwakeword.utils.download_models(["embedding_model", "melspectrogram"])
    return Model(wakeword_models=[str(modelo)], inference_framework="onnx")


def puntua(m, x):
    """Puntuación máxima de un audio entero (con 1 s de silencio delante para llenar el búfer)."""
    m.reset()
    x = np.concatenate([np.zeros(SR, np.int16), x, np.zeros(SR // 2, np.int16)])
    mejor = 0.0
    for i in range(0, len(x) - TRAMA + 1, TRAMA):
        mejor = max(mejor, max(m.predict(x[i:i + TRAMA]).values()))
    return mejor


def disparos(m, x, umbral, pausa=1.5):
    """Veces que se activaría en un audio largo (con la pausa de después de cada activación)."""
    m.reset()
    n, bloqueo = 0, 0
    for i in range(0, len(x) - TRAMA + 1, TRAMA):
        s = max(m.predict(x[i:i + TRAMA]).values())
        if bloqueo > 0:
            bloqueo -= 1
        elif s >= umbral:
            n += 1
            bloqueo = int(pausa * SR / TRAMA)
    return n


def lee(ruta):
    x, sr = lee_wav(ruta)
    return remuestrea(x, sr) if sr != SR else x


def evalua(m, umbral):
    pos = sorted(RAIZ.glob("*/positivas/*.wav"))
    neg = sorted(RAIZ.glob("*/negativas/*.wav"))
    amb = sorted((RAIZ / "ambiente").glob("*.wav"))
    if pos:
        s = np.array([puntua(m, lee(f)) for f in pos])
        print(f"Positivas detectadas: {np.mean(s >= umbral):.0%} de {len(s)} (mediana {np.median(s):.2f})")
        for f, v in zip(pos, s):
            if v < umbral:
                print(f"   no detectada: {f.parent.parent.name}/{f.name} ({v:.2f})")
    if neg:
        s = np.array([puntua(m, lee(f)) for f in neg])
        print(f"Frases que lo despiertan: {int(np.sum(s >= umbral))} de {len(s)}")
    if amb:
        x = np.concatenate([lee(f) for f in amb])
        horas = len(x) / SR / 3600
        print(f"Falsas alarmas con ruido de casa: {disparos(m, x, umbral)} en {horas * 60:.0f} min")
    if not (pos or neg or amb):
        print(f"No hay grabaciones en {RAIZ}: usa graba_muestras.py.")


def en_vivo(m, umbral, disp, canales):
    print(f"Escuchando (umbral {umbral}). Di «Ordenador». Ctrl+C para salir.")
    p = subprocess.Popen(["arecord", "-q", "-D", disp, "-f", "S16_LE", "-r", str(SR), "-c", str(canales), "-t", "raw"],
                         stdout=subprocess.PIPE)
    ultimo = 0.0
    try:
        while True:
            crudo = p.stdout.read(TRAMA * 2 * canales)
            if len(crudo) < TRAMA * 2 * canales:
                break
            x = np.frombuffer(crudo, np.int16).reshape(-1, canales)[:, 0]
            s = max(m.predict(x).values())
            barra = "█" * int(s * 30)
            print(f"\r{s:4.2f} {barra:<30}", end="", flush=True)
            if s >= umbral and time.time() - ultimo > 1.5:
                ultimo = time.time()
                print(f"\r{s:4.2f} {barra:<30}  ← ¡ORDENADOR! ({time.strftime('%H:%M:%S')})")
    except KeyboardInterrupt:
        pass
    finally:
        p.terminate()
        print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modelo")
    ap.add_argument("--umbral", type=float, default=0.5)
    ap.add_argument("--evalua", action="store_true")
    ap.add_argument("--dispositivo", default="plughw:CARD=Lite")
    ap.add_argument("--canales", type=int, default=2)
    a = ap.parse_args()
    m = carga(a.modelo)
    if a.evalua:
        evalua(m, a.umbral)
    else:
        en_vivo(m, a.umbral, a.dispositivo, a.canales)


if __name__ == "__main__":
    main()
