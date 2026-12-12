import math
import matplotlib.pyplot as plt
from imdrive.transforms import clarke

I = 10.0                  # current ka peak (A)
f = 50.0                  # frequency (Hz)
w = 2 * math.pi * f       # angular frequency (rad/s)

time, ia_list, ib_list, ic_list, al_list, be_list = [], [], [], [], [], []

for k in range(201):              # 0 se 20 ms tak (ek cycle)
    t = k * 0.0001                # har 0.1 ms par
    ia = I * math.cos(w * t)
    ib = I * math.cos(w * t - 2 * math.pi / 3)    # 120° peeche
    ic = I * math.cos(w * t + 2 * math.pi / 3)    # 240° peeche
    alpha, beta = clarke(ia, ib, ic)

    time.append(t * 1000)
    ia_list.append(ia); ib_list.append(ib); ic_list.append(ic)
    al_list.append(alpha); be_list.append(beta)

    if k in (0, 50, 100):         # 0 ms, 5 ms, 10 ms par print
        length = math.sqrt(alpha**2 + beta**2)
        print(f"t={t*1000:4.1f} ms | ia={ia:6.2f} ib={ib:6.2f} ic={ic:6.2f} "
              f"| alpha={alpha:6.2f} beta={beta:6.2f} | teer ki length={length:5.2f}")

# Graph
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(time, ia_list, label="ia")
ax[0].plot(time, ib_list, label="ib")
ax[0].plot(time, ic_list, label="ic")
ax[0].plot(time, al_list, "--", label="alpha")
ax[0].plot(time, be_list, "--", label="beta")
ax[0].set_xlabel("Time (ms)"); ax[0].set_ylabel("Current (A)")
ax[0].set_title("3 currents -> 2 currents"); ax[0].legend(); ax[0].grid()

ax[1].plot(al_list, be_list)
ax[1].set_xlabel("alpha (A)"); ax[1].set_ylabel("beta (A)")
ax[1].set_title("Teer ka raasta (alpha vs beta)")
ax[1].set_aspect("equal"); ax[1].grid()

plt.tight_layout()
plt.show()