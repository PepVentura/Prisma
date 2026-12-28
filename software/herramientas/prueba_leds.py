#!/usr/bin/env python3
"""Prisma — prueba de los LEDs WS2812B por SPI (GPIO10, pin 19 → 74AHCT125 → 330 Ω → DIN).

    python3 prueba_leds.py              # 80 LEDs, recorrido rojo/verde/azul y luego blanco tenue
    python3 prueba_leds.py --leds 12    # solo la barra
    python3 prueba_leds.py --apaga

Necesita el SPI activado (lo hace 01_base.sh) y python3-spidev. El brillo está limitado al 25 %
(y el blanco al 10 %) para no pasar de ≈0,6 A, como pide 10_electronica.md.
"""
import argparse, time
import spidev

VEL = 6_400_000                  # 1 byte de SPI = 1 bit del WS2812 (1,25 µs)
CERO, UNO = 0b11000000, 0b11111000
BRILLO_MAX = 0.25


def trama(colores):
    """colores: lista de (r, g, b) 0..255 → bytes de SPI (orden GRB del WS2812B) + reset."""
    sal = bytearray()
    for r, g, b in colores:
        for v in (g, r, b):
            for i in range(7, -1, -1):
                sal.append(UNO if (v >> i) & 1 else CERO)
    sal += bytes(120)            # >80 µs a nivel bajo: el WS2812 da la trama por terminada
    return sal


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--leds", type=int, default=80)
    ap.add_argument("--brillo", type=float, default=0.15)
    ap.add_argument("--apaga", action="store_true")
    a = ap.parse_args()
    br = min(a.brillo, BRILLO_MAX)
    spi = spidev.SpiDev()
    spi.open(0, 0)
    spi.max_speed_hz = VEL
    spi.mode = 0
    envia = lambda c: spi.xfer3(list(trama(c)))
    n = a.leds
    try:
        if a.apaga:
            envia([(0, 0, 0)] * n)
            return
        print(f"{n} LEDs, brillo {br:.0%}. Ctrl+C para parar.")
        for nombre, col in (("rojo", (255, 0, 0)), ("verde", (0, 255, 0)), ("azul", (0, 0, 255))):
            print(" ", nombre, "recorriendo la tira…")
            c = tuple(int(v * br) for v in col)
            for i in range(n):
                envia([c if j <= i else (0, 0, 0) for j in range(n)])
                time.sleep(0.02)
        b = int(255 * min(br, 0.10))
        print("  blanco tenue en todos (si el final de la tira amarillea, falta inyectar 5 V)")
        envia([(b, b, b)] * n)
        time.sleep(5)
    except KeyboardInterrupt:
        pass
    finally:
        envia([(0, 0, 0)] * n)
        spi.close()


if __name__ == "__main__":
    main()
