from imu import IMU
from calibrate_accel import collect_readings
from math import sqrt
import time

BIAS = [0.9160838044, -0.2407489479, -0.7315291636]
SCALE = [1.0021810160, 0.9959352905, 0.9791420746]

imu = IMU()

positions = [
    "Board facing up",
    "Connector row at bottom",
    "Connector row on left"
]

for position in positions:
    input(f"\nPlace IMU: {position}. Press Enter.")
    time.sleep(2)

    raw = collect_readings(imu, samples=200)

    corrected = tuple(
        (a - b) * s
        for a, b, s in zip(raw, BIAS, SCALE)
    )

    magnitude = sqrt(sum(a**2 for a in corrected))

    print("Raw:", raw)
    print("Corrected:", corrected)
    print("Magnitude:", magnitude)
