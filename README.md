# Field-Oriented Control of an Induction Motor Drive with SVPWM

Simulation of a complete variable-speed drive for a **4 kW, 400 V, 50 Hz, 4-pole induction motor**, built from scratch in Python. It uses **indirect rotor-flux-oriented control (FOC)** with **space vector PWM (SVPWM)** and is compared with conventional **V/f control**.

## Key results

| Test (rated load step, 26.7 N·m) | V/f control | FOC + SVPWM |
| --- | --- | --- |
| Speed under rated load (reference 1400 rpm) | 1334.7 rpm | **1400.0 rpm** |
| Steady-state speed error | 65 rpm | **0 rpm** |
| Lowest speed after load step | 1273.9 rpm | 1323.1 rpm |

| Modulation (same 600 V DC link) | SPWM | SVPWM |
| --- | --- | --- |
| Speed under rated load | 1346.2 rpm (voltage-limited) | **1400.0 rpm** |
| Maximum phase voltage (linear range) | Vdc/2 = 300 V | Vdc/√3 = 346 V (+15.5%) |

- **Model validation:** in a direct-on-line start, the simulated full-load speed is 1434.5 rpm against the 1430 rpm nameplate value.
- **Decoupling:** a step in iq produces torque in about 2 ms while the rotor flux stays constant.

## How it works

```
Speed reference ─► Speed PI ─► iq*  ┐
                       id* (flux) ──┤─► Current PI (d, q) ─► Inverse Park ─► SVPWM ─► Inverter ─► Motor
                                    │                                                          │
        id, iq ◄── Park ◄── Clarke ◄─────────── measured currents ◄──────────────────────────┘
        θ = ∫(p·ωm + ωslip),   ωslip = Lm·iq / (τr·ψr)
```

1. **Clarke and Park transforms** convert the three-phase currents into two DC quantities in a frame rotating with the rotor flux.
2. In this frame, **id controls flux** and **iq controls torque**, like a separately excited DC motor.
3. **Indirect FOC** finds the rotor flux angle from measured speed plus calculated slip speed.
4. Two current PI loops (400 Hz) with decoupling feed-forward generate the voltage; a speed PI loop (30 Hz) generates iq*.
5. **SVPWM** converts the voltage reference into duty cycles for the six inverter switches.

## Motor parameters

| Parameter | Value |
| --- | --- |
| Rated power, voltage, frequency | 4 kW, 400 V, 50 Hz |
| Poles, rated speed, rated torque | 4, 1430 rpm, 26.7 N·m |
| Rs, Rr | 1.405 Ω, 1.395 Ω |
| Lls = Llr, Lm | 5.839 mH, 172.2 mH |
| J, B | 0.0131 kg·m², 0.002985 N·m·s |
| DC link | 600 V |

## Results

### Model validation: direct-on-line start
![DOL start](results/fig1_dol_start.png)

### FOC decoupling of flux and torque
![FOC decoupling](results/fig2_foc_decoupling.png)

### V/f vs FOC under a rated load step
![V/f vs FOC](results/fig3_vf_vs_foc.png)

### SVPWM vs SPWM with the same DC link
![SVPWM vs SPWM](results/fig4_svpwm_vs_spwm.png)

### Sensitivity to rotor resistance
![Rr detuning](results/fig5_rr_detuning.png)

Indirect FOC depends on the rotor time constant. With a ±20% error in rotor resistance, the rotor flux at full load moved from 0.900 Wb to between 0.737 and 1.002 Wb. This is why industrial drives estimate rotor resistance online.

## Run it

```bash
pip install -r requirements.txt
python run_all.py
```

Figures are saved in `results/` and the numbers in `results/summary.txt`.

## Project structure

```
imdrive/
  params.py       motor parameters
  transforms.py   Clarke, Park and inverse Park transforms
  machine.py      induction motor model (alpha-beta frame, RK4 integration)
  controllers.py  PI controller with anti-windup
  modulation.py   SVPWM (sector method and min-max method), SPWM
  simulate.py     V/f drive and FOC drive
run_all.py        runs all experiments and saves the figures
test_step*.py     step-by-step tests used while building the project
```

## Limitations

- Linear magnetics (no saturation) and ideal sensors.
- The inverter is modelled by its average voltage over each switching period; dead time and device losses are not included.
- V/f control uses an ideal sinusoidal supply.

## Author

Prince Kumar, B.Tech Electrical Engineering, NIT Silchar