import math
import matplotlib.pyplot as plt
from imdrive.params import MotorParams
from imdrive.controllers import PI

m = MotorParams()
RPM = 2 * math.pi / 60          # rpm -> rad/s
dt = 0.0001

# Gain design: speed loop 10 Hz ki speed se react kare
wc = 2 * math.pi * 10
kp = m.J * wc                   # P gain
ki = kp * wc / 4                # I gain

plt.figure(figsize=(9, 4))
for name, KI in (("Sirf P", 0.0), ("PI", ki)):
    pi = PI(kp, KI, -45, 45)            # torque limit +-45 N·m
    w = 0.0                             # speed (rad/s)
    time, speed = [], []
    for k in range(10000):              # 1 second
        t = k * dt
        ref = 1400 * RPM if t >= 0.1 else 0.0       # 0.1 s par 1400 rpm maango
        TL = m.T_rated if t >= 0.6 else 0.0         # 0.6 s par full load
        T = pi.update(ref - w, dt)                  # galti -> torque
        w += dt * (T - TL - m.B * w) / m.J          # Newton: speed update
        time.append(t); speed.append(w / RPM)
    print(f"{name:7s}: load se pehle {speed[5500]:7.1f} rpm | load ke baad {speed[-1]:7.1f} rpm")
    plt.plot(time, speed, label=name)

plt.axhline(1400, ls="--", color="gray", label="Reference 1400 rpm")
plt.axvline(0.6, color="gray", lw=0.8)
plt.xlabel("Time (s)"); plt.ylabel("Speed (rpm)")
plt.title("P vs PI: 0.6 s par full load")
plt.legend(); plt.grid(); plt.tight_layout(); plt.show()