"""Prisma — textos para entrenar «Ordenador» (D040).

POSITIVAS: formas de decir la palabra (la entonación cambia con la puntuación en Piper).
PARECIDAS: palabras y frases que suenan parecido y NO deben despertarlo (las más importantes).
NEGATIVAS: frases normales de casa, para que aprenda que hablar no es llamarle.
"""

PALABRA = "ordenador"

POSITIVAS = [
    "ordenador", "Ordenador.", "¡Ordenador!", "Ordenador,", "¿Ordenador?", "Ordenador...",
    "¡Ordenador, ", "ordenador.", "¡ordenador!",
]

PARECIDAS = [
    "ordenar", "ordenado", "ordenada", "ordena", "ordenamos", "ordenan", "ordenaba", "orden", "la orden",
    "ordenanza", "ordeñador", "organizador", "ordinario", "adorador", "adorno",
    "comedor", "contador", "ventilador", "trabajador", "ganador", "mirador", "corredor", "aviador",
    "hora de nadar", "a la hora de nada", "o de nada", "por de nada", "ordena dos", "hordas",
    "hora de comer", "todo un señor", "de nada, amor", "oye, Prisma", "Prisma", "prismático",
    "ordena la mesa", "ordena tu cuarto", "el orden de la lista", "por orden",
    "a la orden", "hora del desayuno", "ahora de nada", "ordeña la vaca", "hola, doctor",
    "el motor", "el mostrador", "el ascensor", "el calentador", "el radiador", "el congelador",
]

NEGATIVAS = [
    "¿Qué hora es?", "Pon la lavadora, por favor.", "Hoy hace bastante frío.", "¿Has visto mis llaves?",
    "Vamos a cenar a las nueve.", "Apaga la luz del salón.", "Mañana tengo que madrugar.",
    "¿Dónde está el mando de la tele?", "Me voy a dar una ducha.", "Josep, ¿vienes?", "Marimar, ya está la comida.",
    "Gemma, baja un momento.", "Está lloviendo otra vez.", "Pásame la sal.", "¿Qué ponen hoy en la tele?",
    "Voy a comprar el pan.", "El tren sale a las ocho y cuarto.", "No encuentro el cargador del móvil.",
    "Esta noche hay partido.", "¿Quieres un café?", "Cierra la ventana, que entra aire.", "Ya he tendido la ropa.",
    "Hay que llamar al fontanero.", "La reunión es el jueves.", "¿Te acuerdas de aquel verano?",
    "Sube un poco la calefacción.", "Qué bien huele la cocina.", "El perro del vecino no para de ladrar.",
    "He aparcado en la calle de atrás.", "¿Cuánto cuesta eso?", "Mañana vamos a San Sebastián.",
    "La impresora ya ha terminado la pieza.", "Pon música tranquila.", "¿A qué hora llega tu madre?",
    "Tengo que arreglar la bici.", "Hoy no me apetece salir.", "Se ha fundido la bombilla del pasillo.",
    "Vamos a ver una película.", "Me he dejado el paraguas.", "Estoy cansado de trabajar.",
    "¿Me ayudas a poner la mesa?", "Qué frío hace en el garaje.",
    "La sopa está muy caliente.", "Ya es casi la hora de dormir.", "¿Has regado las plantas?",
    "Dile que me llame luego.", "Esta semana trabajo de tarde.", "¿Qué tiempo hará el domingo?",
    "Hemos quedado en el bar de siempre.", "Voy a sacar la basura.", "Eso no es lo que te dije.",
    "Pon el lavavajillas cuando acabes.", "El coche hace un ruido raro.", "Venga, que llegamos tarde.",
    "Sí, claro, ahora voy.", "No, gracias.", "Vale, de acuerdo.", "¿Cómo se dice esto en euskera?",
    "Egun on.", "Kaixo, zer moduz?", "Eskerrik asko.",
]
