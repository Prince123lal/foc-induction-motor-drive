import math
import matplotlib.pyplot as plt
from imdrive.params import MotorParams
from imdrive.machine import InductionMachine

m = MotorParams()
motor = InductionMachine(m)        # virtual motor ban gayi!

V = m.V_phase_peak                 # 326.6 V
w = 2 * math.pi * 50               # 50 Hz supply
dt = 0.00001                       # har kadam 10 microsecond

time, speed, torque, current = [], [], [], []

for k in range(100000):            # 1 lakh kadam = 1 second
    t = k * dt
    va = V * math.cos(w * t)       # supply voltage (alpha)
    vb = V * math.sin(w * t)       # supply voltage (beta)
    TL = m.T_rated if t >= 0.6 else 0.0    # 0.6 s par full load

    motor.step(va, vb, TL, dt)     # motor ek kadam aage

    if k % 10 == 0:                # har 10 kadam par notebook mein likho
        isa, isb, _, _ = motor.currents()
        time.append(t)
        speed.append(motor.x[4] * 60 / (2 * math.pi))   # rad/s -> rpm
        torque.append(motor.torque())
        current.append(isa)

print("Start par sabse bada current:", round(max(abs(i) for i in current), 1), "A")
print("Bina load speed (0.55 s):", round(speed[5500], 1), "rpm")
print("Full load speed (1.0 s) :", round(speed[-1], 1), "rpm")

fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
ax[0].plot(time, speed); ax[0].set_ylabel("Speed (rpm)")
ax[1].plot(time, torque); ax[1].set_ylabel("Torque (N·m)")
ax[2].plot(time, current); ax[2].set_ylabel("Phase-a current (A)")
ax[2].set_xlabel("Time (s)")
ax[0].set_title("DOL start: 0 s par switch ON, 0.6 s par full load")
for a in ax:
    a.grid()
plt.tight_layout()
plt.show()