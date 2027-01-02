"""Prisma — utilidades de audio para la palabra de activación (16 kHz, mono, int16)."""
import wave
from fractions import Fraction

import numpy as np
from scipy.signal import resample_poly

SR = 16000


def lee_wav(ruta):
    """Devuelve (muestras int16 mono, frecuencia)."""
    with wave.open(str(ruta), "rb") as w:
        n, canales, sr = w.getnframes(), w.getnchannels(), w.getframerate()
        datos = np.frombuffer(w.readframes(n), dtype=np.int16)
    if canales > 1:
        datos = datos.reshape(-1, canales)[:, 0]          # ReSpeaker: el canal 0 es el procesado
    return datos.copy(), sr


def guarda_wav(ruta, muestras, sr=SR):
    muestras = np.clip(np.asarray(muestras), -32768, 32767).astype(np.int16)
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(muestras.tobytes())


def remuestrea(muestras, sr_origen, sr_destino=SR, velocidad=1.0):
    """Cambia la frecuencia. Con velocidad ≠ 1 también cambia tono y duración (otra «voz»)."""
    f = Fraction(sr_destino / (sr_origen * velocidad)).limit_denominator(200)
    if f == 1:
        return muestras.astype(np.int16)
    y = resample_poly(muestras.astype(np.float32), f.numerator, f.denominator)
    return np.clip(y, -32768, 32767).astype(np.int16)


def recorta_silencio(muestras, sr=SR, umbral_db=-35, margen=0.12):
    """Quita el silencio de los extremos (energía por tramos de 20 ms respecto al máximo)."""
    x = muestras.astype(np.float32)
    tramo = int(0.02 * sr)
    n = len(x) // tramo
    if n < 3:
        return muestras
    energia = np.sqrt(np.mean(x[: n * tramo].reshape(n, tramo) ** 2, axis=1) + 1e-9)
    ref = energia.max()
    activos = np.where(20 * np.log10(energia / ref) > umbral_db)[0]
    if len(activos) == 0:
        return muestras
    m = int(margen * sr)
    ini = max(0, activos[0] * tramo - m)
    fin = min(len(x), (activos[-1] + 1) * tramo + m)
    return muestras[ini:fin]


def normaliza(muestras, pico_db=-3):
    x = muestras.astype(np.float32)
    p = np.abs(x).max()
    if p < 1:
        return muestras
    return np.clip(x * (32767 * 10 ** (pico_db / 20) / p), -32768, 32767).astype(np.int16)
