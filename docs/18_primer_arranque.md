# 18 — Primer arranque por fases
Antes de meter nada en la caja, se prueba todo **sobre la mesa**, añadiendo una pieza en cada fase. Si algo falla, se sabe en qué fase ha sido. Las conexiones están en [10_electronica.md](10_electronica.md) y la configuración de la Pi en [17_raspberry.md](17_raspberry.md).

**Antes de empezar**
- Mesa sin nada metálico suelto; las placas, sobre cartón o una alfombrilla.
- Polímetro a mano. Cada vez que cambies cables, **desenchufa la fuente de la red**.
- Conecta siempre la **GND primero**.

## Fase 1 — Fuente y conector de la trasera
1. Fuente GST60A24 enchufada, sin nada conectado: en la clavija, **24 V** (centro positivo).
2. Suelda el conector DC de panel y sus cables de 0,75 mm². Mide en los extremos: **+24 V en el rojo**.

## Fase 2 — Pololu D24V50F5 sin carga
1. VIN ← +24 V, GND ← GND. EN y PG sin conectar.
2. Mide en VOUT: **5,0–5,1 V**. Si no sale, desenchufa y revisa la polaridad de VIN.
3. Suelda el cable USB-C corto de solo alimentación a VOUT y GND, y mide en el propio conector USB-C (VBUS y GND): 5 V.

## Fase 3 — Pi 5 con pantalla
1. En la Pi, ya con el sistema (ver 17_raspberry.md), antes de cambiar de alimentación:
   - `sudo rpi-eeprom-config --edit` → `PSU_MAX_CURRENT=5000`
   - en `/boot/firmware/config.txt`, quita el `#` de `usb_max_current_enable=1`
2. Apaga, conecta la pantalla (HDMI0 + micro-USB «Touch» a un USB 2.0; interruptor *Backlight* en ON) y alimenta la Pi **desde el Pololu**.
3. Comprueba:
   - imagen a 1024 × 600 y el táctil responde;
   - `vcgencmd get_throttled` → **`throttled=0x0`** (sin caídas de tensión). Cualquier otro valor: cable USB-C demasiado fino o largo.
   - `vcgencmd pmic_read_adc EXT5V_V` → entre 4,95 y 5,15 V.

## Fase 4 — Sonido: DAC, KABD-250 y altavoz
1. **Polaridad del altavoz (sin amplificador):** toca un momento sus terminales con una pila de 1,5 V. Si el cono sale hacia fuera, el terminal que toca el **+** de la pila es el **+**. Márcalo.
2. DAC: 5 cables a la Pi (pines 1, 6, 12, 35 y 40). Puentes de soldadura según 10_electronica.md.
3. Cable de entrada: hilos del JST PH a los agujeros **L, G y R** del DAC (L → LIN, G → AGND, R → RIN de J9).
4. KABD-250: J8 ← 24 V; J10 → altavoz por **LOUT+ / LOUT−** (los otros dos hilos, aislados); J9 ← cable del DAC.
5. En `config.txt`, quita el `#` de `dtoverlay=hifiberry-dac` y reinicia.
6. Comprueba:
   - `aplay -l` muestra **sndrpihifiberry**;
   - con el volumen bajo: `speaker-test -D plughw:CARD=sndrpihifiberry -c 2 -t sine -f 220 -l 1`
   - después, música (por ejemplo Spotify Connect, ver 17_raspberry.md).
7. Si hay zumbido: revisa que todas las GND vayan a un punto común y que el cable del DAC no pase junto al Pololu.

## Fase 5 — Micrófonos: ReSpeaker Lite e interruptor de silencio
1. USB-C del ReSpeaker a un USB 2.0 de la Pi, con el SS12D00 cortando el **+5 V (rojo)** del cable.
2. `arecord -l` debe mostrar el **ReSpeaker Lite**. Graba y escucha:
   ```bash
   arecord -D plughw:CARD=Lite -f S16_LE -r 16000 -c 2 -d 5 /tmp/prueba.wav && aplay -D plughw:CARD=sndrpihifiberry /tmp/prueba.wav
   ```
   (Si el nombre de la tarjeta es otro, usa el que salga en `arecord -l`.)
3. Pasa el interruptor a silencio: el ReSpeaker debe **desaparecer** de `arecord -l` y de `lsusb`.

Con el sonido (fase 4) y los micrófonos (fase 5) funcionando, ya se puede instalar la voz: `bash ~/prisma/software/instalacion/08_voz.sh` (ver [20_voz.md](20_voz.md)).

## Fase 6 — Cámara
1. Cable de 22 a 15 pines en **CAM/DISP 0**, con los contactos hacia el lado correcto en los dos extremos.
2. `bash ~/prisma/software/instalacion/prueba_camara.sh`. La imagen saldrá **al revés** (la cámara va girada 180°, D048); para verla derecha: `rpicam-hello --rotation 180 -t 5000`.

## Fase 7 — LEDs
1. 74AHCT125 en la placa perforada, alimentado a 5 V; GPIO10 (pin 19) → entrada; salida → 330 Ω → DIN de la barra; condensador de 1000 µF entre 5 V y GND a la entrada de la barra.
2. Primero **solo la barra**: `python3 ~/prisma/software/herramientas/prueba_leds.py --leds 12`
3. Luego barra + franjas: `python3 ~/prisma/software/herramientas/prueba_leds.py --leds 84` (ajusta al número real). Si el blanco amarillea al final de la tira, falta inyectar 5 V en ese extremo.
4. `--apaga` los deja apagados.

## Fase 8 — Todo junto, 10 minutos
1. Música a volumen alto, LEDs encendidos, cámara en vista previa y una pregunta a Prisma por texto.
2. Cada pocos minutos:
   - `vcgencmd get_throttled` → sigue en **`0x0`**;
   - `vcgencmd measure_temp` → por debajo de **70 °C** con el Active Cooler;
   - el Pololu y el KABD, templados al tacto, nunca quemando.
3. Si todo va bien: a la caja, en el orden de [13_montaje.md](13_montaje.md).
