import math
import matplotlib.pyplot as plt
from imdrive.transforms import clarke, park

I = 10.0                    # current ka peak (A)
f = 50.0                    # frequency (Hz)
w = 2 * math.pi * f         # rad/s
phi_deg = 0                # current ka extra angle (degree) - baad mein badal ke dekhna
phi = math.radians(phi_deg)

time, al_list, be_list, d_list, q_list = [], [], [], [], []

for k in range(201):                     # 0 se 20 ms
    t = k * 0.0001
    ia = I * math.cos(w * t + phi)
    ib = I * math.cos(w * t + phi - 2 * math.pi / 3)
    ic = I * math.cos(w * t + phi + 2 * math.pi / 3)

    alpha, beta = clarke(ia, ib, ic)     # Step 2: 3 -> 2
    theta = w * t                        # hamara jhoola bhi w ki speed se ghoom raha hai
    d, q = park(alpha, beta, theta)      # Step 3: ghoomte frame mein dekho

    time.append(t * 1000)
    al_list.append(alpha); be_list.append(beta)
    d_list.append(d); q_list.append(q)

    if k in (0, 50, 100):
        print(f"t={t*1000:4.1f} ms | alpha={alpha:6.2f} beta={beta:6.2f} | id={d:6.2f} iq={q:6.2f}")

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(time, al_list, label="alpha")
ax[0].plot(time, be_list, label="beta")
ax[0].set_title("Zameen se dekha (alpha, beta): ghoom raha hai")
ax[1].plot(time, d_list, label="id")
ax[1].plot(time, q_list, label="iq")
ax[1].set_title("Jhoole se dekha (id, iq): ruka hua!")
for a in ax:
    a.set_xlabel("Time (ms)"); a.set_ylabel("Current (A)")
    a.set_ylim(-12, 12); a.legend(); a.grid()
plt.tight_layout()
plt.show()