# 20 — La voz de Prisma
Prisma escucha **«Ordenador»**, o el botón **«Hablar»** de la pantalla, entiende la frase, contesta con el mismo cerebro que por escrito y **lo dice en voz alta**. El código está en `software/nucleo/voz/`.

```text
ReSpeaker ─► «Ordenador» (openWakeWord) ─► «tin» ─► frase hasta 0,6 s de silencio (Silero)
          ─► texto (faster-whisper base, int8) ─► asistente (el de siempre) ─► trozos
          ─► Piper (es_ES davefx) frase a frase ─► aplay ─► DAC ─► KABD ─► altavoz
                                                    └─► nivel de la voz ─► boca del retrato
```

## Qué hace
- **Se despierta** con «Ordenador» (necesita `~/.config/prisma/ordenador.onnx`, ver `19_palabra_activacion.md`) o con el botón **Hablar**. Antes de escuchar suena un «tin» corto.
- **Sabe cuándo terminas** por los 0,6 s de silencio. Espera como mucho 5 s a que empieces y graba como mucho 10 s de frase.
- **Empieza a hablar con la primera frase** de la respuesta, sin esperar a que el modelo acabe.
- **Si dices «Ordenador» mientras habla** (o pulsas Hablar), se calla y te escucha.
- **Lo escrito también lo dice en voz alta.** Se quita con `"leer_escrito": false`.
- **Baja la música** mientras escucha o habla, a la cuarta parte, tanto en Spotify (en el altavoz «Prisma») como en el reproductor de la pantalla, y la devuelve al terminar.
- **La pantalla lo sigue todo:** «Te escucho», la frase que ha entendido, «Pensando», la respuesta, y **la boca del retrato se mueve con la voz real**.
- **Interruptor de silencio:** si el ReSpeaker desaparece, la pantalla dice «Micrófono apagado». Vuelve solo al encenderlo.
- Lo que Whisper a veces «oye» en el silencio («Subtítulos…», «Gracias por ver») se descarta.

## Instalación (en la Pi, con el audio de las fases 4 y 5 funcionando)
```bash
git -C ~/prisma pull
bash ~/prisma/software/instalacion/08_voz.sh
```
El script:
- instala faster-whisper, Piper y openWakeWord;
- descarga la voz `es_ES-davefx-medium` y el modelo *base* de Whisper;
- crea una salida de sonido **«prisma»** que manda lo mismo al DAC y al ReSpeaker (ver abajo);
- reinicia Prisma.

### Por qué se manda el sonido también al ReSpeaker
El ReSpeaker quita el eco comparando lo que oye con lo que **le llega a él** por USB. Prisma suena por el DAC, así que la salida «prisma» hace una copia para el ReSpeaker. Sin ella, mientras Prisma habla o suena música, se oye a sí misma y entiende peor.

Para comprobarlo: `pactl list short sinks` debe mostrar `prisma`, y `pactl info` debe tenerla como salida predeterminada. Raspotify también debe salir por la predeterminada para que la música se cancele igual. Si el script no encuentra las dos salidas, conecta el DAC y el ReSpeaker y vuelve a ejecutarlo.

## Ajustes (`~/.config/prisma/nucleo.json`, bloque `"voz"`)
Solo hace falta poner lo que cambie:
```json
{ "voz": { "umbral_palabra": 0.6, "silencio_fin": 0.8 } }
```
| Clave | Por defecto | Para qué |
|---|---|---|
| `activa` | `true` | `false` apaga la voz: Prisma vuelve a ser solo de texto |
| `entrada`, `canales` | `plughw:CARD=Lite`, `2` | Micrófono (`arecord -L`) |
| `salida` | `default` | Por dónde suena (la salida «prisma») |
| `voz`, `velocidad` | davefx, `1.0` | Voz de Piper; más de 1 = más despacio |
| `whisper`, `hilos_whisper` | `base`, `4` | Si entiende mal, `small`, aunque es ≈3 veces más lento |
| `modelo_palabra`, `umbral_palabra` | `~/.config/prisma/ordenador.onnx`, `0.5` | Sube el umbral si se despierta solo; bájalo si no te oye |
| `silencio_fin` | `0.6` | Sube a 0,8–1,0 si te corta al hacer pausas |
| `espera_inicio`, `frase_max` | `5`, `10` | Segundos |
| `leer_escrito` | `true` | Decir también lo que se pregunta escribiendo |

Tras cambiar algo: `systemctl --user restart prisma`.

## Si algo falla
- **No aparece el botón Hablar:** la voz no ha arrancado. `journalctl --user -u prisma -n 40` muestra por qué, y `curl -s localhost:8080/api/estado` también lo dice en `"voz"`.
- **Te escucha pero no entiende nada:** prueba el micrófono con `arecord -D plughw:CARD=Lite -f S16_LE -r 16000 -c 2 -d 4 /tmp/p.wav && aplay /tmp/p.wav`.
- **No se oye:** prueba la salida con `speaker-test -D default -c 2 -t sine -l 1`.
- **Se oye a sí misma** (contesta a lo que ella dice): la salida «prisma» no está como predeterminada (ver arriba).

## Lo que queda comprobado y lo que no
- **Probado** con un micrófono simulado (una frase sintetizada), el detector de voz Silero real, el reloj como respuesta y un reproductor de prueba:
  - secuencia completa de avisos a la pantalla (escucha → frase → pensando → hablando → respuesta → fin de voz);
  - nivel de la boca;
  - bajar y subir la música;
  - cortar una respuesta escrita al pulsar Hablar;
  - arranque del servidor sin las librerías, que avisa en vez de fallar.
- **Sin probar:** faster-whisper y Piper de verdad (no se pueden descargar desde el entorno de desarrollo), la copia del sonido en PipeWire y los tiempos reales en la Pi.
