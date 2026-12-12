"""Induction motor ka maths model (alpha-beta frame)."""


class InductionMachine:
    def __init__(self, m):
        # Motor ki values params se lo
        self.Rs, self.Rr = m.Rs, m.Rr
        self.Ls, self.Lr, self.Lm = m.Ls, m.Lr, m.Lm
        self.D = self.Ls * self.Lr - self.Lm ** 2
        self.p, self.J, self.B = m.p, m.J, m.B
        # Motor ka haal: [psi_s_alpha, psi_s_beta, psi_r_alpha, psi_r_beta, speed]
        self.x = [0.0, 0.0, 0.0, 0.0, 0.0]

    def currents(self, x=None):
        """Rule 3: flux se current nikalo."""
        psa, psb, pra, prb, _ = self.x if x is None else x
        isa = (self.Lr * psa - self.Lm * pra) / self.D
        isb = (self.Lr * psb - self.Lm * prb) / self.D
        ira = (self.Ls * pra - self.Lm * psa) / self.D
        irb = (self.Ls * prb - self.Lm * psb) / self.D
        return isa, isb, ira, irb

    def torque(self, x=None):
        """Rule 4: torque."""
        x = self.x if x is None else x
        isa, isb, _, _ = self.currents(x)
        return 1.5 * self.p * (x[0] * isb - x[1] * isa)

    def _deriv(self, x, va, vb, TL):
        """Har cheez kitni tezi se badal rahi hai (Rule 1, 2, 5)."""
        psa, psb, pra, prb, wm = x
        isa, isb, ira, irb = self.currents(x)
        we = self.p * wm                          # rotor ki electrical speed
        dpsa = va - self.Rs * isa                 # Rule 1
        dpsb = vb - self.Rs * isb
        dpra = -self.Rr * ira - we * prb          # Rule 2
        dprb = -self.Rr * irb + we * pra
        Te = self.torque(x)
        dwm = (Te - TL - self.B * wm) / self.J    # Rule 5 (Newton)
        return (dpsa, dpsb, dpra, dprb, dwm)

    def step(self, va, vb, TL, dt):
        """Ek chhota kadam aage (RK4: 4 baar jhaanko, average lo)."""
        x = self.x
        k1 = self._deriv(x, va, vb, TL)
        x2 = [x[i] + 0.5 * dt * k1[i] for i in range(5)]
        k2 = self._deriv(x2, va, vb, TL)
        x3 = [x[i] + 0.5 * dt * k2[i] for i in range(5)]
        k3 = self._deriv(x3, va, vb, TL)
        x4 = [x[i] + dt * k3[i] for i in range(5)]
        k4 = self._deriv(x4, va, vb, TL)
        self.x = [x[i] + dt / 6.0 * (k1[i] + 2 * k2[i] + 2 * k3[i] + k4[i])
                  for i in range(5)]