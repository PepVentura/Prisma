#!/usr/bin/env python3
"""Prisma — graba muestras reales para entrenar «Ordenador», con el micrófono de Prisma.

Lo mejor es grabar en la propia Pi con el ReSpeaker ya montado en la capucha: el modelo aprende
cómo suena ese micrófono en esa habitación (es lo que le falló a Atlas con el micrófono del aparato).

    python3 graba_muestras.py --persona josep                 # 40 «Ordenador» + 20 frases normales
    python3 graba_muestras.py --persona marimar --n 60
    python3 graba_muestras.py --ambiente 10                   # 10 minutos de ruido de casa (tele, cocina…)
    python3 graba_muestras.py --empaqueta                     # muestras_prisma.zip para el cuaderno

Guarda en ~/prisma_muestras/<persona>/{positivas,negativas}/ y ~/prisma_muestras/ambiente/.
Consejos: varía la distancia (al lado, a 2 m, desde la puerta), el tono (normal, bajo, con prisa)
y graba con ruido de fondo alguna vez. Di la palabra sola, como llamarías a Prisma.
"""
import argparse, random, subprocess, sys, tempfile, time, zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio import lee_wav, guarda_wav, recorta_silencio, SR   # noqa: E402
import frases                                                # noqa: E402

RAIZ = Path.home() / "prisma_muestras"
CONSEJOS = ["normal", "más bajo", "más alto", "con prisa", "despacio", "desde más lejos", "girado de espaldas",
            "como una pregunta", "cansado", "con la tele puesta"]


def graba(segundos, disp, canales):
    with tempfile.NamedTemporaryFile(suffix=".wav") as t:
        subprocess.run(["arecord", "-q", "-D", disp, "-f", "S16_LE", "-r", str(SR), "-c", str(canales),
                        "-d", str(segundos), t.name], check=True)
        x, _ = lee_wav(t.name)           # canal 0
    return x


def cuenta_atras():
    for i in (3, 2, 1):
        print(f"  {i}…", end="", flush=True)
        time.sleep(0.4)
    print("  ¡ya!", flush=True)


def sesion(persona, n, disp, canales):
    pos, neg = RAIZ / persona / "positivas", RAIZ / persona / "negativas"
    pos.mkdir(parents=True, exist_ok=True)
    neg.mkdir(parents=True, exist_ok=True)
    print(f"\n{persona}: {n} veces «Ordenador». Pulsa Intro y dilo tras la cuenta atrás (2 s). «r» repite, «q» sale.")
    i = len(list(pos.glob("*.wav")))
    objetivo = i + n
    while i < objetivo:
        r = input(f"\n[{i + 1}/{objetivo}] Dilo {random.choice(CONSEJOS)}. Intro… ").strip().lower()
        if r == "q":
            return
        cuenta_atras()
        x = recorta_silencio(graba(2, disp, canales))
        dur = len(x) / SR
        if dur < 0.3 or dur > 1.6:
            print(f"  No se ha oído bien ({dur:.1f} s). Repite.")
            continue
        guarda_wav(pos / f"{persona}_{i:03d}.wav", x)
        print(f"  Guardado ({dur:.2f} s).")
        i += 1
    muestras = random.sample(frases.NEGATIVAS + frases.PARECIDAS, 20)
    print(f"\nAhora 20 frases que NO deben despertarlo. Léelas con naturalidad (4 s cada una).")
    for k, f in enumerate(muestras):
        if input(f"\n[{k + 1}/20] «{f}»  Intro… ").strip().lower() == "q":
            return
        cuenta_atras()
        guarda_wav(neg / f"{persona}_{int(time.time())}_{k:02d}.wav", graba(4, disp, canales))
    print(f"\nListo: {persona} tiene {len(list(pos.glob('*.wav')))} positivas y {len(list(neg.glob('*.wav')))} negativas.")


def ambiente(minutos, disp, canales):
    d = RAIZ / "ambiente"
    d.mkdir(parents=True, exist_ok=True)
    print(f"Grabando {minutos} min de ruido de casa en tramos de 30 s. Haz vida normal, pero sin decir «Ordenador».")
    for k in range(int(minutos * 2)):
        guarda_wav(d / f"ambiente_{int(time.time())}.wav", graba(30, disp, canales))
        print(f"  {(k + 1) / 2:.1f} / {minutos} min")


def empaqueta():
    z = Path.home() / "muestras_prisma.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        for w in RAIZ.rglob("*.wav"):
            f.write(w, w.relative_to(RAIZ))
    print(f"Creado {z} ({z.stat().st_size / 1e6:.1f} MB). Súbelo al cuaderno de entrenamiento.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--persona")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--ambiente", type=float, metavar="MIN")
    ap.add_argument("--empaqueta", action="store_true")
    ap.add_argument("--dispositivo", default="plughw:CARD=Lite", help="ALSA (arecord -L); en un PC, «default»")
    ap.add_argument("--canales", type=int, default=2, help="2 en el ReSpeaker Lite (se usa el canal 0)")
    a = ap.parse_args()
    if a.persona:
        sesion(a.persona.lower(), a.n, a.dispositivo, a.canales)
    if a.ambiente:
        ambiente(a.ambiente, a.dispositivo, a.canales)
    if a.empaqueta:
        empaqueta()
    if not (a.persona or a.ambiente or a.empaqueta):
        ap.print_help()


if __name__ == "__main__":
    main()
