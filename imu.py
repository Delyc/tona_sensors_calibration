from smbus import SMBus
import struct
import time


class IMU:
    def __init__(self):
        self.bus = SMBus(1)
        self.address = 0x68

        # Wake up the MPU6050
        self.bus.write_byte_data(self.address, 0x6B, 0x01)

        # Set gyroscope range to ±250 degrees/s
        self.bus.write_byte_data(self.address, 0x1B, 0x00)

        time.sleep(0.1)

    def read_gyro(self):
        data = self.bus.read_i2c_block_data(
            self.address, 0x43, 6
        )

        gx, gy, gz = struct.unpack(">hhh", bytes(data))

        return gx / 131.0, gy / 131.0, gz / 131.0


if __name__ == "__main__":
    imu = IMU()
    print(imu.read_gyro())
