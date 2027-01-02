# 11 — Software
Puesta en marcha de la Raspberry: ver `17_raspberry.md`. Primer arranque del hardware, por fases: `18_primer_arranque.md`. La voz (escuchar y hablar): `20_voz.md`.


## Arquitectura (D036): todo en local, en la Pi 5
Objetivo: **que Prisma empiece a contestar en 1–3 s** en lo habitual, sin depender de la nube.

```text
"Ordenador…" (openWakeWord)
   └► fin de frase (VAD, 0,3–0,5 s) ─► voz a texto (faster-whisper base, ≈1 s)
         └► ENRUTADOR DE ÓRDENES (sin IA, instantáneo)
               ├─ orden conocida ──────────► acción directa ───────────────┐
               │  (hora, temporizador, volumen, música, vídeo, luces de HA,│
               │   tiempo con Open-Meteo, «busca…» con respuesta directa)  │
               ├─ pregunta a Internet ─► SearXNG ─► respuesta directa o    │
               │                         resumen corto con el modelo       │
               └─ charla libre ───────► modelo pequeño (Ollama), en streaming
                                                                           ▼
                        texto a voz (Piper, frase a frase) ─► altavoz + avatar + LEDs
```

La clave es que **la IA solo trabaja cuando hace falta**: la mayoría de lo que se pide a un asistente son órdenes que se resuelven sin modelo de lenguaje. Y cuando trabaja, Prisma empieza a hablar con la primera frase, sin esperar a la respuesta completa.

### Tiempo hasta que empieza a hablar (estimado, desde que terminas de hablar)
| Tipo de petición | Ejemplo | Tiempo |
|---|---|---:|
| Orden directa | «Pon un temporizador de 10 minutos», «sube el volumen», «enciende la luz del comedor» | ≈ 1–1,5 s |
| Multimedia | «Pon música de Queen en Spotify», «pon en YouTube el último vídeo de…» | ≈ 1,5 s hasta la confirmación |
| Dato con respuesta directa | «¿Qué tiempo hará mañana?», «¿quién escribió…?» (ficha de Wikipedia) | ≈ 2–3 s |
| Charla libre | «Cuéntame un chiste», «explícame qué es un radiador pasivo» | ≈ 2–4 s |
| Pregunta a Internet que hay que resumir | «¿Qué ha pasado hoy con…?» | ≈ 5–8 s (dice «Lo busco» al momento) |

### Piezas
| Función | Elección | Notas |
|---|---|---|
| Palabra de activación | openWakeWord | «Ordenador», con modelo propio: ver `19_palabra_activacion.md` |
| Voz a texto | faster-whisper (modelo *base*, int8) | Si falla mucho en español, *small* (más lento) |
| Enrutador | Frases de plantilla, al estilo de Home Assistant (hassil), y coincidencia aproximada | Ampliable sin programar |
| Modelo de lenguaje | Ollama con un modelo de 1,5–2B (Qwen3 1.7B, Gemma 4 e2b o el mejor del momento; se comparan en la Pi) | Siempre cargado; instrucciones cortas para que responda en 1–3 frases |
| Internet | SearXNG en Docker, en la propia Pi | Solo los 2–3 primeros resultados, recortados |
| Texto a voz | Piper, voz en español de España | Lee frase a frase mientras el modelo escribe |
| Casa | API de Home Assistant | Luces, persianas, escenas… |

## Modos de personalidad («modo malvado»)
Idea tomada de Atlas. Con **«Ordenador, modo malvado»**, Prisma pasa a ser, en broma, una IA de película que sueña con dominar la casa. Hace amenazas absurdas con la calefacción, los calcetines o el mando de la tele, pero **sigue haciendo bien lo que se le pide**.

- **Entrar:** «modo malvado», «activa el modo malvado», «modo villano». **Salir:** «modo normal», «desactiva el modo malvado», «vuelve a la normalidad». **Preguntar:** «¿en qué modo estás?».
- Las frases de entrada y salida son fijas y suenan al momento, sin esperar al modelo. Cambian cada vez.
- En la charla, el modelo recibe unas instrucciones extra del personaje. A la hora, el tiempo y el fútbol les añade a veces una coletilla («Todo forma parte de mi plan.»). Las noticias y las búsquedas no se tocan.
- El marco de la pantalla y las luces se vuelven **rojos**, y el rótulo dice «Modo malvado».
- Al reiniciar, vuelve al modo normal.
- **Modo pirata:** «Ordenador, modo pirata» (o «corsario», «bucanero»). Un capitán pirata simpático para quien la casa es su barco y la familia su tripulación: «¡arrr!», «grumete», «¡a toda vela!»… Igual que el malvado, contesta bien a lo que se le pide. Luces en **ámbar**.
- **Un modo por perfil:** en `~/.config/prisma/nucleo.json`, `"modos_por_perfil": {"gemma": "pirata"}` hace que, al cambiar al retrato de ese perfil (con doble toque o, más adelante, al reconocer su voz), Prisma se ponga en ese modo. Al volver a un perfil sin modo, se quita. Un modo pedido a mano se respeta.
- **Más modos:** se añaden en `~/.config/prisma/modos.json`, con la misma forma que los de `nucleo/personalidad.py`.

## Multimedia
La pantalla de 7" y el altavoz convierten a Prisma también en reproductor. Todo se puede pedir por voz o con el dedo, y mientras suena algo el asistente baja el volumen al escuchar.

| Qué | Cómo | Control por voz |
|---|---|---|
| Vídeo y música locales | mpv (carpeta de la Pi o compartida por la red) | Sí |
| YouTube | mpv + yt-dlp, a pantalla completa | Sí: «pon en YouTube…» busca y reproduce |
| Spotify | Spotify Connect (librespot/Raspotify) con la cuenta Premium. Prisma aparece como altavoz en la app | Sí, con la API de Spotify y tu cuenta: busca y lanza en Prisma |
| Cualquier app del móvil | Prisma como altavoz Bluetooth y AirPlay (shairport-sync) | Pausa y volumen |

Mientras se ve un vídeo, la IA queda en reposo para no competir por la CPU. La Pi 5 descodifica por hardware HEVC; H.264 lo hace por software, sin problema a la resolución de la pantalla.

## Luz de estado (D033)
![Estados de luz](img/prisma_v0_5_estados_luz.jpg)

Las franjas de los cantos, la barra bajo la pantalla y un marco de color que la interfaz dibuja alrededor de la pantalla cambian juntos según el estado. Colores de partida (configurables):

| Estado | Franjas y barra | Marco en pantalla |
|---|---|---|
| Reposo | Apagadas o blanco cálido muy tenue (modo ambiente) | No |
| Escucha (tras la palabra de activación) | Cian fijo, sube de intensidad | Cian |
| Pensando | Pulso violeta que recorre las franjas de abajo arriba | Violeta tenue |
| Hablando | Cian; la barra sigue el volumen de la voz | Cian tenue |
| Micrófonos silenciados (interruptor: el ReSpeaker desaparece del USB) | Rojo tenue fijo en la barra | No |
| Aviso, temporizador o mensaje | Ámbar parpadeando despacio | Ámbar |
| Error o sin conexión | Naranja fijo | No |
| Cámara activa | Un LED blanco en lo alto de cada franja (privacidad) | — |
| Modo noche | Brillo al 10 % o apagado | — |

Límite de corriente de los LEDs: 0,6 A (ver `10_electronica.md`).
