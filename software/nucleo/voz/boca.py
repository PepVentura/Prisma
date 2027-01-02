"""Boca de Prisma: texto a voz con Piper, frase a frase, y el nivel de la voz para el retrato.

Se reproduce con aplay al ritmo real (como mucho 0,15 s por delante), así:
- se puede cortar al momento si alguien dice «Ordenador» mientras habla;
- el nivel que se manda a la pantalla va a la par que lo que suena.
"""
import os, subprocess, threading, time
import numpy as np

ADELANTO = 0.15           # s de audio que se deja ir por delante de lo que suena
BLOQUE = 0.05             # s por bloque: también el ritmo del nivel de la boca


class Boca:
    def __init__(self, cfg, al_nivel=None):
        self.cfg = cfg
        self.al_nivel = al_nivel or (lambda v: None)
        self.voz = None
        self.sr = 22050
        self._corta = threading.Event()
        self.hablando = False

    def carga(self):
        from piper import PiperVoice
        ruta = os.path.expanduser(self.cfg.get("voz", "~/.config/prisma/voces/es_ES-davefx-medium.onnx"))
        self.voz = PiperVoice.load(ruta)
        self.sr = self.voz.config.sample_rate
        try:
            from piper import SynthesisConfig
            self._cfg = SynthesisConfig(length_scale=float(self.cfg.get("velocidad", 1.0)))
        except ImportError:                       # piper-tts 1.2
            self._cfg = None

    def _sintetiza(self, texto):
        """Bytes int16 de la frase (piper-tts 1.3+ o 1.2)."""
        if self._cfg is not None:
            return b"".join(c.audio_int16_bytes for c in self.voz.synthesize(texto, syn_config=self._cfg))
        return b"".join(self.voz.synthesize_stream_raw(texto, length_scale=float(self.cfg.get("velocidad", 1.0))))

    def _reproductor(self, sr):
        orden = self.cfg.get("reproductor") or ["aplay", "-q", "-D", self.cfg.get("salida", "default"),
                                                "-t", "raw", "-f", "S16_LE", "-r", str(sr), "-c", "1",
                                                "-B", "100000"]      # búfer de 0,1 s: la boca va a la par
        return subprocess.Popen(orden, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def calla(self):
        self._corta.set()

    def habla(self, trozos):
        """Dice los trozos según llegan (un generador). Devuelve False si se ha cortado."""
        self._corta.clear()
        self.hablando = True
        p = self._reproductor(self.sr)
        t0, enviado = None, 0.0
        n_bloque = int(self.sr * BLOQUE)
        try:
            for texto in trozos:
                if self._corta.is_set():
                    return False
                audio = np.frombuffer(self._sintetiza(texto), np.int16)
                for i in range(0, len(audio), n_bloque):
                    if self._corta.is_set():
                        return False
                    b = audio[i:i + n_bloque]
                    if t0 is None:
                        t0 = time.monotonic()
                    espera = t0 + enviado - ADELANTO - time.monotonic()
                    if espera > 0:
                        time.sleep(espera)
                    elif espera < -0.3:                 # la síntesis se ha retrasado: hubo un hueco
                        t0 = time.monotonic() - enviado + ADELANTO
                    p.stdin.write(b.tobytes())
                    p.stdin.flush()
                    enviado += len(b) / self.sr
                    rms = float(np.sqrt(np.mean(b.astype(np.float32) ** 2))) / 32768
                    self.al_nivel(min(1.0, rms * 6))
            if t0 is not None:                          # que acabe de sonar lo que va por delante
                resto = t0 + enviado - time.monotonic()
                while resto > 0 and not self._corta.is_set():
                    time.sleep(min(0.05, resto))
                    resto = t0 + enviado - time.monotonic()
            return not self._corta.is_set()
        except BrokenPipeError:
            return False
        finally:
            self.al_nivel(0.0)
            self.hablando = False
            try:
                if self._corta.is_set():
                    p.kill()
                else:
                    p.stdin.close()
                    p.wait(timeout=2)
            except Exception:
                p.kill()

    def pitido(self, frecuencia=880, duracion=0.12, volumen=0.25):
        """Aviso corto de «te escucho»."""
        t = np.arange(int(self.sr * duracion)) / self.sr
        x = (np.sin(2 * np.pi * frecuencia * t) * np.minimum(1, (duracion - t) * 40) * volumen * 32767).astype(np.int16)
        p = self._reproductor(self.sr)
        try:
            p.stdin.write(x.tobytes())
            p.stdin.close()
            p.wait(timeout=2)
        except Exception:
            p.kill()
