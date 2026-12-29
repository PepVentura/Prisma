# 10 — Electrónica

## Esquema
```text
Fuente 24 V externa (GST60A24, 60 W)
   │  conector DC de panel (trasera)
   ├──────────────► KABD-250 (amplificador + DSP) ──► DMA105-4
   │                     ▲ entrada AUX analógica
   └─► Pololu D24V50F5 (24 → 5 V, 5 A)
          ├─► Raspberry Pi 5 (USB-C)
          │      ├─ I²S ──► GY-PCM5102 (DAC) ──► jack 3,5 mm ──► AUX del KABD-250
          │      ├─ HDMI + USB ──► pantalla Waveshare 7"
          │      ├─ USB ──► ReSpeaker Lite (micrófonos)
          │      ├─ CSI ──► Camera Module 3 (sobre la pantalla)
          │      └─ SPI (GPIO10) ──► 74AHCT125 ──► barra ──► franja izq. ──► franja der. (WS2812B)
          └─► alimentación de los LEDs (inyectada en la barra y en cada franja)
```

## Selección
| Función | Modelo | Por qué | Medidas |
|---|---|---|---|
| DAC | **GY-PCM5102** (PCM5102A) | El KABD-250 solo tiene entrada analógica y Bluetooth, sin I²S. Barato, bien soportado en la Pi 5 (`dtoverlay=hifiberry-dac`), 112 dB SNR, salida jack de 2,1 V rms | 32 × 14 mm |
| Micrófonos | **ReSpeaker Lite USB** (XMOS XU316, 2 micrófonos) | Cancelación de eco, supresión de ruido y ganancia automática por hardware, por USB. El XVF3800 (4 micrófonos) es mejor, pero su placa de 99 mm no cabe bajo el techo con la pantalla inclinada delante | 86 × 35 mm |
| Conversor 24 → 5 V | **Pololu D24V50F5** (ref. 2851) | 5 V, 5 A en continuo, entrada de 6 a 38 V, 80–95 % de rendimiento, salida fija. Sustituye al D36V50F5, agotado; cabe en el mismo hueco | 17,8 × 20,3 × 8,8 mm (hueco reservado de 25,4 × 25,4) |
| Fuente | **Mean Well GST60A24-P1J** | 24 V, 2,5 A, 60 W, de sobremesa, clavija 5,5 × 2,1 mm. Da un 60 % de margen sobre el pico calculado | externa |
| Cámara | **OV5647 5 MP** (compatible con la cámara oficial v1.3; ya la tienes) | Foco fijo, 1080p. Suficiente para detectar caras y videollamadas. La Camera Module 3 (autofoco, 12 MP) tiene la misma placa y encaja en el mismo soporte | 25 × 24 mm, unos 9 mm de fondo |
| LEDs | Barra WS2812B (8–12) + 2 franjas de tira WS2812B de 5 mm a 160 LED/m (≈36 LEDs cada una, D033) + **SN74AHCT125** | La Pi da 3,3 V y los WS2812B esperan 5 V en datos: el 74AHCT125 adapta el nivel | — |

## Presupuesto de consumo (estimación)
**Rama de 5 V**

| Consumidor | Pico estimado |
|---|---:|
| Raspberry Pi 5 + Active Cooler | 15 W |
| Pantalla Waveshare 7" | 3 W |
| ReSpeaker Lite | 0,5 W |
| DAC | < 0,1 W |
| ≈84 × WS2812B (barra + franjas), corriente limitada por software a 0,6 A | 3 W (≈25 W si se encendiesen todos en blanco al 100 %: no permitido) |
| **Total** | **≈ 21,5 W → 4,3 A a 5 V** (conversor de 5,5 A: margen de 1,2 A) |

**Rama de 24 V**

| Consumidor | Pico estimado |
|---|---:|
| Conversor (21,5 W / 0,9) | 24 W |
| KABD-250, un canal a ≈10 W (límite del Xmax, ver `05_audio.md`) | 13 W |
| **Total** | **≈ 37 W** (fuente de 60 W) |

El KABD-250 recomienda 4 A porque está pensado para 2 × 50 W. Aquí solo se usa un canal y el altavoz no admite más de unos 10 W en graves, así que 2,5 A sobran.

## Conexiones
### Alimentación de la Pi 5
- Del Pololu a la Pi con un cable USB-C corto (solo alimentación) y cable de 0,5 mm² o más grueso.
- La Pi 5 solo reconoce 5 A si la fuente lo anuncia por USB-PD, y el Pololu no lo hace. Para que los USB den su corriente completa (la pantalla y los micrófonos cuelgan de ellos):
  - EEPROM (`sudo rpi-eeprom-config --edit`): `PSU_MAX_CURRENT=5000`
  - `/boot/firmware/config.txt`: `usb_max_current_enable=1`

### DAC GY-PCM5102 → Pi 5
| DAC | Pi 5 (pin) |
|---|---|
| VIN | 3,3 V (1) |
| GND | GND (6) |
| BCK | GPIO18 (12) |
| LRCK | GPIO19 (35) |
| DIN | GPIO21 (40) |
| SCK | a GND (el PCM5102A genera el reloj internamente) |

`/boot/firmware/config.txt`: `dtoverlay=hifiberry-dac`. Del jack del DAC a la entrada J9 del KABD-250 con un cable hecho a mano (ver abajo): **la placa no trae cable de entrada de audio**.

### KABD-250: conexiones
Trae tres cables: alimentación (J8), altavoces (J10) y pulsador de emparejar Bluetooth (J3, no se usa). Serigrafía de la cara de abajo:

| Conector | Qué es | Pines | Cable |
|---|---|---|---|
| **J8** (negro, 2 pines) | Alimentación 12–24 V | rojo +, negro − | El que trae: a los 24 V de la fuente |
| **J10** (negro, 2 × 2) | Altavoces | LOUT+, LOUT−, ROUT+, ROUT− | El que trae (4 hilos negros). Solo un canal: **LOUT+ → + del DMA105, LOUT− → −**; los otros dos, aislados |
| **J9** (blanco, 5 pines, JST PH 2,0 mm) | Entrada analógica | desde el lado de la antena: **RIN, AGND, LIN, NC, NC** | **Hecho a mano:** JST PH de 5 pines con cable + jack macho 3,5 mm: punta → LIN, anillo → RIN, malla → AGND |
| J7 (blanco, 6 pines) | Salida de línea | ROUT, NC, GND, GND, NC, LOUT | No se usa |
| J3 (2 pines) | Emparejar Bluetooth | — | No se usa |

- **Qué hilo de J10 es cada uno:** con el cable enchufado, mide continuidad entre la punta de cada hilo y los cuatro pines soldados de J10 en la cara de abajo, que llevan la serigrafía LOUT+, LOUT−, ROUT+ y ROUT−. Marca los dos de LOUT con cinta o termorretráctil.
- **Polaridad:** si el altavoz va al revés, trabaja en contra del radiador pasivo y se pierden graves.
- El software manda el sonido en mono a los dos canales, así que funciona por cualquiera; se usa LOUT por convención.

### Barra WS2812B
- Datos: GPIO10 (SPI0 MOSI, pin 19) → 74AHCT125 alimentado a 5 V → resistencia de 330 Ω → DIN del primer LED.
- Condensador de 1000 µF entre 5 V y GND en la entrada de la barra.
- Franjas (D033): cada una son dos tramos, uno en la cubeta (≈15 LEDs) y otro en la capucha (≈21 LEDs), unidos en la junta con un conector JST de 3 pines para poder abrir la carcasa. Los datos bajan por la franja izquierda y vuelven a subir por un hilo fino dentro del canal hasta la franja derecha. Los cables salen a la bahía por el extremo superior de cada canal.
- Alimentación: 5 V y GND inyectados en la entrada de la barra y en lo alto de cada franja, con cable de 0,5 mm².
- **Límite de corriente obligatorio en el software:** 0,6 A en total para los LEDs (por ejemplo, brillo global máximo de 0,25 y nunca blanco a tope en todos). Sin ese límite podrían pedir más de 4 A y tumbar la Pi.
- La librería clásica `rpi_ws281x` no funciona en la Pi 5 (su chip de E/S, el RP1, es distinto). Se controla por SPI, por ejemplo con `adafruit-circuitpython-neopixel-spi`.

## Botones (D032)
| Botón | Conexión |
|---|---|
| Volumen − | Pulsador 12 × 12 entre GPIO5 (pin 29) y GND, con *pull-up* interno. Tiene 4 patillas unidas por parejas: usa dos en diagonal |
| Volumen + | Pulsador 12 × 12 entre GPIO6 (pin 31) y GND, con *pull-up* interno. Dos patillas en diagonal |
| Silencio de micrófonos | Interruptor SS12D00 en serie con el cable rojo (+5 V) del USB del ReSpeaker Lite: los micrófonos se apagan físicamente. **No conectes el otro polo a un GPIO:** al silenciar queda a 5 V y los GPIO solo admiten 3,3 V. El software sabe que está en silencio porque el ReSpeaker desaparece del USB |
| Encendido | Pulsador al conector `PWR BUT` (J2) de la Pi 5: pulsación corta apaga bien, otra la enciende |

## Audio: filtro y cancelación de eco
- **Filtro paso alto de 40 Hz (D022) y ecualización:** en la Pi, con CamillaDSP o un filtro de PipeWire. Así no hace falta el programador DSPB-ICP1 para el DSP del KABD-250, que se queda con sus ajustes por defecto y los potenciómetros.
- **Cancelación de eco:** el ReSpeaker Lite cancela el eco por hardware si recibe como referencia el mismo audio que suena. La música sale por el DAC, así que PipeWire envía una copia al ReSpeaker por USB; su salida queda sin conectar. Si esa vía no funciona bien, la alternativa es la cancelación de eco por software de PipeWire (`module-echo-cancel`, WebRTC), que funciona con cualquier micrófono.

## Cámara (D025)
**Ubicación:** centrada en la franja del frontal inclinado, justo encima del cristal de la pantalla.

Opciones descartadas:
| Ubicación | Por qué no |
|---|---|
| Techo | Mira hacia arriba y ya lo ocupan los micrófonos |
| Franja de LEDs, entre pantalla y altavoz | Solo 11 mm de alto, demasiado baja (vería al usuario desde abajo) y pegada al altavoz, que la haría vibrar |
| Laterales | Descentrada: la cara del usuario saldría de perfil y el seguimiento del avatar quedaría torcido |
| Módulo espía diminuto en los 12 mm libres sobre la pantalla | Cabría sin cambiar la carcasa, pero con un sensor antiguo (OV5647, sin autofoco) |

**Por qué encima de la pantalla:**
- mira de frente al usuario cuando mira la pantalla, como una webcam de portátil;
- queda a la mayor altura del aparato;
- comparte la inclinación de 18° de la pantalla, así que apunta ligeramente hacia arriba, hacia la cara de quien está sentado a la mesa;
- está lo más lejos posible del altavoz.

**Espacio:** en v0.5 la cámara cabe en el bisel superior del frontal inclinado; la altura total (262 mm) sale de apilar altavoz, bandeja, pantalla y cámara.

**Montaje (D048):** la placa se atornilla por detrás del frontal (taladros M2) **girada 180°, con el conector arriba**. En esta placa el objetivo está a la altura de la fila de taladros más alejada del conector; girada, esa fila queda abajo y la placa entera por encima de la pantalla (con el conector abajo asomaba 3–4 mm en la ventana). Para que la placa no choque con el techo, el agujero del objetivo y la guía de la tapa bajan 9,2 mm respecto a la v0.9. El cable plano sale hacia arriba y se dobla hacia atrás hasta el conector CSI de la Pi. La imagen se gira 180° por software (`rpicam-hello --rotation 180`, o en Picamera2 `Transform(hflip=1, vflip=1)`).

**Privacidad (D026): tapa deslizante obligatoria.**
- Corredera de 16 × 12 mm en una guía en cola de milano rebajada 1,6 mm en el frontal. Queda casi enrasada y no se puede perder.
- Se desliza 14 mm hacia la derecha para descubrir el objetivo. Dos resaltes marcan las posiciones abierta y cerrada.
- Pieza de prueba para ajustar holguras antes del frontal definitivo: `enclosure/openscad/tapa_camara_prueba.scad` → `stl/tapa_camara_prueba_v0_2.stl`. Se imprimen la placa y la corredera planas, sin soportes; si la corredera va dura o floja, ajusta `clear`.
- **Retención (v0.2):** un único resalte en rampa de 0,35 mm en el fondo de la guía y dos muescas en V en la corredera, separadas exactamente el recorrido (14 mm): hace clic en cerrada y en abierta, y en medio la corredera pasa por encima. Al final de la guía, un tope de un solo sentido deja meter la corredera pero no sacarla. En la v0.1 había dos escalones rectos de 0,3 mm y el del lado de la tapa no la dejaba pasar.
- Además, el software encenderá un LED de la barra mientras la cámara esté activa.

![Tapa de la cámara](img/tapa_camara_prueba.png)

## Pendiente
- Confirmar la separación real de los micrófonos del ReSpeaker Lite para situar los agujeros del techo.
