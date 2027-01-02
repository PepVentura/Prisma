"""La voz de Prisma: escucha «Ordenador» (o el botón «Hablar»), entiende la frase, la pasa al asistente
y dice la respuesta. Todo lo que pasa se avisa a la pantalla por nucleo.eventos.

Estados que ve la pantalla: escucha → pensando/buscando → hablando → reposo.
Mientras escucha o habla, baja la música (Spotify y el reproductor de la pantalla).
Si se dice «Ordenador» mientras habla, se calla y escucha.

Configuración («voz» en ~/.config/prisma/nucleo.json): ver CONFIG["voz"] en config.py.
"""
import collections, re, threading, time, traceback
from .. import eventos
from ..config import CONFIG
from .oido import Microfono, Oido, TRAMA, SR
from .boca import Boca

# Lo que Whisper «oye» a veces en el silencio o con ruido
_ALUCINACIONES = re.compile(r"^(?:subt[ií]tulos|gracias por ver|suscr[ií]bete|amara\.org|¡?gracias!?\.?$|\.+$|m+\.?$)", re.I)


class Voz:
    def __init__(self, asistente, cfg, musica=None):
        self.asistente = asistente
        self.cfg = cfg
        self.musica = musica                      # módulo nucleo.fuentes.musica (para bajar Spotify)
        self.oido = Oido(cfg)
        self.boca = Boca(cfg, al_nivel=self._nivel)
        self.mic = Microfono(cfg, al_silenciar=self._silenciado)
        self._pide = threading.Event()            # botón «Hablar» de la pantalla
        self._cola_decir = []
        self.listo = False
        self.error = None
        self.avisos = []
        self._ultimo_nivel = 0.0
        self._volumen_spotify = None
        self._hilo_habla = None

    # ---- arranque ----
    def arranca(self):
        threading.Thread(target=self._vive, daemon=True, name="voz").start()

    def _vive(self):
        try:
            self.avisos = self.oido.carga()
            self.boca.carga()
            self.listo = True
            eventos.publica({"tipo": "voz", "lista": True, "avisos": self.avisos})
            self._bucle()
        except Exception as e:
            self.error = str(e)
            traceback.print_exc()
            eventos.publica({"tipo": "voz", "lista": False, "error": self.error})

    # ---- desde la pantalla ----
    def escucha_ya(self):
        """Botón «Hablar»: escucha sin esperar la palabra (y calla si estaba hablando)."""
        self.boca.calla()
        self._pide.set()

    def di(self, trozos):
        """Dice en voz alta una respuesta que llegó por escrito (los trozos de /api/preguntar)."""
        if not self.listo:
            return
        self.boca.calla()
        if self._hilo_habla and self._hilo_habla.is_alive():
            self._hilo_habla.join(timeout=1)
        self._hilo_habla = threading.Thread(target=self._habla, args=(iter(trozos), True), daemon=True)
        self._hilo_habla.start()

    # ---- bucle principal ----
    def _bucle(self):
        tramas = self.mic.tramas()
        previo = collections.deque(maxlen=4)      # 0,3 s antes de empezar a grabar
        for trama in tramas:
            previo.append(trama)
            despierta = self._pide.is_set() or self.oido.oye_palabra(trama)
            if not despierta:
                continue
            self._pide.clear()
            self.boca.calla()                      # si estaba hablando, se calla
            if self._hilo_habla and self._hilo_habla.is_alive():
                self._hilo_habla.join(timeout=1)
            self.oido.olvida_palabra()
            self._atenua(True)
            eventos.publica({"tipo": "estado", "estado": "escucha", "origen": "voz"})
            self.boca.pitido()
            audio = self.oido.graba_frase(tramas, previo)
            previo.clear()
            texto = self.oido.transcribe(audio) if audio is not None else ""
            if not texto or _ALUCINACIONES.match(texto):
                eventos.publica({"tipo": "estado", "estado": "reposo", "origen": "voz"})
                self._atenua(False)
                continue
            eventos.publica({"tipo": "usuario", "texto": texto, "origen": "voz"})
            # Responde en otro hilo: así este sigue oyendo «Ordenador» mientras habla
            self._hilo_habla = threading.Thread(target=self._responde, args=(texto,), daemon=True)
            self._hilo_habla.start()
            self.oido.olvida_palabra()

    def _responde(self, texto):
        trozos = []
        listo = threading.Event()

        def eventos_asistente():
            for ev in self.asistente.procesa(texto):
                ev["origen"] = "voz"
                if ev["tipo"] == "trozo":
                    trozos.append(ev["texto"])
                    listo.set()
                eventos.publica(ev)
            listo.set()
            trozos.append(None)

        def generador():                          # trozos según llegan, hasta el final (None)
            i = 0
            while True:
                while i >= len(trozos):
                    listo.wait(0.05)
                    listo.clear()
                t = trozos[i]
                i += 1
                if t is None:
                    return
                yield t

        threading.Thread(target=eventos_asistente, daemon=True).start()
        self._habla(generador(), False)

    def _habla(self, trozos, atenua):
        if atenua:
            self._atenua(True)
        try:
            self.boca.habla(trozos)
        finally:
            eventos.publica({"tipo": "habla_fin", "origen": "voz"})
            self._atenua(False)

    # ---- avisos ----
    def _nivel(self, v):
        if abs(v - self._ultimo_nivel) > 0.03 or v == 0:
            self._ultimo_nivel = v
            eventos.publica({"tipo": "nivel", "valor": round(v, 2)})

    def _silenciado(self, si):
        eventos.publica({"tipo": "silencio", "silenciado": si})

    def _atenua(self, si):
        """Baja la música mientras escucha o habla, y la devuelve después."""
        eventos.publica({"tipo": "atenua", "si": si})          # reproductor de la pantalla
        m = self.musica
        if not m:
            return

        def spotify():
            try:
                if not m.configurado():
                    return
                if si and self._volumen_spotify is None:
                    e = m.estado()
                    if e.get("estado") == "sonando" and e.get("dispositivo") == CONFIG.get("spotify_dispositivo", "Prisma"):
                        self._volumen_spotify = e.get("volumen") or 60
                        m.accion("vol_abs", max(5, self._volumen_spotify // 4))
                elif not si and self._volumen_spotify is not None:
                    v, self._volumen_spotify = self._volumen_spotify, None
                    m.accion("vol_abs", v)
            except Exception:
                pass
        threading.Thread(target=spotify, daemon=True).start()

    def estado(self):
        return {"lista": self.listo, "error": self.error, "avisos": self.avisos,
                "palabra": self.oido.palabra is not None, "silenciado": bool(self.mic.silenciado)}
