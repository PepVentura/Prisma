// Prisma — CAPUCHA v0.3 (pieza 3 de la carcasa) — diseño del boceto original (D031)
//
// Todo lo que queda por encima de la cubeta (z > 108 mm): frontal inclinado con la franja
// LED, la pantalla y la cámara; laterales lisos con aristas redondeadas; trasera con
// perforado de ventilación, conector DC y botón de encendido; techo con micrófonos,
// botones de volumen e interruptor de silencio.
//
// Franjas de luz (D033): ranura de 4 mm en los cantos del frontal + canal detrás para la tira
// WS2812B, con salida de cables a la bahía por arriba; el inserto "franja_sup" entra por abajo.
//
// Material: PLA negro mate (D027). Impresión: BOCA ABAJO, con el techo sobre la cama.
// Medidas: 205 × 150 × 154 mm (cabe en la Kobra X).
//
// Piezas en este archivo (variable `pieza`):
//   "capucha", "capucha_impresion" (ya girada, de una pieza),
//   "frente", "frente_impresion", "cuerpo", "cuerpo_impresion" (capucha en dos piezas, D044),
//   "difusor", "corredera",
//   "capuchon" (botón de 8 mm), "deslizador" (mando del silencio), "placa_botones",
//   "franja_sup" (inserto transparente de las franjas, imprimir 2), "montaje"

use <prisma_volumetrica_v0_5.scad>;
include <parametros.scad>;
$fn = 40;

pieza = "capucha";

// ---------------------------------------------------------------------------
// Parámetros
// ---------------------------------------------------------------------------
split_z = chamber_low_top;     // 108

// Perforado trasero (ventilación de la bahía)
perf_d = 3.5; perf_pitch = 5.5;
perf_zone = [22, outer_w - 22, bay_floor_z + 6, dc_z - 9];   // x0, x1, z0, z1

// Pantalla
win_margin = 0.5; win_chamfer = 1.5;
boss_d = 6; pilot_d = 2.2; pilot_depth = 6;          // M2.5 × 6 autorroscantes
// Cámara y tapa deslizante (D026)
cam_boss_d = 4.5; cam_pilot_d = 1.6;
lens_membrane = 0.3;                                 // capa de sacrificio en el agujero del objetivo
track_h = 12; track_d = 1.6; dovetail = 0.6; slider_l = 16; travel = 14; clear = 0.25; grip_h = 1.0;
// Retención (v0.2 de la prueba): un resalte en rampa y dos muescas en V separadas el recorrido; tope de un solo sentido al final
detent = 0.35; det_l = 2; det_w = 4; notch_d = 0.45; notch_x = [1.2, 1.2 + travel]; stop_h = 0.5;
// Franja LED
led_slot_w = 142; led_slot_h = 3;
diff_flange = 3; diff_flange_t = 1.2;
// Micrófonos
mic_hole_d = 1.2; mic_cluster_r = 3; mic_rail_w = 3;
// Botones (D032)
cap_hole = btn_cap_d + 0.4; cap_flange = 11; cap_flange_t = 1.2;
// Holgura de los mandos impresos: se reducen ellos y no los huecos de la capucha (ya impresa).
// v0.3: 0,2 mm por lado rozaba; ahora 0,5 mm por lado.
mando_menos = 0.6;
mando_agujero = 1.9;                                 // agujero del mando para la palanca del SS12D00 (prueba: 3 muescas)
mando_ancho = 2.8;                                   // ancho de la columna del mando en la ranura de 3,4 (prueba)
cap_proud = 0.8;                                     // asoma 0,8 mm: holgura 0,1 + recorrido 0,4 + margen
cap_play = 0.1;                                      // holgura capuchón–pulsador en reposo
// Pulsador táctil 12 × 12 (medido): cuerpo 11 × 11 × 2,6, botón Ø6, 6 mm en total, recorrido 0,4
sw_body = 11; sw_body_h = 2.6; switch_h = 6; sw_travel = 0.4; sw_leg = 1.2;
sw_pocket_d = 1;                                     // el pulsador se encaja 1 mm en la placa
mute_slot = [mute_knob[0] + 0.4, mute_knob[1] + mute_travel + 0.4];
btn_plate = [18, mute_y - btn_y[0] + 20.5, 2];       // placa bajo el techo
btn_plate_z = outer_h - wall - cap_flange_t - cap_play - switch_h + sw_pocket_d - btn_plate[2];
// Uniones (D029)
rear_screw_x = [40, outer_w - 40]; rear_screw_z = 150; rear_screw_d = 3.4; rear_csk_d = 6.5;
pin_z = split_z + wall_int;                          // cara superior de la bandeja

// ---------------------------------------------------------------------------
// Geometría derivada
// ---------------------------------------------------------------------------
fa = front_angle;
screen_x0 = (outer_w - screen_w) / 2 - screen_x_shift;
cam_s0 = glass_z0 + glass_h + cam_gap;
cam_x = outer_w / 2 - screen_x0;
cam_lz = cam_s0 + cam_lens_from_bottom;
// screen_holes: en parametros.scad (posición medida respecto al cristal, D043)
cam_holes = [for (dx = [-cam_hole_dx / 2, cam_hole_dx / 2], dz = cam_holes_dz) [cam_x + dx, cam_lz + dz]];
mic_cx = [outer_w / 2 - mic_spacing / 2, outer_w / 2 + mic_spacing / 2];
mic_cy = mic_y + mic_d / 2;
pin_y = pin_z * tan(fa) + pin_n;

module on_front_() rotate([-fa, 0, 0]) children();
// marco local de la pantalla (cara interior del frontal, borde inferior de las pestañas)
module on_screen() on_front_() translate([screen_x0, wall, screen_s0]) children();

// ---------------------------------------------------------------------------
module upper() translate([-1, -1, split_z]) cube([outer_w + 2, outer_d + 2, outer_h]);
module shell_upper() intersection() { component("shell"); upper(); }

module rear_perforation() {
    for (row = [0 : floor((perf_zone[3] - perf_zone[2]) / perf_pitch)])
        for (x = [perf_zone[0] + (row % 2) * perf_pitch / 2 : perf_pitch : perf_zone[1]])
            translate([x, outer_d - wall - 1, perf_zone[2] + row * perf_pitch]) rotate([-90, 0, 0]) cylinder(d = perf_d, h = wall + 2, $fn = 16);
}

module screen_boss(x, z, d, len, pilot, pdepth) {
    difference() {
        hull() {
            translate([x, -0.5, z]) rotate([-90, 0, 0]) cylinder(d = d, h = len + 0.5);
            translate([x - d / 2, -0.5, z + len]) cube([d, 0.5, 0.01]);
        }
        translate([x, len - pdepth, z]) rotate([-90, 0, 0]) cylinder(d = pilot, h = pdepth + 0.1);
    }
}

module screen_window() {
    on_screen() hull() {
        translate([screen_active_x0 - win_margin, -0.01, screen_active_z0 - win_margin])
            cube([screen_active_w + 2 * win_margin, 0.02, screen_active_h + 2 * win_margin]);
        translate([screen_active_x0 - win_margin - win_chamfer, -wall - 0.5, screen_active_z0 - win_margin - win_chamfer])
            cube([screen_active_w + 2 * (win_margin + win_chamfer), 0.02, screen_active_h + 2 * (win_margin + win_chamfer)]);
    }
    on_screen() translate([screen_active_x0 - win_margin, -0.5, screen_active_z0 - win_margin])
        cube([screen_active_w + 2 * win_margin, 1, screen_active_h + 2 * win_margin]);
}

// Guía de la tapa de la cámara (cara exterior), con zona de entrada a la derecha
guide_x0 = cam_x - slider_l / 2 - 1;
guide_len = slider_l + travel + 2;
module guide() {
    translate([guide_x0, 0, cam_lz]) rotate([90, 0, 90]) linear_extrude(guide_len)
        polygon([[-wall - 0.01, -track_h / 2], [-wall - 0.01, track_h / 2],
                 [-wall + track_d, track_h / 2 + dovetail], [-wall + track_d, -track_h / 2 - dovetail]]);
    translate([guide_x0 + guide_len - 0.01, -wall - 0.01, cam_lz - track_h / 2 - dovetail])
        cube([slider_l + 1, track_d + 0.01, track_h + 2 * dovetail]);
}
// Resalte en rampa (cerrada: muesca derecha; abierta: muesca izquierda) y tope de fin de guía.
// Sobresalen del fondo de la guía (y = -wall + track_d) hacia fuera (-y).
module guide_detents() {
    translate([cam_x - slider_l / 2 + notch_x[1], -wall + track_d + 0.01, cam_lz - det_w / 2]) linear_extrude(det_w)
        polygon([[-det_l / 2, 0], [det_l / 2, 0], [0, -detent - 0.01]]);
    translate([cam_x - slider_l / 2 + slider_l + travel + 0.3, -wall + track_d + 0.01, cam_lz - det_w / 2]) linear_extrude(det_w)
        polygon([[0, 0], [2.5, 0], [0, -stop_h - 0.01]]);
}

module led_slot() on_front_() translate([(outer_w - led_slot_w) / 2, -1, led_s]) cube([led_slot_w, wall + 2, led_slot_h]);

module mic_holes() for (cx = mic_cx) {
    translate([cx, mic_cy, outer_h - wall - 1]) cylinder(d = mic_hole_d, h = wall + 2, $fn = 12);
    for (a = [0 : 60 : 300]) translate([cx + mic_cluster_r * cos(a), mic_cy + mic_cluster_r * sin(a), outer_h - wall - 1])
        cylinder(d = mic_hole_d, h = wall + 2, $fn = 12);
}
module mic_rails() {
    z0 = outer_h - wall - mic_rail_gap - 1.5;
    for (s = [-1, 1]) {
        y = s < 0 ? mic_y - mic_rail_w : mic_y + mic_d;
        lip_y = s < 0 ? mic_y - mic_rail_w : mic_y + mic_d - 2;
        translate([(outer_w - mic_w) / 2 - 2, y, z0]) cube([mic_w + 2, mic_rail_w, mic_rail_gap + 1.5 + 0.01]);
        translate([(outer_w - mic_w) / 2 - 2, lip_y, z0]) cube([mic_w + 2, mic_rail_w + 2, 1.5]);
    }
    translate([(outer_w + mic_w) / 2 + 0.5, mic_y - mic_rail_w, z0]) cube([2, mic_d + 2 * mic_rail_w, mic_rail_gap + 1.5 + 0.01]);
}

// Botones del techo: agujeros de los capuchones, ranura del deslizador y 2 resaltes para la placa
module top_button_holes() {
    for (y = btn_y) translate([btn_x, y, outer_h - wall - 1]) cylinder(d = cap_hole, h = wall + 2);
    translate([btn_x - mute_slot[0] / 2, mute_y - mute_slot[1] / 2, outer_h - wall - 1]) cube([mute_slot[0], mute_slot[1], wall + 2]);
    // punto para pintar (o rellenar con filamento rojo): visible con el micro silenciado
    translate([btn_x - 5.5, mute_y + mute_slot[1] / 2 - 1.5, outer_h - 0.6]) cylinder(d = 2, h = 1);
}
// tornillos de la placa: entre los dos pulsadores de volumen y detrás del interruptor
btn_plate_holes = [[btn_x, (btn_y[0] + btn_y[1]) / 2], [btn_x, mute_y + 8.5]];   // el trasero, fuera del recorrido del mando
// SS12D00 sobre un alza: la punta de la palanca entra 2 mm en el mando, cuya base queda 1 mm bajo el techo
slide_base_t = 1;
ss_base_z = outer_h - wall - slide_base_t + 2 - ss_lever[2] - ss_body[2];
ss_seat = 0.5;                                       // asiento del cuerpo en lo alto del alza
ss_riser_h = ss_base_z + ss_seat - (btn_plate_z + btn_plate[2]);
module top_button_bosses() for (p = btn_plate_holes) translate([p[0], p[1], btn_plate_z + btn_plate[2]])
    difference() { cylinder(d = 5, h = outer_h - wall - btn_plate_z - btn_plate[2] + 0.01); translate([0, 0, -0.01]) cylinder(d = 2.2, h = 6); }

// Botón de encendido trasero: agujero del capuchón y 2 resaltes para un pulsador en placa
module power_hole() translate([power_btn_x, outer_d - wall - 1, power_btn_z]) rotate([-90, 0, 0]) cylinder(d = cap_hole, h = wall + 2);
// los resaltes quedan a ±10,5 mm, fuera del pulsador de 11 mm y sus patillas; la placa apoya en su extremo
module power_bosses() for (dx = [-10.5, 10.5]) translate([power_btn_x + dx, outer_d - wall + 0.01, power_btn_z])
    rotate([90, 0, 0]) difference() { cylinder(d = 5, h = switch_h + cap_flange_t + cap_play); translate([0, 0, 1]) cylinder(d = 2.2, h = 10); }

// Placa del pulsador de encendido: 2 mm, con un marco de 1 mm que centra el pulsador de 12 × 12 sin rebajar la
// placa (los resaltes ya miden switch_h + cap_flange_t + cap_play). El marco se abre a los lados para las patillas
// y deja las esquinas, que centran el pulsador en los dos sentidos.
pwr_plate = [28, 16, 2]; pwr_frame_h = 1; pwr_frame_t = 1.2;
module placa_encendido() difference() {
    union() {
        translate([-pwr_plate[0] / 2, -pwr_plate[1] / 2, 0]) cube(pwr_plate);
        translate([0, 0, pwr_plate[2] - 0.01]) difference() {
            translate([-sw_body / 2 - 0.1 - pwr_frame_t, -sw_body / 2 - 0.1 - pwr_frame_t, 0])
                cube([sw_body + 0.2 + 2 * pwr_frame_t, sw_body + 0.2 + 2 * pwr_frame_t, pwr_frame_h]);
            translate([-sw_body / 2 - 0.1, -sw_body / 2 - 0.1, -1]) cube([sw_body + 0.2, sw_body + 0.2, pwr_frame_h + 2]);
            // huecos de las patillas (a los lados) y salida de cables (abajo)
            for (sx = [-1, 1]) translate([sx * (sw_body / 2 + 0.6) - 1.5, -4.5, -1]) cube([3, 9, pwr_frame_h + 2]);   // patillas a ±2,5 mm
        }
    }
    for (dx = [-10.5, 10.5]) translate([dx, 0, -1]) cylinder(d = 2.4, h = pwr_plate[2] + 2);
}
// Colocada en la capucha: la cara del marco mira a la pared trasera, apoyada en los resaltes
module placa_encendido_montada() translate([power_btn_x, outer_d - wall - (switch_h + cap_flange_t + cap_play) - pwr_plate[2], power_btn_z])
    rotate([90, 0, 0]) mirror([0, 0, 1]) placa_encendido();

// Salida HDMI al televisor (D045): hueco keystone en el lateral izquierdo, con la pared rebajada a ks_t por dentro
module hdmi_hole() {
    translate([-1, hdmi_y - ks_w / 2, hdmi_z - ks_h / 2]) cube([wall + 2, ks_w, ks_h]);
    translate([ks_t, hdmi_y - ks_pocket[0] / 2, hdmi_z - ks_pocket[1] / 2]) cube([wall - ks_t + 0.5, ks_pocket[0], ks_pocket[1]]);
}
// Prueba del keystone: un trozo de pared con el mismo hueco y rebaje (≈ 5 min de impresión)
// v0.2: tres huecos con holgura creciente (+0,4 / +0,8 / +1,2 mm sobre ks_w × ks_h), marcados con 1, 2 y 3
// muescas en el borde. El que entre con un clic y no baile da el valor de ks_extra.
ks_test_extra = [0.4, 0.8, 1.2];
module prueba_keystone() {
    pitch = ks_pocket[0] + 4;
    difference() {
        cube([3 * pitch + 4, ks_pocket[1] + 10, wall]);
        for (i = [0 : 2]) {
            x0 = 4 + i * pitch; e = ks_test_extra[i];
            translate([x0, 5, ks_t]) cube([ks_pocket[0], ks_pocket[1], wall]);
            translate([x0 + (ks_pocket[0] - ks_w - e) / 2, 5 + (ks_pocket[1] - ks_h - e) / 2, -1]) cube([ks_w + e, ks_h + e, wall + 2]);
            for (j = [0 : i]) translate([x0 + ks_pocket[0] / 2 - 3 + j * 3, -0.01, -1]) cube([1.2, 1.5, wall + 2]);
        }
    }
}

module rear_screws() for (x = rear_screw_x) {
    translate([x, outer_d - wall - 1, rear_screw_z]) rotate([-90, 0, 0]) cylinder(d = rear_screw_d, h = wall + 2);
    translate([x, outer_d - 1.8, rear_screw_z]) rotate([-90, 0, 0]) cylinder(d1 = rear_screw_d, d2 = rear_csk_d, h = 1.81);
}
module front_pin_blocks() for (x = [wall, outer_w - wall - pin_block]) {
    translate([x, pin_y - pin_block / 2, pin_z]) cube([pin_block, pin_block, 12]);
    translate([x + pin_block / 2, pin_y, pin_z - pin_len]) cylinder(d = pin_d, h = pin_len + 0.01);
}

// ---------------------------------------------------------------------------
module capucha() {
    difference() {
        union() {
            shell_upper();
            on_screen() {
                for (h = screen_holes) screen_boss(h[0], h[1], boss_d, screen_t, pilot_d, pilot_depth);
                for (h = cam_holes) screen_boss(h[0], h[1], cam_boss_d, cam_standoff, cam_pilot_d, 5);
            }
            intersection() { union() { mic_rails(); front_pin_blocks(); top_button_bosses(); power_bosses(); } component("body_inner"); }
            // canal de la franja: empieza sobre la bandeja, que lo cierra entre z 108 y 113
            intersection() { component("edge_channel"); translate([-1, -1, pin_z]) cube([outer_w + 2, outer_d + 2, outer_h]); }
            for (x = [wall, outer_w - wall - pin_block])
                translate([x + pin_block / 2, pin_y, pin_z - pin_len]) cylinder(d = pin_d, h = pin_len + 0.01);
        }
        rear_perforation();
        screen_window();
        // agujero del objetivo con una membrana de 0,3 mm en el fondo de la guía: el frente se imprime boca abajo y
        // el fondo de la guía es un puente; sin membrana el puente acababa en el borde del agujero y se descolgaba.
        // La membrana se quita después con una cuchilla o una broca de 8 mm girada a mano.
        on_screen() { translate([cam_x, 1, cam_lz]) rotate([90, 0, 0]) cylinder(d = cam_lens_d, h = 1 + wall - track_d - lens_membrane); guide(); }
        led_slot();
        component("edge_void");
        component("edge_slot");
        component("edge_exit");
        mic_holes();
        top_button_holes();
        power_hole();
        hdmi_hole();
        rear_screws();
        translate([dc_x, outer_d - wall - 1, dc_z]) rotate([-90, 0, 0]) cylinder(d = dc_d, h = wall + 2);
    }
    on_screen() guide_detents();
}

// ---------------------------------------------------------------------------
// Capucha en dos piezas (D044): FRENTE (todo lo que está a menos de cut_n del frontal: pantalla,
// cámara, franja LED, franjas de los cantos, pasadores) y CUERPO (techo, laterales y trasera).
// El frente se imprime plano, con la cara vista sobre la cama; el cuerpo, boca abajo. Ninguno
// necesita soportes. Se unen con un labio que entra por dentro del cuerpo (laterales y techo) y
// 3 tornillos M3 × 10 de cabeza Allen en el techo, del cuerpo a insertos M3 × 5 del frente (se
// atornillan desde dentro). Abajo, el frente queda sujeto por sus 2 pasadores en la bandeja.
// En los laterales no caben tacos: detrás están la caja de la cámara acústica (hasta z 187) y, a
// la derecha, los conectores de la pantalla.
// ---------------------------------------------------------------------------
cut_n = 22;                 // junta: plano paralelo al frontal a 22 mm de su cara exterior
lip_h = 4; lip_t = 1.4; lip_clr = 0.2;
blk = 9;                    // lado de los tacos de unión
blk_front = 11.6;           // los tacos del frente bajan hasta apoyarse en el canal de las franjas (n = 10,4)
blk_back = 8;
ins_d = 4.0; ins_l = 5.5;   // inserto M3 × 5
scr_d = 3.3; cb_d = 6.2; cb_l = 3;
function s_at(z, n) = (z + n * sin(fa)) / cos(fa);
roof_x = [30, 70, 160];     // fuera de la cámara (x 90–115) y de los botones (x ≈ 179)
roof_s = s_at(outer_h - wall, cut_n);

// Taco en coordenadas del frontal: x0..x0+w, n0..n1, s0..s1
module taco(x0, w, n0, n1, s0, s1) on_front_() translate([x0, n0, s0]) cube([w, n1 - n0, s1 - s0]);
module tacos(lado) {   // lado: "frente" o "cuerpo"
    n0 = lado == "frente" ? cut_n - blk_front : cut_n;
    n1 = lado == "frente" ? cut_n : cut_n + blk_back;
    intersection() {
        union() {
            for (x = roof_x) {
                if (lado == "frente") hull() {   // cartabón a 45° hacia la cara vista (el frente se imprime boca abajo)
                    taco(x - blk / 2, blk, n0, n1, roof_s - blk - 2, roof_s + 20);
                    taco(x - blk / 2, blk, n0 - blk, n0 - blk + 0.1, roof_s - 2, roof_s + 20);
                } else taco(x - blk / 2, blk, n0, n1, roof_s - blk - 2, roof_s + 20);
            }
        }
        body(1);
    }
}
module tacos_agujeros(lado) {
    pts = [for (x = roof_x) [x, roof_s - blk / 2 - 2]];
    for (p = pts) on_front_() translate([p[0], 0, p[1]]) rotate([-90, 0, 0]) {
        if (lado == "frente") translate([0, 0, cut_n - ins_l]) cylinder(d = ins_d, h = ins_l + 0.01);
        else {
            translate([0, 0, cut_n - 0.01]) cylinder(d = scr_d, h = blk_back + 0.02);
            translate([0, 0, cut_n + blk_back - cb_l]) cylinder(d = cb_d, h = cb_l + 0.02);
        }
    }
}
// Región del frente: delante del plano de la junta, más los bloques de los pasadores (que la cruzan)
module region_frente() {
    difference() { translate([-10, -10, split_z - 1]) cube([outer_w + 20, outer_d + 20, outer_h]); behind(cut_n); }
    for (x = [wall + 0.01, outer_w - wall - pin_block - 0.5])
        translate([x, pin_y - pin_block / 2 - 0.3, pin_z - pin_len - 1]) cube([pin_block + 0.49, pin_block + 0.6, 12 + pin_len + 1.5]);
}
// Labio del frente: anillo por dentro de las paredes del cuerpo, del plano de la junta hacia atrás
module labio() difference() {
    intersection() {
        union() {
            // la parte que entra en el cuerpo, con holgura
            intersection() { difference() { body(wall + lip_clr); body(wall + lip_clr + lip_t); } behind(cut_n - 0.01); }
            // y su raíz, metida en la pared del frente para que quede unida
            intersection() { difference() { body(wall - 0.8); body(wall + lip_clr + lip_t); }
                             behind(cut_n - 1.2); difference() { translate([-1, -1, 0]) cube([outer_w + 2, outer_d + 2, outer_h + 1]); behind(cut_n); } }
        }
        difference() { translate([-1, -1, pin_z]) cube([outer_w + 2, outer_d + 2, outer_h]); behind(cut_n + lip_h); }
    }
    // sin labio donde el cuerpo tiene tacos o los resaltes de la placa de botones
    minkowski() { tacos("cuerpo"); cube(0.6, center = true); }
    translate([btn_x - 15, -1, outer_h - 25]) cube([30, outer_d, 30]);
}
module capucha_union() difference() {
    union() { capucha(); tacos("frente"); tacos("cuerpo"); }
    tacos_agujeros("frente"); tacos_agujeros("cuerpo");
}
module frente() { intersection() { capucha_union(); region_frente(); } labio(); }
module cuerpo() difference() { capucha_union(); region_frente(); }

// ---------------------------------------------------------------------------
// Piezas pequeñas
// ---------------------------------------------------------------------------
module difusor() {   // transparente (D033): rellena la ranura; la pestaña se pega por dentro
    c = 2 * edge_ins_clear;   // misma holgura por lado que las franjas
    cube([led_slot_w - c, led_slot_h - c, wall]);
    translate([-diff_flange, -diff_flange, wall]) cube([led_slot_w - c + 2 * diff_flange, led_slot_h - c + 2 * diff_flange, diff_flange_t]);
}
module corredera() {
    w = track_h - 2 * clear; d = track_d - clear;
    difference() {
        union() {
            rotate([90, 0, 90]) linear_extrude(slider_l) polygon([[-w / 2 - dovetail, 0], [w / 2 + dovetail, 0], [w / 2, d], [-w / 2, d]]);
            translate([slider_l / 2 - 2, -3, d - 0.05]) cube([4, 6, grip_h + 0.05]);
        }
        for (x = notch_x) translate([x, w / 2 + dovetail + 1, -0.01]) rotate([90, 0, 0])
            linear_extrude(w + 2 * dovetail + 2) polygon([[-det_l / 2 - 0.3, 0], [det_l / 2 + 0.3, 0], [0, notch_d]]);
        for (x = [0, slider_l]) translate([x, 0, 0]) rotate([0, 45, 0]) cube([0.9, w + 4, 0.9], center = true);
    }
}
// Capuchón de 8 mm: asoma 0,5 mm; pestaña interior que lo retiene; símbolo grabado (0 = −, 1 = +, 2 = liso)
module capuchon(symbol = 0) {
    h = cap_flange_t + wall + cap_proud;
    difference() {
        union() { cylinder(d = btn_cap_d - mando_menos, h = h); cylinder(d = cap_flange, h = cap_flange_t); }
        translate([0, 0, h - 0.5]) {
            if (symbol <= 1) translate([-2.5, -0.5, 0]) cube([5, 1, 1]);
            if (symbol == 1) translate([-0.5, -2.5, 0]) cube([1, 5, 1]);
        }
    }
}
// Mando del interruptor deslizante: encaja en la palanca del SS12D00 (1 × 1 mm, agujero 1,3 × 1,3)
module deslizador(agujero = mando_agujero, ancho = mando_ancho, marcas = 0) difference() {
    union() { translate([-ancho / 2, -(mute_knob[1] - mando_menos) / 2, 0])
                  cube([ancho, mute_knob[1] - mando_menos, slide_base_t + wall + cap_proud]);
              translate([-4, -mute_knob[1] / 2 - 1.5, 0]) cube([8, mute_knob[1] + 3, slide_base_t]); }
    // muescas de identificación en el borde de la base (pieza de prueba)
    for (j = [0 : marcas - 1]) if (marcas > 0) translate([-3.5 + j * 1.6, -mute_knob[1] / 2 - 1.51, -0.01]) cube([0.8, 0.8, slide_base_t + 0.02]);
    // palanca de 1,1 × 1,1 (medida): agujero de 1,6 (los agujeros pequeños salen más cerrados al imprimir)
    // y chaflán en la boca, que va contra la cama y se cierra con la primera capa
    translate([-agujero / 2, -agujero / 2, -0.01]) cube([agujero, agujero, 2.5]);
    translate([0, 0, -0.01]) rotate([0, 0, 45]) cylinder(d1 = agujero * 1.414 + 1.2, d2 = agujero * 1.414, h = 0.6, $fn = 4);
}
// Prueba del mando: tres mandos con agujero de 1,5 / 1,7 / 1,9 mm (1, 2 y 3 muescas) y la columna
// algo más ancha (2,8 mm en vez de 2,4) para que las paredes del agujero no sean de una sola línea
prueba_mando_agujeros = [1.5, 1.7, 1.9];
module prueba_mando() for (i = [0 : 2]) translate([i * 11, 0, 0]) deslizador(prueba_mando_agujeros[i], 2.8, i + 1);
// Placa de botones (va bajo el techo con 2 tornillos M2): 2 pulsadores de 12 × 12 y el SS12D00 sobre un alza
module placa_botones() difference() {
    union() {
        translate([-btn_plate[0] / 2, -9, 0]) cube([btn_plate[0], btn_plate[1], btn_plate[2]]);
        translate([-2.75, mute_y - btn_y[0] - 5.5, btn_plate[2] - 0.01]) cube([5.5, 11, ss_riser_h + 0.01]);
    }
    for (p = btn_plate_holes) translate([p[0] - btn_x, p[1] - btn_y[0], -1]) cylinder(d = 2.4, h = 5);
    for (y = btn_y) {
        // alojamiento del pulsador, con sitio para las patillas a los lados
        translate([-sw_body / 2 - sw_leg - 0.1, y - btn_y[0] - sw_body / 2 - 0.1, btn_plate[2] - sw_pocket_d])
            cube([sw_body + 2 * sw_leg + 0.2, sw_body + 0.2, sw_pocket_d + 1]);
        // salida de los cables por el lado derecho
        translate([sw_body / 2, y - btn_y[0] - 2, btn_plate[2] - sw_pocket_d]) cube([btn_plate[0], 4, sw_pocket_d + 1]);
    }
    // asiento del SS12D00 en lo alto del alza y ranura pasante para sus 3 patillas
    translate([-ss_body[0] / 2 - 0.15, mute_y - btn_y[0] - ss_body[1] / 2 - 0.15, btn_plate[2] + ss_riser_h - ss_seat])
        cube([ss_body[0] + 0.3, ss_body[1] + 0.3, 1]);
    translate([-0.7, mute_y - btn_y[0] - 3.5, -1]) cube([1.4, 7, btn_plate[2] + ss_riser_h + 2]);
}

if (pieza == "capucha") capucha();
if (pieza == "capucha_impresion") translate([0, 0, outer_h]) rotate([180, 0, 0]) capucha();
if (pieza == "frente") frente();
if (pieza == "cuerpo") cuerpo();
// frente tumbado con la cara vista sobre la cama: (x, n, s) → (x, −s, n)
if (pieza == "frente_impresion") rotate([90, 0, 0]) rotate([fa, 0, 0]) frente();
// Prueba de la cámara: el trozo del frente alrededor del objetivo, con la guía de la tapa y los 4 resaltes
module region_prueba_camara() on_screen() translate([cam_x - 22, -wall - 1, cam_lz - 16]) cube([44, wall + 1 + cam_standoff + 0.5, 36]);
if (pieza == "prueba_camara") rotate([90, 0, 0]) rotate([fa, 0, 0]) intersection() { frente(); region_prueba_camara(); }
if (pieza == "cuerpo_impresion") translate([0, 0, outer_h]) rotate([180, 0, 0]) cuerpo();
if (pieza == "difusor") difusor();
if (pieza == "prueba_keystone") prueba_keystone();
if (pieza == "corredera") corredera();
if (pieza == "capuchon") { capuchon(0); translate([14, 0, 0]) capuchon(1); translate([28, 0, 0]) capuchon(2); }
if (pieza == "deslizador") deslizador();
if (pieza == "prueba_mando") prueba_mando();
if (pieza == "placa_botones") placa_botones();
if (pieza == "placa_encendido") placa_encendido();
if (pieza == "comprueba_encendido") intersection() { cuerpo(); placa_encendido_montada(); }
if (pieza == "ver_encendido") { cuerpo(); placa_encendido_montada(); }
// Inserto transparente superior (imprimir 2), tumbado con la cara vista sobre la cama
if (pieza == "franja_sup") for (i = [0, 1]) translate([edge_strip_s0 - split_z / cos(fa), i * 10, 0])
    multmatrix([[0, 0, 1, -edge_strip_s0], [1, 0, 0, -edge_strip_xc], [0, 1, 0, 0]]) rotate([fa, 0, 0])
        intersection() { component("edge_inserts"); translate([-1, -50, split_z]) cube([outer_w / 2, outer_d + 100, outer_h]); }
if (pieza == "montaje") {
    color([0.12, 0.12, 0.13]) capucha();
    component("screen"); component("camera"); component("mics"); component("led_bar");
    color([0.85, 0.95, 1, 0.6]) intersection() { component("edge_inserts"); upper(); }
}
