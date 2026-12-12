import math
import matplotlib.pyplot as plt
from imdrive.modulation import svpwm_sector, svpwm_minmax, spwm, average_phase_voltages

Vdc = 600.0

# Test 1: dono SVPWM tarike same hain?
a = 300 * math.cos(math.radians(20))
b = 300 * math.sin(math.radians(20))
d1 = svpwm_sector(a, b, Vdc)
d2 = svpwm_minmax(a, b, Vdc)
print("20° par 300 V maanga")
print("  Sector method :", [round(x, 4) for x in d1[:3]], "| sector =", d1[3])
print("  Min-max method:", [round(x, 4) for x in d2])

# Test 2: 340 V maanga - kaun de paata hai?
for name, mod in (("SPWM ", spwm), ("SVPWM", svpwm_minmax)):
    peak = 0
    for k in range(3600):
        th = k / 3600 * 2 * math.pi
        d = mod(340 * math.cos(th), 340 * math.sin(th), Vdc)
        van, _, _ = average_phase_voltages(*d, Vdc)
        peak = max(peak, van)
    print(f"340 V maanga -> {name} ne diya {peak:.1f} V")

# Graph: duty ka shape aur 340 V par output
angle, d_sp, d_sv, v_sp, v_sv = [], [], [], [], []
for k in range(361):
    th = math.radians(k)
    angle.append(k)
    d_sp.append(spwm(280 * math.cos(th), 280 * math.sin(th), Vdc)[0])
    d_sv.append(svpwm_minmax(280 * math.cos(th), 280 * math.sin(th), Vdc)[0])
    v_sp.append(average_phase_voltages(*spwm(340 * math.cos(th), 340 * math.sin(th), Vdc), Vdc)[0])
    v_sv.append(average_phase_voltages(*svpwm_minmax(340 * math.cos(th), 340 * math.sin(th), Vdc), Vdc)[0])

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(angle, d_sp, label="SPWM")
ax[0].plot(angle, d_sv, label="SVPWM")
ax[0].set_title("Phase-a duty (280 V): SVPWM ka 'saddle' shape")
ax[0].set_xlabel("Angle (deg)"); ax[0].set_ylabel("Duty"); ax[0].set_ylim(0, 1)
ax[1].plot(angle, v_sp, label="SPWM")
ax[1].plot(angle, v_sv, label="SVPWM")
ax[1].set_title("340 V maanga: phase-a output voltage")
ax[1].set_xlabel("Angle (deg)"); ax[1].set_ylabel("Volt")
for x in ax:
    x.legend(); x.grid()
plt.tight_layout()
plt.show()