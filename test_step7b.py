import matplotlib.pyplot as plt
from imdrive.params import MotorParams
from imdrive.simulate import run_vf, run_foc

m = MotorParams()

def speed_ref(t):
    if t < 0.1:
        return 0.0
    return min(1400.0, (t - 0.1) * 1400.0)

def load(t):
    return m.T_rated if t >= 1.5 else 0.0

vf = run_vf(2.0, speed_ref, load)
foc = run_foc(2.0, load, speed_ref_rpm=speed_ref)

print(f"{'':28s}{'V/f':>10s}{'FOC':>10s}")
for name, r in (("V/f", vf), ("FOC", foc)):
    pass
rows = [
    ("Sabse bada current (A)", lambda r: max(abs(i) for i in r["ia"])),
    ("Load se pehle speed (rpm)", lambda r: r["speed"][14990]),
    ("Load par sabse kam (rpm)", lambda r: min(r["speed"][15000:])),
    ("Full load speed (rpm)", lambda r: r["speed"][-1]),
]
for label, fn in rows:
    print(f"{label:28s}{fn(vf):10.1f}{fn(foc):10.1f}")

fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
ax[0].plot(foc["t"], foc["ref"], "--", color="gray", label="Reference")
ax[0].plot(vf["t"], vf["speed"], label="V/f")
ax[0].plot(foc["t"], foc["speed"], label="FOC")
ax[0].set_ylabel("Speed (rpm)"); ax[0].legend()
ax[1].plot(vf["t"], vf["Te"], label="V/f")
ax[1].plot(foc["t"], foc["Te"], label="FOC")
ax[1].set_ylabel("Torque (N·m)"); ax[1].legend()
ax[2].plot(vf["t"], vf["ia"], label="V/f", lw=0.8)
ax[2].plot(foc["t"], foc["ia"], label="FOC", lw=0.8)
ax[2].set_ylabel("Phase-a current (A)"); ax[2].set_xlabel("Time (s)"); ax[2].legend()
ax[0].set_title("V/f vs FOC: same test, 1.5 s par full load")
for a in ax:
    a.grid()
plt.tight_layout()
plt.show()