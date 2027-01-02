#!/usr/bin/env python3
"""Prisma — genera muestras sintéticas de «Ordenador» con las voces en español de Piper.

    pip install piper-tts scipy numpy requests
    python3 genera_sinteticas.py --salida modelo/ordenador --n 6000 --n-val 600

Crea, a 16 kHz mono (lo que espera openWakeWord):
    positive_train/  positive_test/   «ordenador» con varias voces, velocidades, entonaciones y tonos
    negative_train/  negative_test/   palabras parecidas y frases normales de casa

Hay pocas voces en español, así que cada muestra varía además la velocidad de habla, la entonación
(puntuación y ruido de Piper) y el tono (remuestreo ±10 %). Lo ideal es completarlo con grabaciones
reales de casa hechas con graba_muestras.py.
"""
import argparse, random, sys, io, wave, uuid
from pathlib import Path

import numpy as np
import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import remuestrea, recorta_silencio, normaliza, guarda_wav   # noqa: E402
import frases                                                          # noqa: E402

BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"
VOCES = [   # (idioma/región/nombre/calidad); las que no existan se saltan
    "es/es_ES/davefx/medium", "es/es_ES/sharvard/medium", "es/es_ES/carlfm/x_low",
    "es/es_ES/mls_10246/low", "es/es_ES/mls_9972/low", "es/es_MX/ald/medium",
    "es/es_MX/claude/high", "es/es_AR/daniela/high",
]


def descarga_voces(carpeta):
    carpeta.mkdir(parents=True, exist_ok=True)
    rutas = []
    for v in VOCES:
        lang, loc, nombre, cal = v.split("/")
        base = f"{loc}-{nombre}-{cal}"
        onnx, js = carpeta / f"{base}.onnx", carpeta / f"{base}.onnx.json"
        try:
            for f in (onnx, js):
                if not f.exists():
                    r = requests.get(f"{BASE}{v}/{f.name}", timeout=120)
                    r.raise_for_status()
                    f.write_bytes(r.content)
            rutas.append(onnx)
            print("  voz", base)
        except Exception as e:
            print("  voz", base, "no disponible:", e)
            for f in (onnx, js):
                f.unlink(missing_ok=True)
    if not rutas:
        sys.exit("No se ha podido descargar ninguna voz de Piper.")
    return rutas


class Voz:
    """Envoltorio para las dos APIs de piper-tts (1.2 y 1.3+)."""
    def __init__(self, ruta):
        from piper import PiperVoice
        self.v = PiperVoice.load(str(ruta))
        self.hablantes = max(1, int(getattr(self.v.config, "num_speakers", 1) or 1))
        self.sr = self.v.config.sample_rate
        self.nombre = Path(ruta).stem
        try:
            from piper import SynthesisConfig
            self.cfg = SynthesisConfig
        except ImportError:
            self.cfg = None

    def di(self, texto, hablante, velocidad, ruido, ruido_w):
        buf = io.BytesIO()
        with wave.open(buf, "wb") as w:
            if self.cfg:
                c = self.cfg(speaker_id=hablante if self.hablantes > 1 else None, length_scale=velocidad,
                             noise_scale=ruido, noise_w_scale=ruido_w)
                self.v.synthesize_wav(texto, w, syn_config=c)
            else:
                self.v.synthesize(texto, w, speaker_id=hablante if self.hablantes > 1 else None,
                                  length_scale=velocidad, noise_scale=ruido, noise_w=ruido_w)
        buf.seek(0)
        with wave.open(buf, "rb") as w:
            return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16), w.getframerate()


def genera(voces, textos, n, carpeta, semilla, recorta=True):
    carpeta.mkdir(parents=True, exist_ok=True)
    ya = len(list(carpeta.glob("*.wav")))
    rnd = random.Random(semilla)
    hechos = 0
    while ya + hechos < n:
        v = rnd.choice(voces)
        x, sr = v.di(rnd.choice(textos), rnd.randrange(v.hablantes), rnd.uniform(0.75, 1.35),
                     rnd.uniform(0.4, 0.9), rnd.uniform(0.5, 1.1))
        x = remuestrea(x, sr, velocidad=rnd.uniform(0.9, 1.1))       # tono y timbre algo distintos
        if recorta:
            x = recorta_silencio(x)
        if len(x) < 1600:
            continue
        guarda_wav(carpeta / f"{v.nombre}_{uuid.uuid4().hex[:10]}.wav", normaliza(x, rnd.uniform(-9, -1)))
        hechos += 1
        if hechos % 500 == 0:
            print(f"    {carpeta.name}: {ya + hechos}/{n}")
    print(f"  {carpeta.name}: {ya + hechos} muestras")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--salida", default="modelo/ordenador")
    ap.add_argument("--voces", default="voces_piper")
    ap.add_argument("--n", type=int, default=6000, help="positivas de entrenamiento (y otras tantas negativas)")
    ap.add_argument("--n-val", type=int, default=600)
    a = ap.parse_args()
    sal = Path(a.salida)
    print("Descargando voces…")
    voces = [Voz(r) for r in descarga_voces(Path(a.voces))]
    print(f"{len(voces)} voces, {sum(v.hablantes for v in voces)} hablantes")
    neg = frases.PARECIDAS * 3 + frases.NEGATIVAS      # sobre todo palabras parecidas
    genera(voces, frases.POSITIVAS, a.n, sal / "positive_train", 1)
    genera(voces, frases.POSITIVAS, a.n_val, sal / "positive_test", 2)
    genera(voces, neg, a.n, sal / "negative_train", 3)
    genera(voces, neg, a.n_val, sal / "negative_test", 4)


if __name__ == "__main__":
    main()
