"""Saare experiments chalao, graphs results/ folder mein save karo.

    python run_all.py
"""
import math
import os
import matplotlib
matplotlib.use("Agg")                 # graph screen par nahi, seedha file mein
import matplotlib.pyplot as plt

from imdrive.params import MotorParams
from imdrive.machine import InductionMachine
from imdrive.simulate import run_vf, run_foc

os.makedirs("results", exist_ok=True)
m = MotorParams()
summary = []


def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join("results", name), dpi=150)
    plt.close(fig)
    print("  saved results/" + name)


def speed_ref(t):
    return 0.0 if t < 0.1 else min(1400.0, (t - 0.1) * 1400.0)


def load(t):
    return m.T_rated if t >= 1.5 else 0.0


# ---------------------------------------------------------------
# 1. DOL start (model validation)
# ---------------------------------------------------------------
print("1. DOL start")
motor = InductionMachine(m)
V, w, dt = m.V_phase_peak, 2 * math.pi * 50, 1e-5
t_l, n_l, i_l = [], [], []
for k in range(100000):
    t = k * dt
    motor.step(V * math.cos(w * t), V * math.sin(w * t), m.T_rated if t >= 0.6 else 0.0, dt)
    if k % 10 == 0:
        t_l.append(t)
        n_l.append(motor.x[4] * 60 / (2 * math.pi))
        i_l.append(motor.currents()[0])
dol_peak = max(abs(i) for i in i_l)
dol_speed = n_l[-1]
summary.append(f"DOL start: peak current {dol_peak:.1f} A, full-load speed {dol_speed:.1f} rpm (nameplate 1430 rpm)")
fig, ax = plt.subplots(2, 1, figsize=(9, 5), sharex=True)
ax[0].plot(t_l, n_l); ax[0].set_ylabel("Speed (rpm)")
ax[0].set_title("Direct-on-line start (rated load at 0.6 s): model validation")
ax[1].plot(t_l, i_l, lw=0.8); ax[1].set_ylabel("Phase-a current (A)"); ax[1].set_xlabel("Time (s)")
for a in ax:
    a.grid()
save(fig, "fig1_dol_start.png")

# ---------------------------------------------------------------
# 2. FOC current control: flux and torque decoupled
# ---------------------------------------------------------------
print("2. FOC current control")
r = run_foc(0.7, lambda t: 0.0, iq_ref_func=lambda t: 4.0 if t >= 0.5 else 0.0)
fig, ax = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
ax[0].plot(r["t"], r["id"], label="id (flux)"); ax[0].plot(r["t"], r["iq"], label="iq (torque)")
ax[0].set_ylabel("Current (A)"); ax[0].legend()
ax[0].set_title("FOC: flux builds with tau_r; torque responds in ms with flux unchanged")
ax[1].plot(r["t"], r["psi_r"], label="actual"); ax[1].plot(r["t"], r["psi_hat"], "--", label="estimated")
ax[1].set_ylabel("Rotor flux (Wb)"); ax[1].legend()
ax[2].plot(r["t"], r["Te"]); ax[2].set_ylabel("Torque (N·m)"); ax[2].set_xlabel("Time (s)")
for a in ax:
    a.grid()
save(fig, "fig2_foc_decoupling.png")

# ---------------------------------------------------------------
# 3. V/f vs FOC: speed control under rated load step
# ---------------------------------------------------------------
print("3. V/f vs FOC")
vf = run_vf(2.0, speed_ref, load)
foc = run_foc(2.0, load, speed_ref_rpm=speed_ref)
for name, rr in (("V/f", vf), ("FOC", foc)):
    sp = rr["speed"]
    summary.append(f"{name}: speed before load {sp[14990]:.1f} rpm, minimum after load "
                   f"{min(sp[15000:]):.1f} rpm, speed at full load {sp[-1]:.1f} rpm")
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
ax[0].plot(foc["t"], foc["ref"], "--", color="gray", label="Reference")
ax[0].plot(vf["t"], vf["speed"], label="V/f")
ax[0].plot(foc["t"], foc["speed"], label="FOC + SVPWM")
ax[0].set_ylabel("Speed (rpm)"); ax[0].legend()
ax[0].set_title("V/f vs FOC: rated load step at 1.5 s")
ax[1].plot(vf["t"], vf["Te"], label="V/f"); ax[1].plot(foc["t"], foc["Te"], label="FOC + SVPWM")
ax[1].set_ylabel("Torque (N·m)"); ax[1].set_xlabel("Time (s)"); ax[1].legend()
for a in ax:
    a.grid()
save(fig, "fig3_vf_vs_foc.png")

# ---------------------------------------------------------------
# 4. SVPWM vs SPWM with the same 600 V DC link
# ---------------------------------------------------------------
print("4. SVPWM vs SPWM")
fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
for mod in ("svpwm", "spwm"):
    rr = run_foc(2.0, load, speed_ref_rpm=speed_ref, modulator=mod)
    summary.append(f"{mod.upper()}: full-load speed {rr['speed'][-1]:.1f} rpm, "
                   f"motor voltage {rr['v_mag'][-1]:.1f} V, voltage-limited steps {sum(rr['sat'])}")
    ax[0].plot(rr["t"], rr["speed"], label=mod.upper())
    ax[1].plot(rr["t"], rr["v_mag"], label=mod.upper())
ax[0].axhline(1400, ls="--", color="gray"); ax[0].set_ylabel("Speed (rpm)"); ax[0].legend()
ax[0].set_title("Same 600 V DC link: SVPWM vs SPWM under rated load")
ax[1].axhline(0.98 * 600 / math.sqrt(3), ls=":", color="C0", label="SVPWM limit")
ax[1].axhline(0.98 * 600 / 2, ls=":", color="C1", label="SPWM limit")
ax[1].set_ylabel("Motor voltage (V)"); ax[1].set_xlabel("Time (s)"); ax[1].legend()
for a in ax:
    a.grid()
save(fig, "fig4_svpwm_vs_spwm.png")

# ---------------------------------------------------------------
# 5. Rotor resistance detuning (true Rr = 0.8, 1.0, 1.2 x nominal)
# ---------------------------------------------------------------
print("5. Rotor resistance detuning")
fig, ax = plt.subplots(figsize=(9, 3.8))
for fac in (0.8, 1.0, 1.2):
    rr = run_foc(2.0, load, speed_ref_rpm=speed_ref, Rr_factor=fac)
    summary.append(f"Rr x{fac}: rotor flux at full load {rr['psi_r'][-1]:.3f} Wb (target 0.900 Wb)")
    ax.plot(rr["t"], rr["psi_r"], label=f"true Rr = {fac} x controller value")
ax.axhline(0.9, ls="--", color="gray")
ax.set_xlabel("Time (s)"); ax.set_ylabel("Rotor flux (Wb)")
ax.set_title("Indirect FOC sensitivity to rotor resistance (load at 1.5 s)")
ax.legend(); ax.grid()
save(fig, "fig5_rr_detuning.png")

# ---------------------------------------------------------------
with open(os.path.join("results", "summary.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(summary) + "\n")
print("\nRESULTS")
print("\n".join(summary))