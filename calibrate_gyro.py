from imu import IMU
from statistics import mean, stdev
from pathlib import Path
import time
import json


def calibrate_gyro(imu, samples=1000, max_std=0.35):
    readings = []

    for _ in range(samples):
        readings.append(imu.read_gyro())
        time.sleep(0.01)

    axes = list(zip(*readings))

    # Measure noise
    stds = tuple(stdev(axis) for axis in axes)
    print("Gyroscope standard deviation:", stds)

    # Reject movement
    if max_std is not None:
        if any(s > max_std for s in stds):
            raise RuntimeError("IMU moved during calibration")

    # Calculate bias
    return tuple(mean(axis) for axis in axes)


if __name__ == "__main__":
    imu = IMU()

    print("Keep the IMU stationary...")
    time.sleep(3)

    # Estimate bias
    bias = calibrate_gyro(imu)
    print("Gyroscope bias:", bias)

    # Verify with fresh measurements
    new_readings = calibrate_gyro(imu, samples=200)

    corrected = tuple(
        value - offset
        for value, offset in zip(new_readings, bias)
    )

    print("Corrected gyro:", corrected)

    if any(abs(value) > 0.1 for value in corrected):
        raise RuntimeError("Calibration verification failed")

    # Preserve existing calibration parameters
    path = Path(__file__).with_name("imu_calibration.json")

    calibration = (
        json.loads(path.read_text())
        if path.exists() else {}
    )

    calibration["gyro_bias_dps"] = list(bias)

    # Save updated parameters
    path.write_text(json.dumps(calibration, indent=4) + "\n")

    print("Calibration saved successfully")
