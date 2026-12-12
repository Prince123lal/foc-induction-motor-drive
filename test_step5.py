import matplotlib.pyplot as plt
from imdrive.params import MotorParams
from imdrive.simulate import run_vf

m = MotorParams()

def speed_ref(t):
    """0.1 s tak ruko, phir 1 second mein 0 se 1400 rpm tak badhao."""
    if t < 0.1:
        return 0.0
    return min(1400.0, (t - 0.1) * 1400.0)

def load(t):
    """1.5 s par full load."""
    return m.T_rated if t >= 1.5 else 0.0

r = run_vf(2.0, speed_ref, load)

print("Sabse bada current :", round(max(abs(i) for i in r["ia"]), 1), "A")
print("Sabse bada torque  :", round(max(r["Te"]), 1), "N·m")
print("Bina load speed    :", round(r["speed"][14900], 1), "rpm")
print("Full load speed    :", round(r["speed"][-1], 1), "rpm")

fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
ax[0].plot(r["t"], r["ref"], "--", label="Reference")
ax[0].plot(r["t"], r["speed"], label="Actual speed")
ax[0].set_ylabel("Speed (rpm)"); ax[0].legend()
ax[1].plot(r["t"], r["Te"]); ax[1].set_ylabel("Torque (N·m)")
ax[2].plot(r["t"], r["ia"]); ax[2].set_ylabel("Phase-a current (A)")
ax[2].set_xlabel("Time (s)")
ax[0].set_title("V/f control: dheere start, 1.5 s par full load")
for a in ax:
    a.grid()
plt.tight_layout()
plt.show()