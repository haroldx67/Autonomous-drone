"""
Obstacle detection with an HC-SR04 ultrasonic sensor on a Raspberry Pi 5.
Python port of the Arduino/Particle code: same principle (TRIG pulse,
ECHO duration, distance = duration / 58) with the same timeouts.

Install : nothing to install on Raspberry Pi OS (gpiozero is included).
Run     : python3 ultrasonic_obstacle_rpi.py   (Ctrl+C to stop)
"""

import time

from gpiozero import DigitalInputDevice, DigitalOutputDevice

# Pins use BCM (GPIO) numbering, not the physical pin number on the board
TRIG_PIN = 6
ECHO_PIN = 5     # WARNING: voltage divider required (ECHO outputs 5 V)

MAX_DIST_US = 23200          # ~400 cm, same as the original code
ECHO_WAIT_US = 30000         # max wait before the echo starts
OBSTACLE_THRESHOLD_CM = 100.0    # below this distance: obstacle

trig = DigitalOutputDevice(TRIG_PIN, initial_value=False)
echo = DigitalInputDevice(ECHO_PIN)


def check_dist():
    """Return the distance in cm, or None if there is no valid reading."""
    # 10 µs pulse on TRIG
    trig.on()
    time.sleep(0.00001)
    trig.off()

    # Wait for the echo to start
    start = time.perf_counter()
    while not echo.value:
        if (time.perf_counter() - start) * 1e6 > ECHO_WAIT_US:
            return None

    # Measure how long the echo lasts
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
                print("No obstacle (out of range)")
            elif cm < OBSTACLE_THRESHOLD_CM:
                print(f"OBSTACLE at {cm:.1f} cm")
            else:
                print(f"Clear path: {cm:.1f} cm")
            time.sleep(0.06)   # 60 ms between two measurements
    except KeyboardInterrupt:
        pass
    finally:
        trig.close()
        echo.close()


if __name__ == "__main__":
    main()
