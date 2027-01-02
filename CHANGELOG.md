# Changelog
## v0.11.0
- **La voz de Prisma** (`nucleo/voz/`, `docs/20_voz.md`, `instalacion/08_voz.sh`): escucha «Ordenador» o el botón «Hablar», detecta el fin de la frase (Silero), la pasa a texto (faster-whisper), contesta con el asistente de siempre y la dice con Piper frase a frase. Se calla si le vuelves a llamar, baja la música mientras escucha o habla, y la boca del retrato sigue la voz real. Lo escrito también se dice en voz alta.
- Pantalla: `/api/eventos` (avisos de la voz), botón «Hablar», «Micrófono apagado» con el interruptor de silencio.
- `nucleo.json`: los bloques como `"voz"` se mezclan con los valores por defecto en vez de sustituirlos.

## v0.10.10
- **Home Assistant por voz** (`nucleo/fuentes/casa.py`): las frases para la casa («enciende la luz del salón», «pon la calefacción a 21», «¿qué temperatura hay en la cocina?») van a Assist de Home Assistant (`/api/conversation/process`) y Prisma lee su respuesta. Token en `nucleo.json` (ver `17_raspberry.md`).
- Enrutador: «pon un vídeo de…» ya va a YouTube también sin Spotify configurado (antes lo buscaba en la música de la Pi).

## v0.10.9
- **Modo malvado** (`nucleo/personalidad.py`): «Ordenador, modo malvado» / «modo normal». Frases fijas de entrada y salida, instrucciones extra para el modelo, coletillas en hora, tiempo y fútbol, y marco y luces en rojo en la pantalla. Se pueden añadir modos en `~/.config/prisma/modos.json`.
- **Modo pirata** (luces ámbar) y **un modo por perfil** (`modos_por_perfil` en `nucleo.json`): al pasar al retrato de un perfil, Prisma se pone en su modo.

## v0.10.8
- **Palabra de activación «Ordenador»** (`software/palabra_clave/`, `docs/19_palabra_activacion.md`): grabación de muestras reales con el ReSpeaker (`graba_muestras.py`), muestras sintéticas con las voces en español de Piper (`genera_sinteticas.py`), datos de fondo (`datos_fondo.py`), cuaderno de Google Colab que entrena el modelo de openWakeWord (`entrena_ordenador.ipynb`) y prueba en la Pi (`prueba_deteccion.py`). Cadena completa probada con datos de prueba; falta la primera ejecución real en Colab.

## v0.10.7
- **Nueva pieza `placa_encendido_v0_1.stl`:** la placa del pulsador de encendido trasero no existía (solo sus 2 resaltes). Comprobada sin interferencias con el cuerpo de la capucha.
- Botones: los de volumen son de 12 × 12 (dos patillas en diagonal). **Corregido un riesgo:** ya no se propone llevar el otro polo del SS12D00 a GPIO13, porque al silenciar queda a 5 V y dañaría la Pi; el silencio se detecta porque el ReSpeaker desaparece del USB.

## v0.10.6
- `docs/18_primer_arranque.md`: prueba de la electrónica sobre la mesa en 8 fases (fuente, Pololu, Pi y pantalla, sonido, micrófonos, cámara, LEDs y todo junto), con lo que hay que medir en cada una.
- `software/herramientas/prueba_leds.py`: prueba de los WS2812B por SPI con el brillo limitado.

## v0.10.5
- Documentación del KABD-250 con la serigrafía real: J8 alimentación, J10 altavoces (se usa LOUT), J9 entrada (JST PH 2,0 mm de 5 pines: RIN, AGND, LIN, NC, NC). **La placa no trae cable de entrada de audio**: se hace con un JST PH de 5 pines y un jack de 3,5 mm (añadido a la lista de material). Altavoz y radiador con M3 × 12 (el marco mide 6 mm y la junta 2 mm).

## v0.10.4
- **Mirada:** con las variantes `ojos_derecha` y `ojos_izquierda`, en reposo y al hablar aparta la vista a un lado cada 3–9 s durante 0,6–1,6 s (y a veces parpadea al volver). Van en la misma ventana que los ojos cerrados.
- `prepara_retrato.py`: omite las variantes con otra proporción que la base (salen de otra imagen; antes se estiraban), `--sin-fondo` si el recorte de la persona sale mal, y tapa los huecos pequeños del recorte (entre rizos) para que no se vea el fondo aparte a través de ellos. Alinea cada zona de ojos por separado (con OpenCV, también si el generador dibujó las gafas algo más grandes o giradas).

## v0.10.3
- **Varios retratos**, uno por persona: carpetas `~/.config/prisma/retratos/<nombre>/` (preparadas con `prepara_retrato.py`), además del propio y el de muestra. El servidor guarda cuál está activo (`GET /api/retratos`, `POST /api/retrato {"nombre"}`; `elige_retrato()` para el futuro reconocimiento de voz) y la pantalla lo cambia con un fundido de 0,7 s. Para probar: doble toque sobre el retrato o `avatar.cambia("nombre")` en la consola.

## v0.10.2
- Retrato más fluido (`retrato.js`): 60 fotogramas por segundo en vez de 30; la **mandíbula baja** con la apertura de la boca (malla más fina, 72 subdivisiones), así que al hablar el movimiento es continuo y no solo un fundido; **parpadeo con fundido** (70 ms cierra, 50 ms cerrado, 110 ms abre) y a veces doble; el reposo usa **ruido suave** y cambios de postura cada 4–9 s en vez de senos que se repiten; al hablar asiente un poco con cada sílaba. Zona de la mandíbula deducida de la ventana de la boca y ajustable con `mandibula` en `retrato.json`.

## v0.10.1
- Cámara girada 180°, corregido: la v0.10 bajaba el objetivo 5 mm según el plano oficial, pero en la placa de Pep el objetivo está a la altura de una fila de taladros. Frente **v0.11**: resaltes a la altura del objetivo y 12,5 mm por encima; objetivo y guía 9,2 mm más bajos que en la v0.9 para que la placa no choque con el techo. `prueba_camara_v0_2.stl`.

## v0.10
- Cámara girada 180° (D048): frente de la capucha **v0.10** con el agujero del objetivo y la guía de la tapa 5 mm más abajo; los resaltes no cambian. Pieza de prueba `prueba_camara_v0_1.stl`. El agujero del objetivo lleva una membrana de sacrificio de 0,3 mm en el fondo de la guía: en la v0.9 el puente se descolgaba alrededor del agujero y la tapa no corría. `comprobar_capucha.py` OK.

## v0.9.6
- Mando del silencio **v0.5**: agujero de 1,9 mm y columna de 2,8 mm, elegidos con la prueba (3 muescas).

## v0.9.5
- `prueba_mando_silencio_v0_1.stl`: tres mandos con agujero de 1,5 / 1,7 / 1,9 mm para elegir el ajuste con la palanca del SS12D00.

## v0.9.4
- Mando del silencio **v0.4**: la palanca mide 1,1 × 1,1 y el agujero de 1,3 salía más cerrado; ahora 1,6 × 1,6 con chaflán en la boca.

## v0.9.3
- Conversor: Pololu D24V50F5 (5 V, 5 A) en lugar del D36V50F5, agotado. Cabe en el hueco reservado; no cambia ninguna pieza.

## v0.9.2
- Capuchones y mando del silencio **v0.3**: con 0,2 mm por lado rozaban; ahora 0,5 mm (capuchón Ø7,4, mando 2,4 × 3,4). Los huecos de la capucha no cambian.

## v0.9
- **Capucha definitiva (v0.12):** hueco del keystone a 14,9 × 16,6 mm (prueba v0.2, 1 muesca) y medidas del ReSpeaker Lite confirmadas con la placa. Todas las piezas de la carcasa quedan validadas.

## v0.8.6
- Keystone HDMI: la prueba v0.1 quedaba justa. `prueba_keystone_v0_2.stl` con tres huecos de holgura creciente para elegir.

## v0.8.5
- Interruptor de silencio con las medidas del SS12D00 (cuerpo 8 × 3 × 2, palanca 1 × 1 que sobresale 3, recorrido 4): alza de 2,8 mm en la placa de botones, mando `deslizador_silencio_v0_2.stl` con agujero de 1,3 mm y altura corregida (contaba sin la base). Tornillo trasero de la placa a +8,5 mm, fuera del recorrido del mando.
- Botones con los pulsadores de 12 × 12 mm (medidos: cuerpo 11 × 11 × 2,6, botón Ø6, 6 mm, recorrido 0,4). Capucha cuerpo **v0.11**, `placa_botones_v0_2.stl` y `capuchones_botones_v0_2.stl`. Corregido de paso: con el alojamiento de 1 mm el pulsador quedaba demasiado bajo y el capuchón no llegaba a accionarlo; ahora reposa a 0,1 mm y asoma 0,8 mm. Resaltes del botón de encendido a ±10,5 mm.

## v0.8.4
- ReSpeaker Lite según la foto con regla de Seeed: placa 82,7 × 33,9 mm, micrófonos a 72 mm (antes 64). Capucha cuerpo **v0.10** (`capucha_cuerpo_v0_10.stl`, `capucha_v0_10.stl`). Pendiente de confirmar con la placa.

## v0.8.3
- Tapa de la cámara: la v0.1 de la prueba se quedaba trabada en el escalón entre el objetivo y la tapa. Ahora un solo resalte en rampa y dos muescas en V separadas el recorrido, más un tope de un solo sentido al final de la guía. `tapa_camara_prueba_v0_2.stl`, `tapa_camara_corredera_v0_3.stl` y `capucha_frente_v0_9.stl`.

## v0.8.2
- Medidas del imán, la palometa, los marcos y las suspensiones: radiador desplazado 40 mm a la derecha para que su masa y su palometa no choquen con el imán (D047); altavoz 1 mm más adelante; tubos traseros de la caja superior a y = 128.
- Medidas reales del DMA105-4, DMA105-PR y KABD-250. Cubeta **v0.6**: recortes de los anillos a 99,8 mm (cestas de 98,8). Caja superior y balda **v0.2**: taladros del KABD con separadores de nailon M3 de 5 mm, patas de la balda e insertos de la tapa recolocados, paso de cables fuera del SSD. Pendiente: holgura entre el imán del altavoz y la palometa del radiador.

## v0.8.1
- Cubeta **v0.5 en tres piezas** (D046): `cubeta_frente_v0_5.stl`, `cubeta_centro_v0_5.stl` y `cubeta_trasera_v0_5.stl`, de ≈ 7–8,5 h cada una en lugar de 23 h seguidas. Labio-guía interior en U y unión pegada. Patas movidas fuera de los cortes. Sin soportes.

## v0.8
- Salida HDMI al televisor y sitio para un SSD (D045). Capucha cuerpo **v0.9** con hueco keystone HDMI en el lateral izquierdo (`capucha_cuerpo_v0_9.stl`, `capucha_v0_9.stl`; el frente sigue en v0.8) y pieza de prueba `prueba_keystone_v0_1.stl`. SSD NVMe en caja USB 3 en el suelo de la bahía. `comprobar_capucha.py` comprueba también el SSD y el HDMI: sin interferencias.

## v0.7.1
- Holgura de los insertos transparentes 0,10 mm por lado (prueba de franjas: muesca 1). Nuevos `franja_sup_v0_2.stl`, `franja_inf_v0_2.stl` y `difusor_led_v0_3.stl` (el difusor usa ahora la misma holgura). Capucha y cubeta no cambian.

## v0.7
- Capucha **v0.8 en dos piezas** (D044): `capucha_frente_v0_8.stl` (plana, cara vista abajo) y `capucha_cuerpo_v0_8.stl` (boca abajo), sin soportes; labio + 3 M3 × 10 a insertos. Botones del techo 6 mm más atrás. `comprobar_capucha.py` comprueba también las dos mitades.

## v0.6.5
- Pantalla: taladros 1 mm más abajo (plantilla v0.5). Marco de prueba y plantilla **v0.6**, capucha **v0.7**. Sin interferencias.

## v0.6.4
- Pantalla: tras la plantilla v0.4, taladros 2,5 mm más arriba y 5 mm a la izquierda (vista de frente). Marco de prueba y plantilla **v0.5** (172,5 × 130,9 mm), capucha **v0.6** con la pantalla centrada y 15 mm para las clavijas. Sin interferencias.

## v0.6.3
- Pantalla (D043): taladros colocados con la medida tomada en la pantalla (izquierdo a 8 mm del borde del cristal, inferior a 10 mm por debajo). El PCB va 4 mm a la derecha del cristal: marco de prueba **v0.4** (175,5 × 130,9 mm), capucha **v0.5**, pantalla 2 mm a la izquierda del centro y hueco de clavijas de 13 mm. Capucha y volumétrico sin interferencias.

## v0.6.2
- Marco de prueba **v0.3** (`marco_pantalla_prueba_v0_3.stl`, 171,5 × 133,4 mm): mismo contenido que la última v0.2 corregida, con nombre nuevo para no confundirla con la v0.2 errónea de 174 × 130,9 mm. Docs con la tabla para distinguirlas.

## v0.6.1
- Pantalla (D035): taladros y PCB 2,5 mm más arriba respecto al cristal, medido con el marco de prueba. Capucha v0.4.
- Marco de prueba v0.2: la v0.1 salía en espejo (ventana desplazada).

## v0.6
- Bandeja (2a) y caja superior (2b) de la cámara acústica, y balda del KABD-250 (D034): `bandeja_v0_1.stl`, `caja_superior_v0_1.stl`, `balda_kabd_v0_1.stl`. Ver `docs/16_bandeja_caja.md`.
- Cubeta v0.4: reborde delantero para la bandeja, 2 resaltes con inserto y los insertos de los rebordes laterales en y = 80 y 135 mm para los tornillos de la caja.
- Pieza de prueba de las franjas (`prueba_franja_pared_v0_1.stl` + `prueba_franja_insertos_v0_1.stl`, 3 holguras).
- Nuevo `tools/comprobar_camara.py`. Volumen neto medido con todas las piezas: 3,08 L (simulación sin cambios apreciables).

## v0.5.1
- Franjas de luz en los dos cantos del frontal (D033): insertos impresos en filamento transparente y tiras WS2812B de 5 mm detrás, en un canal cerrado separado de la cámara acústica. El color depende del estado del asistente (tabla en `docs/11_software.md`).
- Difusor de la barra LED en transparente.
- Capucha v0.3 y cubeta v0.3 con las ranuras y los canales; nuevos insertos `franja_inf_v0_1.stl` y `franja_sup_v0_1.stl`.
- Pasadores capucha ↔ bandeja 19 mm por detrás del frontal para dejar sitio al canal; la bandeja lleva una muesca que cierra el canal.
- Consumo de los LEDs limitado por software a 0,6 A. Cámara: ≈3,11 L netos.

## v0.5
- Vuelta al boceto original (D031): frontal inclinado 11° continuo, aristas redondeadas, banda de lamas a todo lo ancho bajo la pantalla, laterales lisos y acabado negro mate. Envolvente 205 × 262 × 150 mm.
- Nuevo volumétrico `prisma_volumetrica_v0_5.scad`: altavoz en el frontal inclinado; parte alta de la cámara acústica tras un tabique paralelo al frontal; ≈3,13 L netos.
- Capucha v0.2: perforado trasero, botones en el techo (capuchones de 8 mm y silencio deslizante), botón de encendido trasero (D032).
- Cubeta v0.2: banda de lamas (pasante solo delante del cono), anillo de montaje inclinado.
- Las comprobaciones de capucha y cubeta usan manifold3d (mucho más rápidas).
- v0.4 (capucha y cubeta con estrías) archivada en `enclosure/openscad/archivo/v0_4/`.

## v0.4.1
- Cubeta acústica v0.1 imprimible (`stl/cubeta_v0_1.stl`): rejilla de ranuras integrada delante y detrás, altavoz y radiador montados por dentro sobre anillos, rebordes para la bandeja y la caja superior, refuerzos y patas de TPU (D030).
- Parte alta de la cámara más grande (techo 176 mm, pared delantera en 60 mm) para compensar los anillos: ≈3,1 L netos finales.
- Nuevo `tools/comprobar_cubeta.py`; altavoz y radiador del volumétrico en su posición real.

## v0.4
- Capucha v0.1 imprimible (`stl/capucha_v0_1.stl`): estrías de 4 mm, rejillas integradas, ventana y resaltes de la pantalla, cámara con guía de tapa, ranura y difusor LED, micrófonos con raíles, conector DC, ventilador opcional y uniones.
- División de la carcasa en 4 piezas (D027), estrías (D028) y uniones (D029).
- Cámara: OV5647 (la que hay); el soporte admite también la Camera Module 3.
- Nuevo `tools/comprobar_capucha.py`.

## v0.3.3
- Cámara Raspberry Pi Camera Module 3 centrada sobre la pantalla, en el frontal inclinado (D025).
- Carcasa 16 mm más alta (250 → 266 mm) para alojarla; la cámara acústica no cambia.
- Tapa deslizante de privacidad (D026) con pieza de prueba: `stl/tapa_camara_prueba_v0_1.stl`.

## v0.3.2
- Electrónica propuesta: DAC GY-PCM5102, ReSpeaker Lite USB, Pololu D36V50F5 y Mean Well GST60A24 (D011–D014), con presupuesto de consumo y cableado en `docs/10_electronica.md`.
- LEDs por SPI con adaptador de nivel (D023); cancelación de eco (D024); filtro paso alto en la Pi (D022).
- Simulación de graves (`tools/simulacion_audio.py`): radiador pasivo con ≈10 g, sintonía ≈43 Hz.
- Modelo: DAC, conversor y micrófonos con sus medidas reales; ventilación trasera y lateral; cámara opcional sin posición.

## v0.3.1
- Pantalla con las cotas del plano oficial de Waveshare: 124,27 mm de alto con pestañas, taladros a 156,90 × 114,96 mm y posición exacta de HDMI, micro-USB e interruptor.
- PCB modelado con pestañas y hueco central.
- Medidas de calibre: taladros de 3,0 mm (→ M2.5) y grosor de 9,5 mm + 7 mm del HDMI.
- Marco de pantalla de prueba imprimible: `enclosure/openscad/marco_pantalla_prueba.scad` y `stl/marco_pantalla_prueba_v0_1.stl`.

## v0.3
- Nuevo perfil lateral: frontal inferior vertical + frontal superior inclinado 18° para la pantalla (D015).
- Cámara acústica en L: ≈3,3 L netos medidos sobre el modelo. Con el esquema de v0.2 se quedaba en ≈2,5 L (D016).
- Electrónica en bahía superior. Ventilación pasiva solo en esa zona, sin ventilador junto a la cámara (D017).
- DMA105-PR en la trasera inferior, sin puertos ni rejillas delante (D018).
- Sin fuente interna: entrada DC 24 V de panel (D003, D019).
- Micrófonos y cámara opcional en el techo, zona delantera (D020).
- Pantalla modelada con medidas de la unidad real: cristal, pestañas, taladros, área visible descentrada y conectores en el canto derecho.
- Laterales rectos y 15 mm libres para las clavijas acodadas de la pantalla (D021).
- Bahía reorganizada: Pi 5 en orientación normal con huecos de 20 mm para clavijas; KABD-250 en una balda superior.
- Script `tools/comprobar_volumetrico.py`: volumen de la cámara + interferencias.
- Vistas en `docs/img/`.
- Corregido: en v0.2 el altavoz y el radiador se rotaban dos veces y quedaban fuera de la caja.
- Limpieza: quitados archivos del proyecto Steam Machine que se colaron (`00_parametros.scad`, `GUIA_INICIO.md`); `.gitignore` y `VERSION.md` reescritos para Prisma; LICENSE con titular; `hardware/BOM.csv` convertido a CSV real.
- v0.2 archivada en `enclosure/openscad/archivo/`.

## v0.2
- Raspberry Pi 5 8 GB.
- Waveshare 7" como referencia física principal.
- Envolvente inicial 205×250×145 mm.
- Cámara acústica separada de electrónica.
- Alimentación externa 24 V.
- DMA105-4 + DMA105-PR como arquitectura acústica propuesta.
- KABD-250 como amplificador propuesto.
- Estructura inicial de GitHub.

## v0.1
- Primera maqueta volumétrica.
