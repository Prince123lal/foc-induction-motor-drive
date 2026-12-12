from imdrive.params import MotorParams

m = MotorParams()

print("Synchronous speed :", m.n_sync, "rpm")
print("Rated slip        :", round(m.slip_rated * 100, 2), "%")
print("Rated torque      :", round(m.T_rated, 2), "N·m")
print("Phase voltage peak:", round(m.V_phase_peak, 1), "V")