#!/usr/bin/env python3
"""Prisma — datos de fondo para entrenar con openWakeWord (en el cuaderno de entrenamiento).

    python3 datos_fondo.py --rir rir --fondo fondo [--muestras muestras_prisma.zip]

- Respuestas de sala (reverberación): las del MIT si se pueden descargar; si no, sintéticas.
- Ruido de fondo: el ambiente grabado en casa (del zip de graba_muestras.py) + ruido de colores sintético.
  openWakeWord ya aporta miles de horas de habla negativa con sus características precalculadas.
"""
import argparse, sys, zipfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import guarda_wav, lee_wav, remuestrea, SR   # noqa: E402


def rir_mit(carpeta, maximo=300):
    try:
        import datasets
        ds = datasets.load_dataset("davidscripka/MIT_environmental_impulse_responses", split="train", streaming=True)
        n = 0
        for fila in ds:
            a = fila["audio"]
            x = np.asarray(a["array"], dtype=np.float32)
            x = remuestrea((x / (np.abs(x).max() + 1e-9) * 32000).astype(np.int16), a["sampling_rate"])
            guarda_wav(carpeta / f"mit_{n:03d}.wav", x)
            n += 1
            if n >= maximo:
                break
        return n
    except Exception as e:
        print("  No se han podido descargar las respuestas de sala del MIT:", e)
        return 0


def rir_sinteticas(carpeta, n=200, semilla=0):
    """Ruido con caída exponencial: salas de 0,2 a 0,9 s de reverberación (RT60)."""
    rnd = np.random.default_rng(semilla)
    for i in range(n):
        rt60 = rnd.uniform(0.2, 0.9)
        t = np.arange(int(SR * rt60)) / SR
        h = rnd.standard_normal(len(t)) * np.exp(-6.9 * t / rt60)
        h[: int(SR * rnd.uniform(0.002, 0.01))] = 0
        h[0] = 1.0                                           # sonido directo
        guarda_wav(carpeta / f"sint_{i:03d}.wav", (h / np.abs(h).max() * 32000).astype(np.int16))
    return n


def ruido_color(n, color, rnd):
    blanco = rnd.standard_normal(n)
    if color == "blanco":
        return blanco
    f = np.fft.rfftfreq(n)
    f[0] = f[1]
    exp = {"rosa": 0.5, "marrón": 1.0, "azul": -0.5}[color]
    return np.fft.irfft(np.fft.rfft(blanco) / f ** exp, n)


def fondo_sintetico(carpeta, n=200, semilla=1):
    rnd = np.random.default_rng(semilla)
    for i in range(n):
        x = ruido_color(SR * 10, rnd.choice(["blanco", "rosa", "marrón", "azul"]), rnd)
        guarda_wav(carpeta / f"ruido_{i:03d}.wav", (x / np.abs(x).max() * 32000 * rnd.uniform(0.05, 0.5)).astype(np.int16))
    return n


def fondo_de_casa(carpeta, zip_muestras):
    n = 0
    with zipfile.ZipFile(zip_muestras) as z:
        for nombre in z.namelist():
            if nombre.startswith("ambiente/") and nombre.endswith(".wav"):
                with z.open(nombre) as f:
                    tmp = carpeta / "_tmp.wav"
                    tmp.write_bytes(f.read())
                x, sr = lee_wav(tmp)
                tmp.unlink()
                x = remuestrea(x, sr) if sr != SR else x
                for k in range(0, len(x) - SR * 10 + 1, SR * 10):            # tramos de 10 s
                    guarda_wav(carpeta / f"casa_{n:04d}.wav", x[k:k + SR * 10])
                    n += 1
    return n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--rir", default="rir")
    ap.add_argument("--fondo", default="fondo")
    ap.add_argument("--muestras", help="muestras_prisma.zip (opcional)")
    ap.add_argument("--sin-descargas", action="store_true")
    a = ap.parse_args()
    rir, fondo = Path(a.rir), Path(a.fondo)
    rir.mkdir(parents=True, exist_ok=True)
    fondo.mkdir(parents=True, exist_ok=True)
    n = 0 if a.sin_descargas else rir_mit(rir)
    n += rir_sinteticas(rir)
    print(f"Respuestas de sala: {n}")
    m = fondo_sintetico(fondo)
    if a.muestras and Path(a.muestras).exists():
        m += fondo_de_casa(fondo, a.muestras)
    print(f"Ruidos de fondo: {m} tramos de 10 s")


if __name__ == "__main__":
    main()
