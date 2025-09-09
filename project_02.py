import smbus2 as smbus
from mpu6050 import mpu6050
import time
from datetime import datetime
from openpyxl import Workbook
import os
from utils.classifier import calibrate, get_magnitude, update_window, classify_vibration

sensor = mpu6050(0x68)
os.makedirs("data", exist_ok=True)

print("Kalibrasi sensor... Harap diamkan sensor.")
calibrate(sensor)
print("Kalibrasi selesai.\n")

wb = Workbook()
ws = wb.active
ws.title = "Vibration Log"
ws.append(["Tanggal", "Jam", "ax", "ay", "az", "gx", "gy", "gz", "Temp (°C)", "Magnitudo", "Level Getaran"])

print("=== Deteksi Getaran MPU6050 ===")
print("Tekan Ctrl+C untuk berhenti.\n")
print("ax\tay\taz\tgx\tgy\tgz\ttemp\tlevel")

try:
    while True:
        accel = sensor.get_accel_data()
        gyro = sensor.get_gyro_data()
        temp = sensor.get_temp()
        now = datetime.now()
        tanggal = now.strftime("%Y-%m-%d")
        jam = now.strftime("%H:%M:%S.%f")[:-3]

        mag = get_magnitude(
            accel['x'], accel['y'], accel['z'],
            gyro['x'], gyro['y'], gyro['z']
        )

        mean_mag, std_mag = update_window(mag)
        level = classify_vibration(mean_mag, std_mag)

        print(f"{accel['x']:.2f}\t{accel['y']:.2f}\t{accel['z']:.2f}\t"
              f"{gyro['x']:.2f}\t{gyro['y']:.2f}\t{gyro['z']:.2f}\t"
              f"{temp:.2f}\t{level}")
        print("-" * 70)

        ws.append([
            tanggal, jam,
            round(accel['x'], 2), round(accel['y'], 2), round(accel['z'], 2),
            round(gyro['x'], 2), round(gyro['y'], 2), round(gyro['z'], 2),
            round(temp, 2),
            round(mag, 2),
            level
        ])

        time.sleep(1)

except KeyboardInterrupt:
    filename = f"data/vibration_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    wb.save(filename)
    print(f"\nData saved to {filename}")