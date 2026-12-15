// Prisma v0.5 — todas las cotas en mm
// Ejes: X = ancho (izq→der), Y = fondo (frente→trasera), Z = alto.
// Origen en la esquina frontal-inferior-izquierda de la envolvente.
//
// v0.5 vuelve al boceto original (D031): frontal inclinado continuo de arriba abajo,
// aristas redondeadas, banda de lamas bajo la pantalla y acabado negro mate.
//
// Sistema del frontal: s = distancia a lo largo de la cara exterior inclinada desde la base,
// n = profundidad hacia dentro, perpendicular al frontal.
//   y = s·sen(a) + n·cos(a)      z = s·cos(a) − n·sen(a)

// ---------------------------------------------------------------------------
// Envolvente exterior (D009, D031)
// ---------------------------------------------------------------------------
outer_w = 205;
outer_h = 262;    // altavoz + bandeja + pantalla + cámara apilados en el frontal inclinado
outer_d = 150;    // +5 mm respecto a v0.4 para compensar el volumen que quita el frontal inclinado
corner_r = 9;     // radio de las aristas redondeadas

wall      = 3;    // pared exterior
wall_int  = 5;    // tabiques internos (cámara acústica: más rígidos)

front_angle = 11;               // inclinación del frontal (y de la pantalla y el altavoz)
screen_angle = front_angle;     // alias usado por las piezas de prueba
top_setback = outer_h * tan(front_angle);   // ≈ 50,9

// ---------------------------------------------------------------------------
// Pantalla Waveshare 7" HDMI LCD (C) Rev4.1
// Cotas del PCB, taladros y conectores: plano oficial de Waveshare.
// Cristal y área visible: medidos sobre fotos de la unidad real (±1 mm).
// Montada en HORIZONTAL; mirando de frente, el flex del LCD queda abajo y los
// conectores (HDMI, micro-USB táctil, interruptor de retroiluminación) en el
// canto DERECHO, en la mitad superior.
// Coordenadas locales: x desde el borde izquierdo, z desde el borde inferior de
// las pestañas, y hacia atrás desde la cara del cristal.
// ---------------------------------------------------------------------------
screen_w      = 164.9;   // ancho total (plano)
screen_h      = 124.27;  // alto total con pestañas (plano)
screen_body_h = 106.96;  // alto del PCB entre pestañas (plano)
screen_tab_gap = 148.9;  // hueco entre pestañas (plano)
glass_h       = 99.8;    // alto del cristal (foto)
glass_z0      = 16.4;    // borde inferior del cristal sobre el borde inferior de las pestañas (foto)
screen_t      = 7.9;     // cara del cristal → cara delantera del PCB (medido: 9,5 hasta la trasera del PCB)
screen_pcb_t  = 1.6;
screen_comp_t = 4;       // componentes generales detrás del PCB
screen_active_w = 154.21; screen_active_h = 85.92;   // área visible 1024×600
screen_active_x0 = 3.6;            // margen izquierdo cristal → área visible (derecho ≈ 7,1)
screen_active_z0 = glass_z0 + 9.0; // margen inferior ≈ 9,0 (superior ≈ 4,9)
screen_hole_dx = 156.9; screen_hole_dz = 114.96;    // taladros (plano), a 4,0 mm de los laterales
screen_hole_z0 = (screen_h - screen_hole_dz) / 2;   // 4,655
screen_hole_d = 3.0;     // medido → tornillos M2.5
// Posición real de los taladros respecto al cristal, medida en la pantalla (22/10/2026, D043):
// centro del taladro izquierdo a 8 mm del borde izquierdo del cristal y centro del inferior a
// 10 mm por debajo del borde inferior del cristal (lado del flex). Los centros, a 156,9 × 114,96.
// De ahí sale cuánto está desplazado el PCB (taladros, pestañas y conectores) respecto al cristal:
screen_hole_glass_x = 3.0;      // v0.5: 5 mm a la izquierda (vista de frente) tras la plantilla v0.4
screen_hole_glass_below = 8.5;   // v0.6: 1 mm más abajo que la v0.5 (plantilla, 23/10)
screen_pcb_dx = screen_hole_glass_x - (screen_w - screen_hole_dx) / 2;          // −1,0 → PCB 1 mm a la izquierda del cristal
screen_pcb_dz = (glass_z0 - screen_hole_glass_below) - screen_hole_z0;          // 3,245 (D035: 2,5; D043: 1,745 → 4,245 → 3,245)
// Taladros en coordenadas del cristal (x desde su borde izquierdo, z como glass_z0)
screen_holes = [for (dx = [0, screen_hole_dx], dz = [0, screen_hole_dz])
                   [screen_hole_glass_x + dx, glass_z0 - screen_hole_glass_below + dz]];
// Conectores en el canto derecho (plano), desde el borde superior de las pestañas:
// HDMI 18–34 mm, micro-USB táctil 41–49 mm, interruptor 54–62 mm
screen_conn_top = 15;
screen_conn_bot = 65;
screen_conn_proud = 2;
screen_conn_depth = 7;
plug_clear = 15;         // hueco lateral para clavijas acodadas a 90°
screen_x_shift = 0;      // desplazamiento de la pantalla a la izquierda respecto al centro
screen_s0 = 118.5;       // posición del borde inferior de las pestañas a lo largo del frontal (s)

// ---------------------------------------------------------------------------
// Cámara acústica (D016, D031): bloque inferior de ancho y fondo completos +
// bloque superior-trasero tras un tabique paralelo al frontal (detrás de la pantalla)
// ---------------------------------------------------------------------------
chamber_low_top  = 108;  // techo del bloque inferior = cara inferior de la bandeja = unión cubeta/capucha
part_n           = 26;   // cara delantera del tabique inclinado (profundidad n desde la cara exterior)
chamber_up_top   = 182;  // techo interior del bloque superior-trasero
acoustic_target_l = 3.5;
bracing_allow_l   = 0.10;

// ---------------------------------------------------------------------------
// Audio
// ---------------------------------------------------------------------------
speaker_d = 105; speaker_depth = 53;   // DMA105-4: del marco al fondo del imán (medido)
spk_magnet_d = 35; spk_magnet_l = 18;   // imán (Ø medido; largo estimado); la cesta se estrecha hasta él
frame_t = 6;                            // grosor del marco del altavoz y del radiador (medido)
drv_frame = 104.1; drv_cut = 99.8;     // marco cuadrado (medido) y recorte: la cesta mide 98,8
pr_frame  = 104.1; pr_cut  = 99.8;     // DMA105-PR: marco (medido) y recorte: la cesta mide 98,8
pr_d      = 104; pr_depth  = 50;       // hasta la goma trasera (medido)
pr_bolt_depth = 60; pr_nut_w = 22; pr_xmax = 9;   // hasta la palometa (medido), su ancho (medido) y recorrido
pr_ring_d = 60; pr_mass_d = 42;         // aro trasero de la cesta y tubo central con arandelas (estimados de la foto)
pr_dx = 40;                             // radiador desplazado 40 mm a la derecha (D047): coaxial, su masa y palometa chocaban con el imán
drv_clear = 6;                          // marco a 6 mm de la rejilla: suspensión 3 (medido) + Xmax 2,5 + margen (D047)
pr_clear  = 14;                         // radiador: suspensión 4 (medido) + Xmax 9 + margen
bolt_off  = 44.9;                       // taladros en las esquinas, ±44,9 mm (89,8 entre centros, medido)
drv_s     = 58.5;                       // centro del altavoz a lo largo del frontal (s)
drv_n     = wall + drv_clear;           // plano del marco del altavoz (n)
audio_center_z = drv_s * cos(front_angle) - drv_n * sin(front_angle);   // ≈ 55,5
pr_flange_y = outer_d - wall - pr_clear;

// Banda de lamas del frontal (D031)
grille_s0 = 12; grille_s1 = 104;        // tramo de la banda a lo largo del frontal
grille_margin_x = 22;                   // la banda ocupa todo el ancho salvo 22 mm por lado

// ---------------------------------------------------------------------------
// Electrónica (bahía superior, sobre la tapa de la cámara)
// ---------------------------------------------------------------------------
bay_floor_z = chamber_up_top + wall_int;   // 187

pi_w = 85; pi_d = 56; pi_h = 25;   // Pi 5 con Active Cooler; USB a la derecha, micro-HDMI/USB-C hacia delante
kabd_w = 91.4; kabd_d = 68.6; kabd_h = 23;   // medido
kabd_hole_in = 3; kabd_hole_d = 4;          // 4 taladros Ø4 a 3 mm de los bordes (medido)
kabd_standoff = 5;                          // separadores de nailon M3 de 5 mm sobre la balda
dac_w = 32; dac_d = 14; dac_h = 10;            // GY-PCM5102
buck_w = 25.4; buck_d = 25.4; buck_h = 9.5;    // hueco reservado; va el Pololu D24V50F5 (17,8 × 20,3 × 8,8), D014
bracket_z = bay_floor_z + pi_h + 3;            // balda del KABD-250
port_clear = 20;

// SSD (D045): NVMe M.2 2230/2242 en caja USB 3, pegado con velcro en el suelo de la bahía, delante
// del conversor y del DAC y bajo la balda del KABD. Cable USB corto acodado a un USB 3 de la Pi.
// (Una placa NVMe bajo la Pi la subiría ≈ 14 mm y el KABD chocaría con el ReSpeaker y los botones.)
ssd_w = 75; ssd_d = 27; ssd_h = 11;            // caja típica de 2242 (verificar con la comprada)
ssd_pos = [117, 88];                           // esquina x, y sobre el suelo de la bahía

// Salida HDMI para el televisor (D045): conector keystone HDMI hembra-hembra en el lateral izquierdo,
// unido por dentro al micro-HDMI 1 de la Pi con un cable micro-HDMI → HDMI corto
hdmi_y = 110; hdmi_z = 239;                    // centro del hueco en el lateral izquierdo
ks_w = 14.9; ks_h = 16.6;                      // hueco keystone: elegido con prueba_keystone_v0_2 (1 muesca, +0,4 sobre el estándar)
ks_t = 2.0;                                    // grosor de pared en el hueco (las pestañas del keystone piden ≤ 2,2)
ks_pocket = [26, 28];                          // rebaje interior (y, z) donde la pared baja a ks_t

// Entrada DC y botón de encendido en la trasera
dc_d = 11.2; dc_depth = 20;
dc_x = 30; dc_z = bay_floor_z + 58;
power_btn_x = 52; power_btn_z = dc_z;

// Botones del techo (D032): capuchones de 8 mm enrasados sobre pulsadores de 6 × 6 mm,
// e interruptor deslizante de silencio de micrófonos (corta la alimentación USB del ReSpeaker)
btn_cap_d = 8; btn_x = outer_w - 26;
btn_y = [84, 102];              // volumen −, volumen + (6 mm más atrás que en v0.7: junta de la capucha, D044)
mute_y = 124;                   // interruptor deslizante
mute_travel = 4; mute_knob = [3, 4];   // recorrido de la palanca (medido) y sección del mando en la ranura
ss_body = [3, 8, 2]; ss_lever = [1, 1, 3];   // SS12D00 (medido): cuerpo ancho × largo × alto; palanca 1 × 1, sobresale 3

// Iluminación y captación
led_bar_w = 140; led_bar_h = 3;
led_s = 117;                    // franja LED a lo largo del frontal (s)
mic_w = 83; mic_d = 34.4; mic_h = 8;   // ReSpeaker Lite USB: placa 82,7 × 33,9 (confirmado con la placa) + holgura
mic_spacing = 72;                      // 72,1 entre puertos (confirmado con la placa)
mic_y = 97;
mic_rail_gap = 1.8;

// Franjas de luz en los cantos del frontal (D033): insertos transparentes en una ranura de la
// pared y, detrás, un canal cerrado con una tira WS2812B de 5 mm que da el color según el estado
edge_strip_w  = 4;                      // ancho visible de la franja
edge_strip_xc = corner_r + 1.5 + edge_strip_w / 2;   // centro, desde cada lateral (12,5): justo dentro del redondeo
edge_strip_s0 = grille_s0;              // empieza a la altura de la banda de lamas
edge_strip_s1 = 248;                    // y acaba antes del redondeo del techo
edge_ch_w   = 7;                        // hueco del canal (tira de 5 mm + holgura)
edge_ch_n   = 9;                        // fondo del hueco (la tira queda a ≈6 mm de la cara exterior)
edge_ch_t   = 1.5;                      // paredes del canal
edge_ins_clear = 0.10;                  // holgura por lado de los insertos y del difusor (elegida con prueba_franja: muesca 1)

// Bandeja (2a) y caja superior (2b) de la cámara acústica (D027, D034)
tray_screw_x = 25;          // 2 tornillos M3 avellanados de la bandeja a insertos en la cubeta (x desde cada lateral)
tray_screw_n = 10;          // ... a 10 mm detrás de la cara exterior del frontal, en z = chamber_low_top
tray_front_gap = 1.0;       // holgura delantera: la capucha baja en vertical y su frontal inclinado avanza ≈1 mm en los últimos 5 mm
box_t   = 2.5;              // paredes de la caja superior (PETG)
box_gap = 0.3;              // holgura entre la caja y la capucha
box_screw_y = [80, 128];    // 4 tubos con tornillos M3 × 80 desde el suelo de la bahía hasta los rebordes de la cubeta
box_screw_x = wall + 3.5;   // centro de los rebordes laterales (6,5)

// Uniones capucha ↔ bandeja delantera (D029)
pin_block = 9; pin_d = 3; pin_len = 4; pin_hole_d = 3.3;
pin_n = 19;     // centro de los pasadores detrás del frontal (y = front_y(z bandeja) + pin_n), tras el canal de las franjas

// Cámara (D025): OV5647 sobre la pantalla
cam_w = 25; cam_h = 24; cam_t = 9;
cam_gap = 4.3;                          // la placa, 4,3 mm por encima del cristal: arriba no cabe más (techo) y la guía de la tapa queda a 2,6 mm de la ventana
cam_lens_d = 8;
cam_hole_dx = 21; cam_hole_dz = 12.5;
// D048: la cámara va GIRADA 180° (conector arriba). En la placa de Pep el objetivo está a la altura de la
// fila de taladros más alejada del conector (así cuadraba en la v0.9, con el conector abajo). Girada, esa fila
// queda abajo, junto al objetivo, y la otra 12,5 mm por encima. La placa no cabe 12,5 mm más arriba (choca
// con el techo), así que el objetivo y la guía de la tapa bajan 9,2 mm respecto a la v0.9.
// La imagen se gira 180° por software.
cam_lens_from_bottom = 2;              // objetivo a 2 mm del borde de abajo (la fila de taladros)
cam_holes_dz = [cam_hole_dz, 0];       // taladros respecto al objetivo: una fila 12,5 mm encima, otra a su altura
cam_standoff = 5;

// ---------------------------------------------------------------------------
// Visualización
// ---------------------------------------------------------------------------
show_shell       = true;
show_screen      = true;
show_electronics = true;
show_audio       = true;
show_chamber_air = false;
section_x        = false;
