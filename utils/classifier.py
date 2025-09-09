import math
import numpy as np
from collections import deque

window = deque(maxlen=5)

# Offset default (akan diisi dari kalibrasi)
offsets = {
    "ax": 0.0, "ay": 0.0, "az": 0.0,
    "gx": 0.0, "gy": 0.0, "gz": 0.0
}

def calibrate(sensor, samples=100):
    global offsets
    for _ in range(samples):
        accel = sensor.get_accel_data()
        gyro = sensor.get_gyro_data()
        offsets["ax"] += accel['x']
        offsets["ay"] += accel['y']
        offsets["az"] += accel['z']
        offsets["gx"] += gyro['x']
        offsets["gy"] += gyro['y']
        offsets["gz"] += gyro['z']
    for key in offsets:
        offsets[key] /= samples

def get_magnitude(ax, ay, az, gx, gy, gz):
    ax -= offsets["ax"]
    ay -= offsets["ay"]
    az -= offsets["az"]
    gx -= offsets["gx"]
    gy -= offsets["gy"]
    gz -= offsets["gz"]
    accel_mag = math.sqrt(ax**2 + ay**2 + az**2)
    gyro_mag = math.sqrt(gx**2 + gy**2 + gz**2)
    return accel_mag + gyro_mag

def update_window(mag):
    window.append(mag)
    if len(window) == window.maxlen:
        mean_mag = np.mean(window)
        std_mag = np.std(window)
        return mean_mag, std_mag
    else:
        return None, None

def classify_vibration(mean_mag, std_mag):
    if mean_mag is None or std_mag is None:
        return "Mengumpulkan data..."

    # Threshold berdasarkan data kereta api (disesuaikan)
    if mean_mag < 0.15 and std_mag < 0.05:
        return "Normal"
    elif mean_mag < 0.8 and std_mag < 0.3:
        return "Ringan"
    elif mean_mag < 2.0 or std_mag < 0.8:
        return "Sedang"
    else:
        return "Kuat"