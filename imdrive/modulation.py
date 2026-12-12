"""SVPWM (do tarike) aur SPWM.

Duty cycle d = ek period mein upar wala switch kitni der ON rahe (0 se 1).
Leg ka average voltage = (d - 0.5) * Vdc.
"""
import math

SQRT3 = math.sqrt(3)


def svpwm_sector(v_alpha, v_beta, Vdc):
    """Textbook SVPWM: sector dhoondo, T1 T2 T0 nikaalo. Returns (da, db, dc, sector)."""
    mag = math.hypot(v_alpha, v_beta)                       # teer ki length
    ang = math.atan2(v_beta, v_alpha) % (2 * math.pi)       # teer ka angle (0..360)
    sector = min(int(ang // (math.pi / 3)) + 1, 6)          # 1 se 6
    theta = ang - (sector - 1) * math.pi / 3                # sector ke andar angle

    t1 = SQRT3 * mag / Vdc * math.sin(math.pi / 3 - theta)
    t2 = SQRT3 * mag / Vdc * math.sin(theta)
    if t1 + t2 > 1.0:                                       # zyada maanga to scale down
        s = t1 + t2
        t1, t2 = t1 / s, t2 / s
    t0 = 1.0 - t1 - t2

    # Har sector mein kaunsa leg kitni der ON (V1=100, V2=110, V3=010, V4=011, V5=001, V6=101)
    table = {
        1: (t1 + t2 + t0 / 2, t2 + t0 / 2, t0 / 2),
        2: (t1 + t0 / 2, t1 + t2 + t0 / 2, t0 / 2),
        3: (t0 / 2, t1 + t2 + t0 / 2, t2 + t0 / 2),
        4: (t0 / 2, t1 + t0 / 2, t1 + t2 + t0 / 2),
        5: (t2 + t0 / 2, t0 / 2, t1 + t2 + t0 / 2),
        6: (t1 + t2 + t0 / 2, t0 / 2, t1 + t0 / 2),
    }
    da, db, dc = table[sector]
    return da, db, dc, sector


def svpwm_minmax(v_alpha, v_beta, Vdc):
    """Shortcut SVPWM: min-max offset jodo. Returns (da, db, dc)."""
    va = v_alpha
    vb = -0.5 * v_alpha + SQRT3 / 2 * v_beta
    vc = -0.5 * v_alpha - SQRT3 / 2 * v_beta
    off = -(max(va, vb, vc) + min(va, vb, vc)) / 2
    return tuple(min(max(0.5 + (v + off) / Vdc, 0.0), 1.0) for v in (va, vb, vc))


def spwm(v_alpha, v_beta, Vdc):
    """Purana sine PWM (koi offset nahi). Returns (da, db, dc)."""
    va = v_alpha
    vb = -0.5 * v_alpha + SQRT3 / 2 * v_beta
    vc = -0.5 * v_alpha - SQRT3 / 2 * v_beta
    return tuple(min(max(0.5 + v / Vdc, 0.0), 1.0) for v in (va, vb, vc))


def average_phase_voltages(da, db, dc, Vdc):
    """Duties se motor ke phase voltages (average)."""
    a0, b0, c0 = (da - 0.5) * Vdc, (db - 0.5) * Vdc, (dc - 0.5) * Vdc
    vn = (a0 + b0 + c0) / 3            # motor ka neutral point
    return a0 - vn, b0 - vn, c0 - vn


def limit_circle(va, vb, vmax):
    """Teer ki length vmax se zyada ho to chhota kar do."""
    mag = math.hypot(va, vb)
    if mag > vmax:
        k = vmax / mag
        return va * k, vb * k, True
    return va, vb, False