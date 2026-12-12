"""Drive simulations: V/f control (baad mein FOC bhi yahin aayega)."""
import math
from .params import MotorParams
from .machine import InductionMachine

from .transforms import park, inv_park
from .controllers import PI
from .modulation import svpwm_minmax, spwm, average_phase_voltages, limit_circle
from .transforms import clarke


RPM = 2 * math.pi / 60      # rpm -> rad/s



def run_vf(t_end, speed_ref_rpm, load_torque, V_boost=15.0, dt=1e-5, every=10):
    """Open-loop V/f drive.

    speed_ref_rpm(t): kis time par kitni speed chahiye
    load_torque(t)  : kis time par kitna load
    """
    m = MotorParams()
    motor = InductionMachine(m)
    Vn, fn = m.V_phase_peak, m.f_rated          # 326.6 V, 50 Hz
    theta = 0.0                                 # voltage ka angle

    rec = {"t": [], "speed": [], "ref": [], "Te": [], "ia": [], "V": [], "f": []}

    for k in range(int(round(t_end / dt))):
        t = k * dt

        # 1. Speed reference -> frequency (Ns = 60 f / p, isliye f = p * N / 60)
        n_ref = speed_ref_rpm(t)
        f = m.p * n_ref / 60.0

        # 2. V/f rule: voltage frequency ke saath badhe (+ boost)
        V = 0.0 if f == 0 else V_boost + (Vn - V_boost) * abs(f) / fn

        # 3. Teen-phase voltage (alpha-beta form mein)
        va = V * math.cos(theta)
        vb = V * math.sin(theta)

        # 4. Motor ek kadam aage
        motor.step(va, vb, load_torque(t), dt)
        theta += 2 * math.pi * f * dt

        # 5. Notebook mein likho
        if k % every == 0:
            isa, _, _, _ = motor.currents()
            rec["t"].append(t)
            rec["speed"].append(motor.x[4] * 60 / (2 * math.pi))
            rec["ref"].append(n_ref)
            rec["Te"].append(motor.torque())
            rec["ia"].append(isa)
            rec["V"].append(V)
            rec["f"].append(f)
    return rec


def run_foc(t_end, load_torque, speed_ref_rpm=None, iq_ref_func=None,
            Rr_factor=1.0, dt=1e-4, Vdc=600.0, modulator="svpwm"):
    """Indirect FOC drive.

    iq_ref_func diya  -> sirf current control (Step 7a)
    speed_ref_rpm diya -> speed loop bhi (Step 7b)
    """
    m = MotorParams()
    motor = InductionMachine(m)
    motor.Rr = m.Rr * Rr_factor          # motor ka asli Rr (baad mein badal ke dekhenge)

    Lm, Lr, Ls, p = m.Lm, m.Lr, m.Ls, m.p
    sigma = 1 - Lm ** 2 / (Ls * Lr)      # leakage coefficient
    sigLs = sigma * Ls
    tau_r = m.tau_r                      # controller ka andaaza

    psi_ref = 0.9                        # Wb, rotor flux chahiye
    id_ref = psi_ref / Lm                # = 5.23 A
    Kt = 1.5 * p * (Lm / Lr) * psi_ref   # torque = Kt * iq

    # Current PI (400 Hz): Kp = sigma*Ls*wc, Ki = R_eq*wc
    wc_i = 2 * math.pi * 400
    R_eq = m.Rs + m.Rr * (Lm / Lr) ** 2
    pi_d = PI(sigLs * wc_i, R_eq * wc_i, -1000, 1000)
    pi_q = PI(sigLs * wc_i, R_eq * wc_i, -1000, 1000)

    # Speed PI (30 Hz): output = iq*, limit 18 A total current
    wc_w = 2 * math.pi * 30
    kp_w = m.J * wc_w / Kt
    iq_max = math.sqrt(18 ** 2 - id_ref ** 2)
    pi_w = PI(kp_w, kp_w * wc_w / 4, -iq_max, iq_max)

    mod = svpwm_minmax if modulator == "svpwm" else spwm
    # Inverter max kitna voltage de sakta hai (2% safety margin)
    vmax = 0.98 * Vdc / math.sqrt(3) if modulator == "svpwm" else 0.98 * Vdc / 2
    
    theta = 0.0          # jhoole ka angle
    psi_hat = 0.0        # flux ka andaaza

    keys = ("t", "speed", "ref", "Te", "TL", "id", "iq", "id_ref", "iq_ref",
            "ia", "psi_r", "psi_hat", "v_mag", "sat")
    rec = {k: [] for k in keys}

    for k in range(int(round(t_end / dt))):
        t = k * dt

        # Kaam 1: naapo
        isa, isb, _, _ = motor.currents()
        wm = motor.x[4]

        # iq* kahan se aaye: seedha diya ya speed PI se
        if iq_ref_func is not None:
            iq_ref = iq_ref_func(t)
            n_ref = 0.0
        else:
            n_ref = speed_ref_rpm(t)
            iq_ref = pi_w.update(n_ref * RPM - wm, dt)

        # Kaam 2: jhoole se dekho
        i_d, i_q = park(isa, isb, theta)

        # Kaam 3: flux ka andaaza + slip + jhoole ki speed
        psi_hat += dt * (Lm * i_d - psi_hat) / tau_r
        w_sl = Lm * iq_ref / (tau_r * max(psi_hat, 0.05))
        w_e = p * wm + w_sl

        # Kaam 4: current PI + decoupling
        vd = pi_d.update(id_ref - i_d, dt) - w_e * sigLs * i_q
        vq = pi_q.update(iq_ref - i_q, dt) + w_e * (sigLs * i_d + (Lm / Lr) * psi_hat)

        # Kaam 5: wapas zameen par, motor ko voltage do
                # Kaam 5: limit -> wapas zameen par -> SVPWM -> inverter voltage
        vd, vq, sat = limit_circle(vd, vq, vmax)          # inverter ki hadd
        va_ref, vb_ref = inv_park(vd, vq, theta)
        da, db, dc = mod(va_ref, vb_ref, Vdc)              # 6 switches ki duty
        van, vbn, vcn = average_phase_voltages(da, db, dc, Vdc)
        va, vb = clarke(van, vbn, vcn)                     # motor ko asli voltage
        TL = load_torque(t)

        rec["t"].append(t); rec["speed"].append(wm / RPM); rec["ref"].append(n_ref)
        rec["Te"].append(motor.torque()); rec["TL"].append(TL)
        rec["id"].append(i_d); rec["iq"].append(i_q)
        rec["id_ref"].append(id_ref); rec["iq_ref"].append(iq_ref)
        rec["ia"].append(isa)
        rec["psi_r"].append(math.hypot(motor.x[2], motor.x[3]))
        rec["psi_hat"].append(psi_hat)
        rec["v_mag"].append(math.hypot(va, vb))
        rec["sat"].append(sat)


        motor.step(va, vb, TL, dt)
        theta += w_e * dt

    return rec
