from imu import IMU
from statistics import mean, stdev
from pathlib import Path
from math import sqrt
import time
import json


G = 9.80665

POSITIONS = {
    "-z": "Board facing up",
    "+z": "Board facing down",
    "-x": "Connector row at top",
    "+x": "Connector row at bottom",
    "+y": "Connector row on left",
    "-y": "Connector row on right"
}


def collect_readings(imu, samples=500):
    accel = []
    gyro = []

    for _ in range(samples):
        accel.append(imu.read_accel())
        gyro.append(imu.read_gyro())
        time.sleep(0.01)

    accel_std = tuple(stdev(a) for a in zip(*accel))
    gyro_std = tuple(stdev(a) for a in zip(*gyro))

    print("Accelerometer std:", accel_std)
    print("Gyroscope std:", gyro_std)

    if max(accel_std) > 0.25 or max(gyro_std) > 0.35:
        raise RuntimeError("Movement detected. Try again.")

    return tuple(mean(a) for a in zip(*accel))


def check_orientation(readings, position):
    axis = "xyz".index(position[1])
    sign = 1 if position[0] == "+" else -1

    if not 7.5 <= sign * readings[axis] <= 12.0:
        raise RuntimeError("Incorrect orientation. Try again.")

    for i in range(3):
        if i != axis and abs(readings[i]) > 2.0:
            raise RuntimeError("IMU is too tilted. Try again.")


def collect_position(imu, position, samples=500):
    while True:
        input(f"\nPlace IMU: {POSITIONS[position]}. Press Enter.")
        time.sleep(2)

        try:
            readings = collect_readings(imu, samples)
            check_orientation(readings, position)

            print("Average:", readings)
            return readings

        except RuntimeError as error:
            print(error)


if __name__ == "__main__":
    imu = IMU()
    measurements = {}

    # Collect six orientations
    for position in POSITIONS:
        measurements[position] = collect_position(imu, position)

    # Calculate bias and scale
    bias = []
    scale = []

    for i, axis in enumerate("xyz"):
        positive = measurements["+" + axis][i]
        negative = measurements["-" + axis][i]

        bias.append((positive + negative) / 2)
        scale.append((2 * G) / (positive - negative))

    print("\nAccelerometer bias:", bias)
    print("Accelerometer scale:", scale)

    # Verify using fresh measurements
    print("\nStarting verification...")

    for position in ["-z", "-x", "+y"]:
        raw = collect_position(imu, position, samples=200)

        corrected = tuple(
            (a - b) * s
            for a, b, s in zip(raw, bias, scale)
        )

        magnitude = sqrt(sum(a**2 for a in corrected))

        print("Corrected:", corrected)
        print("Magnitude:", magnitude)

        if abs(magnitude - G) > 0.25:
            raise RuntimeError("Calibration verification failed")

    # Preserve existing gyroscope calibration
    path = Path(__file__).with_name("imu_calibration.json")

    calibration = (
        json.loads(path.read_text())
        if path.exists() else {}
    )

    calibration["accel_bias_mps2"] = bias
    calibration["accel_scale"] = scale

    path.write_text(json.dumps(calibration, indent=4) + "\n")

    print("Calibration saved successfully")
