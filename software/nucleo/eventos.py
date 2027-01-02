"""Avisos del núcleo a la pantalla (Server-Sent Events en /api/eventos): lo que pasa por voz,
el nivel de la voz para la boca del retrato, y si los micrófonos están silenciados."""
import queue, threading

_subs = []
_cerrojo = threading.Lock()


def publica(ev):
    with _cerrojo:
        for q in list(_subs):
            try:
                q.put_nowait(ev)
            except queue.Full:                    # una pantalla que no lee: se descarta lo viejo
                try:
                    q.get_nowait()
                    q.put_nowait(ev)
                except queue.Empty:
                    pass


def suscribe():
    q = queue.Queue(maxsize=200)
    with _cerrojo:
        _subs.append(q)
    return q


def baja(q):
    with _cerrojo:
        if q in _subs:
            _subs.remove(q)
