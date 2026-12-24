from imu import IMU
from statistics import mean, stdev
import time
import json


def calibrate_gyro(imu, samples=1000, max_std=0.35):
    readings = []

    for _ in range(samples):
        readings.append(imu.read_gyro())
        time.sleep(0.01)

    axes = list(zip(*readings))

    # Calculate standard deviation
    stds = tuple(stdev(axis) for axis in axes)
    print("Gyroscope standard deviation:", stds)

    # Check for movement
    if max_std is not None:
        if any(s > max_std for s in stds):
            raise RuntimeError("IMU moved during calibration")

    # Calculate bias
    bias = tuple(mean(axis) for axis in axes)

    return bias


if __name__ == "__main__":
    imu = IMU()

    print("Keep the IMU stationary...")
    time.sleep(3)

    # Calibrate gyroscope
    bias = calibrate_gyro(imu)
    print("Gyroscope bias:", bias)

    # Collect fresh readings
    new_readings = calibrate_gyro(imu, samples=200)

    # Apply bias correction
    corrected = tuple(
        value - offset
        for value, offset in zip(new_readings, bias)
    )

    print("Corrected gyro:", corrected)

    # Verify calibration
    if any(abs(value) > 0.1 for value in corrected):
        raise RuntimeError("Calibration verification failed")

    # Save calibration
    calibration = {
        "gyro_bias_dps": list(bias)
    }

    with open("imu_calibration.json", "w") as f:
        json.dump(calibration, f, indent=4)

    print("Calibration saved successfully")
