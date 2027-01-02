"""La casa con Home Assistant: Prisma le pasa la frase a su agente de conversación (Assist).

Home Assistant ya entiende en español órdenes como «enciende la luz del salón», «baja las persianas
del dormitorio», «pon la calefacción a 21 grados» o «¿qué temperatura hay en la cocina?», y conoce tus
dispositivos, áreas y alias. Prisma solo decide que la frase es para la casa y lee lo que conteste.

Configuración en ~/.config/prisma/nucleo.json:
    "home_assistant": "http://192.168.1.X:8123",
    "home_assistant_token": "<token de acceso de larga duración>",
    "home_assistant_agente": ""        # opcional: otro agente de Assist (p. ej. uno con LLM)
Ver docs/17_raspberry.md.
"""
import json, re, urllib.error, urllib.request
from ..config import CONFIG
from ..texto import normaliza

_PREFIJO = re.compile(r"^(?:oye[, ]+)?(?:(?:ordenador|prisma)[, ]+)", re.I)
_VERBO = (r"(?:enciende|encienda|encender|prende|apaga|apague|apagar|sube|subir|baja|bajar|abre|abrir|"
          r"cierra|cerrar|activa|activar|desactiva|desactivar|pon|poner|ajusta|ajustar|cambia|regula|"
          r"para|deten|arranca)")
_COSA = (r"(?:luz|luces|lampara|lamparas|foco|focos|bombilla|bombillas|tira led|tira de led|persiana|"
         r"persianas|toldo|toldos|estor|estores|cortina|cortinas|calefaccion|termostato|radiador|"
         r"aire acondicionado|climatizacion|ventilador|enchufe|escena|aspirador|aspiradora|"
         r"robot|riego|garaje|puerta del garaje|caldera|deshumidificador|purificador)")
_ORDEN = re.compile(rf"\b{_VERBO}\b.*\b{_COSA}\b")
_PREGUNTA = re.compile(rf"^(?:esta|estan|hay)\b.*\b(?:encendid|apagad|abiert|cerrad)\w*\b.*\b{_COSA}\b|"
                       rf"^(?:esta|estan)\b.*\b{_COSA}\b.*\b(?:encendid|apagad|abiert|cerrad)\w*\b")
_ESTANCIA = (r"(?:salon|comedor|cocina|dormitorio|habitacion|cuarto|bano|aseo|despacho|estudio|pasillo|"
             r"entrada|recibidor|garaje|terraza|jardin|casa|dentro)")
_TEMP_DENTRO = re.compile(rf"\b(?:temperatura|humedad|cuantos grados)\b.*\b(?:en|de|del)\s+(?:el |la |los |las )?{_ESTANCIA}\b")


def configurado():
    return bool(CONFIG.get("home_assistant") and CONFIG.get("home_assistant_token"))


def entiende(texto):
    """La frase (sin «Ordenador,» delante) si es para la casa; si no, None."""
    limpio = _PREFIJO.sub("", texto.strip())
    n = normaliza(limpio).strip(" ?¿!¡.")
    if _ORDEN.search(n) or _PREGUNTA.search(n) or _TEMP_DENTRO.search(n):
        return limpio.strip(" ?¿!¡.") or limpio
    return None


def responde(frase):
    """Texto hablado con lo que conteste Home Assistant."""
    if not configurado():
        return ("Para manejar la casa necesito la dirección de Home Assistant y un token de acceso. "
                "Está explicado en la guía de la Raspberry.")
    datos = {"text": frase, "language": "es"}
    if CONFIG.get("home_assistant_agente"):
        datos["agent_id"] = CONFIG["home_assistant_agente"]
    req = urllib.request.Request(
        CONFIG["home_assistant"].rstrip("/") + "/api/conversation/process",
        data=json.dumps(datos).encode(), method="POST",
        headers={"Authorization": "Bearer " + CONFIG["home_assistant_token"], "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=6) as r:
            d = json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 401:
            return "Home Assistant no acepta mi token. Revisa el de nucleo.json."
        raise
    resp = d.get("response", {})
    texto = resp.get("speech", {}).get("plain", {}).get("speech", "").strip()
    if resp.get("response_type") == "error" and not texto:
        texto = "Home Assistant no ha podido hacerlo."
    return texto or "Hecho."
