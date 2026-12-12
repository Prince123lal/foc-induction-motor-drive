"""PI controller with output limit and anti-windup."""


class PI:
    def __init__(self, kp, ki, out_min, out_max):
        self.kp = kp                  # P ka gain
        self.ki = ki                  # I ka gain
        self.out_min = out_min        # output ki neeche ki limit
        self.out_max = out_max        # output ki upar ki limit
        self.integral = 0.0           # I ki "yaaddasht", shuru mein khaali

    def update(self, error, dt):
        """Galti do, output lo."""
        u = self.kp * error + self.integral          # P + I
        u_lim = min(max(u, self.out_min), self.out_max)   # limit lagao

        # Anti-windup: limit par atka ho to I mat badhao
        # (sirf tab badhao jab limit nahi lagi, ya galti wapas laane wali ho)
        if u == u_lim or error * (u - u_lim) < 0:
            self.integral += self.ki * error * dt

        return u_lim