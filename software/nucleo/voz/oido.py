"""Oído de Prisma: micrófono (ReSpeaker), palabra «Ordenador», fin de frase y voz a texto.

- El micrófono se lee con arecord a 16 kHz (el ReSpeaker da 2 canales: se usa el 0, ya procesado).
  Si el interruptor de silencio corta el ReSpeaker, arecord termina: se avisa y se reintenta cada 2 s.
- La palabra de activación la detecta openWakeWord con ~/.config/prisma/ordenador.onnx (ver
  docs/19_palabra_activacion.md). Sin ese fichero, Prisma solo escucha al pulsar «Hablar».
- El fin de frase lo decide el detector de voz Silero (el que trae openWakeWord).
- La transcripción la hace faster-whisper (modelo «base», int8, en español).
"""
import collections, os, subprocess, threading, time
import numpy as np

SR = 16000
TRAMA = 1280                                   # 80 ms


class Microfono:
    def __init__(self, cfg, al_silenciar=None):
        self.cfg = cfg
        self.canales = int(cfg.get("canales", 2))
        self.al_silenciar = al_silenciar or (lambda si: None)
        self.p = None
        self.silenciado = None

    def _abre(self):
        orden = self.cfg.get("grabador") or ["arecord", "-q", "-D", self.cfg.get("entrada", "plughw:CARD=Lite"),
                                             "-f", "S16_LE", "-r", str(SR), "-c", str(self.canales), "-t", "raw"]
        self.p = subprocess.Popen(orden, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)

    def tramas(self):
        """Generador infinito de tramas de 80 ms (int16, mono)."""
        bytes_trama = TRAMA * 2 * self.canales
        while True:
            if self.p is None or self.p.poll() is not None:
                self._abre()
            crudo = self.p.stdout.read(bytes_trama)
            if len(crudo) < bytes_trama:               # sin micrófono (silencio físico o desenchufado)
                if self.silenciado is not True:
                    self.silenciado = True
                    self.al_silenciar(True)
                self.p = None
                time.sleep(2)
                continue
            if self.silenciado is not False:
                self.silenciado = False
                self.al_silenciar(False)
            yield np.frombuffer(crudo, np.int16).reshape(-1, self.canales)[:, 0]


class Oido:
    def __init__(self, cfg):
        self.cfg = cfg
        self.palabra = None
        self.vad = None
        self.whisper = None

    def carga(self):
        """Carga los modelos. Devuelve una lista de avisos (lo que falte no impide arrancar)."""
        avisos = []
        import openwakeword
        from openwakeword.model import Model
        from openwakeword.vad import VAD
        openwakeword.utils.download_models(["embedding_model", "melspectrogram", "silero_vad"])
        self.vad = VAD()
        ruta = os.path.expanduser(self.cfg.get("modelo_palabra", "~/.config/prisma/ordenador.onnx"))
        if os.path.exists(ruta):
            self.palabra = Model(wakeword_models=[ruta], inference_framework="onnx")
        else:
            avisos.append(f"Sin {ruta}: solo escucha al pulsar «Hablar».")
        from faster_whisper import WhisperModel
        self.whisper = WhisperModel(self.cfg.get("whisper", "base"), device="cpu", compute_type="int8",
                                    cpu_threads=int(self.cfg.get("hilos_whisper", 4)))
        return avisos

    def oye_palabra(self, trama):
        if not self.palabra:
            return False
        return max(self.palabra.predict(trama).values()) >= float(self.cfg.get("umbral_palabra", 0.5))

    def olvida_palabra(self):
        if self.palabra:
            self.palabra.reset()

    def graba_frase(self, tramas, previo=()):
        """Recoge la frase desde ahora hasta 0,6 s de silencio (o el máximo). Devuelve int16 o None."""
        self.vad.reset_states()
        silencio_fin = float(self.cfg.get("silencio_fin", 0.6))
        espera_max = float(self.cfg.get("espera_inicio", 5))
        max_frase = float(self.cfg.get("frase_max", 10))
        umbral = float(self.cfg.get("umbral_voz", 0.5))
        audio = list(previo)
        hablado, callado, t = False, 0.0, 0.0
        for trama in tramas:
            audio.append(trama)
            t += TRAMA / SR
            if self.vad.predict(trama, frame_size=640) >= umbral:
                hablado, callado = True, 0.0
            elif hablado:
                callado += TRAMA / SR
                if callado >= silencio_fin:
                    break
            if (not hablado and t >= espera_max) or t >= max_frase:
                break
        return np.concatenate(audio) if hablado else None

    def transcribe(self, audio):
        x = audio.astype(np.float32) / 32768
        segs, _ = self.whisper.transcribe(
            x, language="es", beam_size=int(self.cfg.get("beam", 1)), without_timestamps=True,
            condition_on_previous_text=False,
            initial_prompt=self.cfg.get("pista", "Prisma, Home Assistant, Spotify, YouTube, Real Sociedad, Donostia."))
        return " ".join(s.text.strip() for s in segs).strip()
