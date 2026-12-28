# 12 — Avatar

El avatar es un **retrato ilustrado animado (2,5D)** en estilo cómic semirrealista: una ilustración con capas
(ojos, boca, expresión) que el motor anima con pequeñas deformaciones. Se parece a la ilustración original
pero está viva, y para la Pi 5 es mucho más ligero que un personaje 3D (D041).

## Cómo funciona
- `software/interfaz/retrato.js` (WebGL, sin librerías) carga `/retrato/retrato.json`, que el servidor saca de:
  1. `~/.config/prisma/retrato/` — **tu retrato**, preparado con la herramienta de abajo;
  2. si no, `software/interfaz/retrato_muestra/` — la oficial científica de Prisma (imágenes de Pep, 18/10/2026), ya preparada.
- Si hay **decorado aparte** (`fondo`), la persona se recorta automáticamente y se pone delante; el decorado no se mueve.
- La imagen base se deforma con una malla: la cabeza se balancea e inclina alrededor del cuello y los hombros suben y bajan al respirar. Al hablar, la **mandíbula baja** con la apertura de la boca, así que el movimiento es continuo y no solo un fundido entre imágenes.
- Se dibuja a **60 fotogramas por segundo**, como la pantalla. En reposo se mueve con ruido suave y cambia de postura cada 4–9 s, para que no se note un patrón; el parpadeo se funde en ≈0,2 s y a veces es doble. Las capas (recortes pequeños con bordes difuminados) siguen la misma deformación, así que encajan siempre.
- Si no hay WebGL o falla algo, se queda la cara simple. Nada se rompe.
- El borde del retrato y un brillo abajo toman el color del estado, como el marco y las franjas LED.

| Estado | Capa | Movimiento |
|---|---|---|
| reposo | — | balanceo lento, respiración, parpadeo cada 2,5–6,5 s |
| escucha | `sonrisa` | inclina la cabeza |
| pensando / buscando | `piensa` | cabeza un poco arriba, sin parpadear |
| hablando | `boca_a/e/o/i/u` | bocas con fundido según el volumen de la voz |
| error | `triste` | — |

Las capas que falten simplemente no se usan. Al hablar, la boca sigue un ritmo de sílabas con pausas entre palabras y solo cambia de forma cuando está casi cerrada, para que nunca se mezclen dos bocas abiertas; las expresiones se funden despacio y los cambios de postura en ≈0,25 s. Si una variante cambia la postura (en `piensa` aparece la mano), se usa entera y se funde con la base en vez de recortarla.

![Estados: reposo, hablando (a, o), pensando, error](img/avatar_estados.png)
 **Labios:** ahora se simula un ritmo de sílabas; con la voz (Piper) seguirán el volumen real: `window.avatar.nivel(0..1)`.

![La oficial científica en la pantalla](img/avatar_retrato.png)

## Crear el personaje definitivo
Personaje **original**: oficial científico de una nave, estilo cómic semirrealista, uniforme propio y emblema de un prisma. Inspirado en la ciencia ficción de los 60, **sin elementos de Star Trek** (ni personajes, ni uniformes, insignias o puente de la serie). Responderá a «Ordenador».

### 1. Imagen base (cualquier generador de imágenes)
> Semi-realistic comic illustration, warm painted style, like a graphic novel. Bust portrait of a friendly woman science officer, about 35, looking straight at the viewer, mouth closed, soft neutral smile. Original sci-fi uniform: deep teal fitted tunic with a high asymmetric silver collar and a small glowing prism-shaped badge on the chest. Background: retro-futuristic 1960s spaceship control room, curved consoles with colourful backlit square buttons, large dark screens, soft lighting. Portrait format 4:5, centered, shoulders visible, front-facing.

Repite hasta que te guste. Debe mirar de frente y con la boca cerrada.

### 2. Variantes de la misma imagen
Sobre la imagen elegida, pide cambios pequeños **sin cambiar nada más** («keep everything else exactly the same»):
| Archivo | Petición |
|---|---|
| `ojos_cerrados` | same image, eyes gently closed |
| `boca_a` | same image, mouth open saying "a" |
| `boca_e` | same image, mouth saying "e", lips stretched |
| `boca_o` | same image, mouth round saying "o" |
| `piensa` | same image, eyes looking up to the side, thoughtful |
| `ojos_derecha` / `ojos_izquierda` *(opcional)* | same image, eyes looking to the right / to the left, head still |
| `sonrisa` *(opcional)* | same image, warm open smile |
| `triste` *(opcional)* | same image, slightly worried expression |

Mínimo: `base`, `ojos_cerrados`, `boca_a` y `boca_o`. No importa si en las bocas cierra los ojos o si retoca la barbilla: de esas imágenes solo se toma la zona entre la nariz y la barbilla.
Opcional, `fondo`: el decorado sin la persona. Si está, la persona se recorta (fondo liso detrás de ella en las demás imágenes).

### 3. Prepararlas en la Pi
Copia las imágenes con esos nombres a una carpeta (p. ej. `~/retrato_nuevo/base.png`, `boca_a.png`…) y:
```bash
python3 ~/prisma/software/herramientas/prepara_retrato.py ~/retrato_nuevo
```
Si hay `fondo` necesita rembg (`pip install "rembg[cpu]" --break-system-packages`; descarga un modelo de 180 MB la primera vez y tarda ≈1 min en la Pi). También me puedes pasar las imágenes y te las preparo.
Todas las variantes deben salir **de la misma base** y con su tamaño: si una tiene otra proporción, se omite (el generador partió de otra imagen y la cara no coincidiría).
Si el generador redibuja mucho (pelo rizado), las zonas automáticas salen enormes: indícalas a mano con `--ojos` y `--boca`. Si el recorte de la persona sobre el `fondo` sale mal (rizos, un objeto en la mano), usa `--sin-fondo`: el decorado se queda pegado a la imagen y solo se balancea lo que está cerca de la cabeza.
Si no hay `ojos_cerrados` (que sirve para situar la boca), indica la zona de la boca a mano: `--boca X,Y,ANCHO,ALTO` en píxeles de la imagen base. Igual con `--ojos` si al cerrar los ojos el generador cambió también la sonrisa.
Alinea cada variante con la base, detecta qué zona cambia, iguala el color y recorta solo esa zona. Si el generador movió o retocó algo más, se ignora. Crea `~/.config/prisma/retrato/` con `retrato.json`; recarga la pantalla (`F5`).
En `retrato.json` se pueden ajustar a mano `cabeza` (centro y radio de lo que se balancea), `cuello_y`, `centro` (encuadre), `zoom` y `fondo.centro` (qué parte del decorado se ve).
La mandíbula se deduce de la ventana de la boca. Si baja de más o mueve lo que no debe, añade en `retrato.json`:
```json
"mandibula": {"x": 707, "labios_y": 334, "menton_y": 403, "ancho": 84, "baja": 0.12}
```
`x` es el centro de la boca, `labios_y` la línea entre los labios, `menton_y` el borde del mentón, `ancho` la mitad de la anchura que se mueve (px de la imagen base) y `baja` la fracción de labios → mentón que baja con la boca abierta del todo. `window.avatar.info()` en la consola muestra los valores que usa.

## Varios retratos (uno por persona)
Cada persona puede tener su retrato en `~/.config/prisma/retratos/<nombre>/`, preparado igual que arriba:
```bash
python3 ~/prisma/software/herramientas/prepara_retrato.py ~/retrato_gemma ~/.config/prisma/retratos/gemma
```
- Disponibles, en este orden: `propio` (`~/.config/prisma/retrato/`, si existe), los de `retratos/` y `muestra`.
- El servidor recuerda cuál está activo (`~/.config/prisma/retrato_activo`) y la pantalla lo comprueba cada 2 s; al cambiar, el nuevo aparece con un fundido de 0,7 s y sigue en el mismo estado (hablando, pensando…).
- **Para probar:** doble toque sobre el retrato pasa al siguiente; en la consola del navegador, `avatar.lista()` y `avatar.cambia("gemma")`; desde otro programa, `curl -X POST -d '{"nombre":"gemma"}' http://127.0.0.1:8080/api/retrato`.
- **Con el reconocimiento de voz** (pendiente): al identificar quién habla, el núcleo llamará a `elige_retrato(nombre)`; si no reconoce la voz, se queda el que haya.
- Los retratos de personas reales o con personajes de series se quedan **solo en la Pi**, fuera del repositorio.

## Alternativa 3D (VRM)
Sigue disponible el motor 3D (`avatar.js`, Three.js + three-vrm incluidos): si copias un personaje VRM a `~/.config/prisma/avatar.vrm` y no hay retrato propio, se usa ese.
