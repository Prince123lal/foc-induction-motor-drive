from imdrive.params import MotorParams

m = MotorParams()

print("Rs =", m.Rs, "ohm   |  Rr =", m.Rr, "ohm")
print("Lm =", m.Lm, "H")
print("Ls =", round(m.Ls, 6), "H  |  Lr =", round(m.Lr, 6), "H")
print("Rotor time constant tau_r =", round(m.tau_r * 1000, 1), "ms")