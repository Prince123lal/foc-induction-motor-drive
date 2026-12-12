"""Motor ke parameters (nameplate data)."""
from dataclasses import dataclass
import math


@dataclass
class MotorParams:
    P_rated: float = 4000.0     # Watt, rated power
    V_ll: float = 400.0         # Volt, line-to-line (rms)
    f_rated: float = 50.0      # Hz, supply frequency
    p: int = 2                  # pole PAIRS (4 pole = 2 pair)
    n_rated: float = 1430.0     # rpm, full load speed
    Rs: float = 1.405           # ohm, stator resistance
    Rr: float = 1.395           # ohm, rotor resistance
    Lls: float = 0.005839       # H, stator leakage inductance
    Llr: float = 0.005839       # H, rotor leakage inductance
    Lm: float = 0.1722          # H, magnetising inductance
    J: float = 0.0131           # kg m^2, rotor inertia
    B: float = 0.002985         # N m s, friction


    @property
    def n_sync(self):
        """Synchronous speed (rpm) = 60 * f / p"""
        return 60 * self.f_rated / self.p

    @property
    def slip_rated(self):
        """Slip = (Ns - N) / Ns"""
        return (self.n_sync - self.n_rated) / self.n_sync

    @property
    def T_rated(self):
        """Rated torque (N·m) = Power / angular speed"""
        w_m = self.n_rated * 2 * math.pi / 60      # rpm -> rad/s
        return self.P_rated / w_m

    @property
    def V_phase_peak(self):
        """Phase voltage ka peak = V_ll * sqrt(2) / sqrt(3)"""
        return self.V_ll * math.sqrt(2) / math.sqrt(3)

    
    @property
    def Ls(self):
        """Stator total inductance = Lls + Lm"""
        return self.Lls + self.Lm

    @property
    def Lr(self):
        """Rotor total inductance = Llr + Lm"""
        return self.Llr + self.Lm

    @property
    def tau_r(self):
        """Rotor time constant = Lr / Rr (seconds)"""
        return self.Lr / self.Rr