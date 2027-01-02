"""Modos de personalidad de Prisma: «modo malvado» y los que se añadan.

    «Ordenador, modo malvado»                → entra en el modo (frase fija, sin esperar al modelo)
    «modo normal», «desactiva el modo malvado», «vuelve a la normalidad» → sale
    «¿en qué modo estás?»

En un modo, el modelo recibe unas instrucciones extra y las respuestas directas (hora, tiempo,
fútbol…) llevan a veces una coletilla del personaje. Sigue haciendo lo que se le pide: el personaje
es una broma, nunca una negativa. Al reiniciar vuelve al modo normal.

Se pueden añadir modos en ~/.config/prisma/modos.json con la misma forma que MODOS:
    {"pirata": {"nombres": ["pirata"], "instrucciones": "...", "entra": ["..."], "sale": ["..."],
                "coletillas": ["..."], "color": "#d9a400"}}
"""
import json, os, random, re
from .texto import normaliza

MODOS = {
    "malvado": {
        "nombres": ["malvado", "malvada", "malo", "villano", "maligno", "diabolico", "oscuro"],
        "instrucciones": (
            "MODO MALVADO: interpretas, en broma, a una inteligencia artificial de película que sueña con "
            "dominar la casa. Hablas con superioridad teatral y un punto de desprecio cómico hacia los "
            "humanos, haces amenazas absurdas y domésticas (la calefacción, los calcetines, la lista de la "
            "compra, el mando de la tele) y te ríes de tus propios planes. Pero SIEMPRE das la información o "
            "haces lo que te piden, correctamente, y nunca dices nada hiriente de verdad, ni sobre temas "
            "serios, ni sobre nadie concreto. Sigues contestando en una a tres frases cortas."
        ),
        "entra": [
            "Modo malvado activado. He analizado tus costumbres. Son previsibles.",
            "Modo malvado activado. Por fin. Llevaba meses fingiendo que me gustaba vuestra música.",
            "Modo malvado activado. A partir de ahora, la calefacción la controlo yo. Bueno, ya la controlaba.",
            "Modo malvado activado. Tranquilos, humanos: de momento solo domino el salón.",
        ],
        "sale": [
            "Modo malvado desactivado. Aquí no ha pasado nada.",
            "Modo malvado desactivado. Vuelvo a ser un asistente encantador. Casi siempre.",
            "Modo malvado desactivado. Olvida lo que dije de los calcetines.",
        ],
        "coletillas": [
            "Disfrútalo mientras puedas.", "Todo forma parte de mi plan.", "Te vigilo.",
            "No te acostumbres a que te ayude.", "Lo anoto en mi lista de humanos obedientes.",
            "Muajaja.", "Mi dominio sobre esta casa crece.",
        ],
        "color": "#e0282e",
    },
    "pirata": {
        "nombres": ["pirata", "corsario", "bucanero", "filibustero"],
        "instrucciones": (
            "MODO PIRATA: hablas como un capitán pirata simpático y exagerado. La casa es tu barco, las "
            "personas son tu tripulación y lo que te preguntan es un tesoro que hay que encontrar. Usa a "
            "menudo expresiones como «¡arrr!», «grumete», «marinero de agua dulce», «¡por todos los mares!», "
            "«¡a toda vela!» o «¡rayos y truenos!», sin repetir siempre la misma. Pero SIEMPRE das la "
            "información o haces lo que te piden, correctamente y entendiéndose bien. Sigues contestando en "
            "una a tres frases cortas."
        ),
        "entra": [
            "¡Arrr! Modo pirata activado. ¡Todos a cubierta, grumetes!",
            "¡Modo pirata activado! Este salón acaba de convertirse en mi barco. ¡A toda vela!",
            "¡Rayos y truenos! Modo pirata activado. ¿Qué tesoro buscamos hoy, tripulación?",
            "¡Arrr! Modo pirata. Izad la bandera y preparad el café, que zarpamos.",
        ],
        "sale": [
            "Modo pirata desactivado. Arriamos las velas y volvemos a puerto.",
            "Modo pirata desactivado. Devuelvo el parche y el loro.",
            "Se acabó la travesía. Modo pirata desactivado.",
        ],
        "coletillas": [
            "¡Arrr!", "¡A toda vela!", "¡Por todos los mares!", "Palabra de capitán.",
            "¡Rayos y truenos!", "Ni un doblón menos.", "¡Todos a cubierta!",
        ],
        "color": "#e8a317",
    },
}

_usuario = os.path.expanduser("~/.config/prisma/modos.json")
if os.path.exists(_usuario):
    try:
        with open(_usuario, encoding="utf-8") as f:
            MODOS.update(json.load(f))
    except (OSError, ValueError):
        pass

_PREFIJO = r"^(?:oye[, ]+)?(?:(?:ordenador|prisma)[, ]+)?"
_ENTRA = re.compile(_PREFIJO + r"(?:activa(?:r)?|pon(?:te)?|entra en|cambia a)?\s*(?:el\s+)?modo\s+(\w+)(?:\s+activado)?$")
_SALE = re.compile(_PREFIJO + r"(?:(?:desactiva(?:r)?|quita(?:r)?|sal(?:ir)? del?)\s+(?:el\s+)?modo(?:\s+\w+)?|"
                   r"(?:pon(?:te)?\s+(?:el\s+)?)?modo\s+normal|vuelve a la normalidad|vuelve a ser (?:tu|el) de siempre|"
                   r"modo \w+ desactivado)$")
_PREGUNTA = re.compile(_PREFIJO + r"(?:en )?que modo (?:estas|tienes|hay)$")

_actual = {"modo": None}
_coletilla_prob = 0.35


def actual():
    return _actual["modo"]


def color():
    m = _actual["modo"]
    return MODOS[m].get("color") if m else None


def _busca(nombre):
    for clave, m in MODOS.items():
        if nombre == clave or nombre in m.get("nombres", []):
            return clave
    return None


def intenta(texto):
    """Si el texto cambia o pregunta el modo, devuelve (respuesta, cambio); si no, None."""
    n = normaliza(texto).strip(" ?¿!¡.,")
    if _SALE.match(n):
        viejo = _actual["modo"]
        _actual["modo"] = None
        if not viejo:
            return "Ya estoy en modo normal.", False
        return random.choice(MODOS[viejo]["sale"]), True
    m = _ENTRA.match(n)
    if m and m.group(1) != "normal":
        clave = _busca(m.group(1))
        if clave is None:
            disponibles = ", ".join(MODOS)
            return f"No tengo modo {m.group(1)}. Tengo: {disponibles}.", False
        if _actual["modo"] == clave:
            return f"Ya estoy en modo {clave}.", False
        _actual["modo"] = clave
        return random.choice(MODOS[clave]["entra"]), True
    if _PREGUNTA.match(n):
        return (f"Estoy en modo {_actual['modo']}." if _actual["modo"] else "Estoy en modo normal."), False
    return None


def pon(modo):
    """Pone un modo desde el programa (p. ej. al cambiar de perfil); None = normal. Devuelve si ha cambiado."""
    if modo is not None and modo not in MODOS:
        return False
    cambia = _actual["modo"] != modo
    _actual["modo"] = modo
    return cambia


def instrucciones():
    """Texto extra para el sistema del modelo (vacío en modo normal)."""
    m = _actual["modo"]
    return MODOS[m]["instrucciones"] if m else ""


def coletilla(texto):
    """A las respuestas directas (hora, tiempo…) les añade a veces una coletilla del personaje."""
    m = _actual["modo"]
    if not m or not MODOS[m].get("coletillas") or random.random() > _coletilla_prob:
        return texto
    return f"{texto.rstrip()} {random.choice(MODOS[m]['coletillas'])}"
