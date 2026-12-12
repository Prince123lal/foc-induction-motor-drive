import matplotlib.pyplot as plt
from imdrive.simulate import run_foc

def iq_ref(t):
    return 4.0 if t >= 0.5 else 0.0      # 0.5 s par torque maango

r = run_foc(0.7, lambda t: 0.0, iq_ref_func=iq_ref)

def at(key, t):
    return round(r[key][int(round(t / 1e-4))], 2)

print("t=0.05 s | id =", at("id", 0.05), "A | flux =", at("psi_r", 0.05), "Wb | torque =", at("Te", 0.05))
print("t=0.13 s | id =", at("id", 0.13), "A | flux =", at("psi_r", 0.13), "Wb")
print("t=0.49 s | id =", at("id", 0.49), "A | flux =", at("psi_r", 0.49), "Wb | torque =", at("Te", 0.49))
print("t=0.502 s| iq =", at("iq", 0.502), "A | torque =", at("Te", 0.502), "N·m | flux =", at("psi_r", 0.502))

fig, ax = plt.subplots(3, 1, figsize=(9, 8), sharex=True)
ax[0].plot(r["t"], r["id"], label="id (flux wala)")
ax[0].plot(r["t"], r["iq"], label="iq (torque wala)")
ax[0].set_ylabel("Current (A)"); ax[0].legend()
ax[1].plot(r["t"], r["psi_r"], label="Asli rotor flux")
ax[1].plot(r["t"], r["psi_hat"], "--", label="Controller ka andaaza")
ax[1].set_ylabel("Flux (Wb)"); ax[1].legend()
ax[2].plot(r["t"], r["Te"])
ax[2].set_ylabel("Torque (N·m)"); ax[2].set_xlabel("Time (s)")
ax[0].set_title("FOC: pehle flux (id), phir 0.5 s par torque (iq)")
for a in ax:
    a.grid()
plt.tight_layout()
plt.show()