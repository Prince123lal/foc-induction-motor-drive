import matplotlib.pyplot as plt
from imdrive.params import MotorParams
from imdrive.simulate import run_foc

m = MotorParams()

def speed_ref(t):
    return 0.0 if t < 0.1 else min(1400.0, (t - 0.1) * 1400.0)

def load(t):
    return m.T_rated if t >= 1.5 else 0.0

fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
for mod in ("svpwm", "spwm"):
    r = run_foc(2.0, load, speed_ref_rpm=speed_ref, modulator=mod)
    print(f"{mod.upper():6s}: full load speed = {r['speed'][-1]:7.1f} rpm | "
          f"voltage = {r['v_mag'][-1]:5.1f} V | limit par atka = {sum(r['sat'])} baar")
    ax[0].plot(r["t"], r["speed"], label=mod.upper())
    ax[1].plot(r["t"], r["v_mag"], label=mod.upper())

ax[0].axhline(1400, ls="--", color="gray")
ax[0].set_ylabel("Speed (rpm)"); ax[0].legend()
ax[1].axhline(0.98 * 600 / 3 ** 0.5, ls=":", color="C0", label="SVPWM limit (339 V)")
ax[1].axhline(0.98 * 600 / 2, ls=":", color="C1", label="SPWM limit (294 V)")
ax[1].set_ylabel("Motor voltage (V)"); ax[1].set_xlabel("Time (s)"); ax[1].legend()
ax[0].set_title("Same 600 V DC: SVPWM vs SPWM, 1.5 s par full load")
for a in ax:
    a.grid()
plt.tight_layout()
plt.show()