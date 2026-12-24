from smbus import SMBus
from pathlib import Path
from math import isfinite, sqrt
import struct
import time
import json


class IMU:
    def __init__(self):
        self.bus = SMBus(1)
        self.address = 0x68
        self.calibration = None

        # Wake up MPU6050
        self.bus.write_byte_data(self.address, 0x6B, 0x01)

        # Gyroscope range: ±250 degrees/s
        self.bus.write_byte_data(self.address, 0x1B, 0x00)

        # Accelerometer range: ±2g
        self.bus.write_byte_data(self.address, 0x1C, 0x00)

        time.sleep(0.1)

    def load_calibration(self):
        path = Path(__file__).with_name("imu_calibration.json")

        with open(path, "r") as f:
            calibration = json.load(f)

        # Validate calibration parameters
        for key in ["gyro_bias_dps", "accel_bias_mps2", "accel_scale"]:
            values = calibration[key]

            if len(values) != 3 or not all(isfinite(v) for v in values):
                raise ValueError(f"Invalid calibration: {key}")

        if any(s <= 0 for s in calibration["accel_scale"]):
            raise ValueError("Invalid accelerometer scale")

        self.calibration = calibration

    def read_gyro(self):
        data = self.bus.read_i2c_block_data(
            self.address, 0x43, 6
        )

        gx, gy, gz = struct.unpack(">hhh", bytes(data))

        return gx / 131.0, gy / 131.0, gz / 131.0

    def read_accel(self):
        data = self.bus.read_i2c_block_data(
            self.address, 0x3B, 6
        )

        ax, ay, az = struct.unpack(">hhh", bytes(data))

        return (
            ax / 16384.0 * 9.80665,
            ay / 16384.0 * 9.80665,
            az / 16384.0 * 9.80665
        )

    def read_gyro_corrected(self):
        if self.calibration is None:
            raise RuntimeError("Calibration not loaded")

        raw = self.read_gyro()
        bias = self.calibration["gyro_bias_dps"]

        return tuple(
            value - offset
            for value, offset in zip(raw, bias)
        )

    def read_accel_corrected(self):
        if self.calibration is None:
            raise RuntimeError("Calibration not loaded")

        raw = self.read_accel()
        bias = self.calibration["accel_bias_mps2"]
        scale = self.calibration["accel_scale"]

        return tuple(
            (value - offset) * factor
            for value, offset, factor in zip(raw, bias, scale)
        )


if __name__ == "__main__":
    imu = IMU()
    imu.load_calibration()

    gyro = imu.read_gyro_corrected()
    accel = imu.read_accel_corrected()

    print("Corrected gyroscope:", gyro)
    print("Corrected accelerometer:", accel)
    print("Acceleration magnitude:", sqrt(sum(a**2 for a in accel)))
