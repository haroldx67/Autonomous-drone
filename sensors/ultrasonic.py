"""
Détection d'obstacle par ultrason HC-SR04 sur Raspberry Pi 5.
Port du code Arduino/Particle : même principe (impulsion TRIG, durée de
l'écho ECHO, distance = durée / 58) avec les mêmes délais maximum.

Installation : rien à installer sur Raspberry Pi OS (gpiozero est inclus).
Lancement    : python3 ultrason_obstacle_rpi.py   (Ctrl+C pour arrêter)
"""

import time

from gpiozero import DigitalInputDevice, DigitalOutputDevice

# Broches en numérotation BCM (GPIO), pas le numéro physique de la carte
TRIG_PIN = 6
ECHO_PIN = 5     # ATTENTION : pont diviseur obligatoire (ECHO sort en 5 V)

MAX_DIST_US = 23200          # ~400 cm, comme dans ton code
ATTENTE_ECHO_US = 30000      # délai max avant le début de l'écho
SEUIL_OBSTACLE_CM = 100.0    # en dessous : obstacle

trig = DigitalOutputDevice(TRIG_PIN, initial_value=False)
echo = DigitalInputDevice(ECHO_PIN)


def check_dist():
    """Retourne la distance en cm, ou None si pas de mesure valide."""
    # Impulsion de 10 µs sur TRIG
    trig.on()
    time.sleep(0.00001)
    trig.off()

    # Attente du début de l'écho
    debut = time.perf_counter()
    while not echo.value:
        if (time.perf_counter() - debut) * 1e6 > ATTENTE_ECHO_US:
            return None

    # Mesure de la durée de l'écho
    t1 = time.perf_counter()
    while echo.value:
        if (time.perf_counter() - t1) * 1e6 > MAX_DIST_US:
            return None
    t2 = time.perf_counter()

    pulse_width_us = (t2 - t1) * 1e6
    return pulse_width_us / 58.0


def main():
    try:
        while True:
            cm = check_dist()
            if cm is None:
                print("Aucun obstacle (hors portée)")
            elif cm < SEUIL_OBSTACLE_CM:
                print(f"OBSTACLE à {cm:.1f} cm")
            else:
                print(f"Voie libre : {cm:.1f} cm")
            time.sleep(0.06)   # 60 ms entre deux mesures
    except KeyboardInterrupt:
        pass
    finally:
        trig.close()
        echo.close()


if __name__ == "__main__":
    main()
