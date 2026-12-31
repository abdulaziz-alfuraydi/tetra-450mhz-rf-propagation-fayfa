# Tactical TETRA 450 MHz RF Propagation Analysis (`Fayfa Mountains` — `CloudRF / ITM` + `Python`)

[![TETRA 450 MHz CI](https://github.com/abdulaziz-alfuraydi/tetra-450mhz-rf-propagation-fayfa/actions/workflows/ci.yml/badge.svg)](https://github.com/abdulaziz-alfuraydi/tetra-450mhz-rf-propagation-fayfa/actions/workflows/ci.yml)

**Author:** Abdulaziz Mohammed Alfuraydi — B.Sc. Electrical Engineering (Communications & Electronics), Majmaah University (Expected Jan 2027)  
**Stack:** `CloudRF (Longley-Rice ITM)` · `Python (NumPy, Matplotlib)` · `UHF 450 MHz` · `ITU-R P.526`

![450 MHz TETRA Link Budget & Terrain Diffraction](docs/tetra_450mhz_link_budget.png)

---

## 1. Engineering Objective

Evaluates UHF **`450 MHz`** tactical TETRA coverage over rugged mountainous topography (**Fayfa Mountains, Saudi Arabia**) combining **CloudRF Longley-Rice Irregular Terrain Model (`ITM`)** simulations with an independent Python link-budget and **ITU-R P.526** knife-edge diffraction calculator.

**Key Engineering Takeaway:** In steep alpine/mountain topography, ridge shadowing easily introduces **`25–45+ dB`** of diffraction attenuation. Quadrupling base-station transmit power (`25 W → 100 W`) recovers only **`+6.02 dB`**—demonstrating quantitatively why **strategic ridge-top repeater placement** dramatically outperforms raw transmit-power scaling.

---

## 2. Verified Hardware & Link-Budget Parameters

| Parameter | Value | Unit / Notes |
| :--- | :---: | :--- |
| **Operating Frequency** | `450.0` | `MHz` (`λ = 0.6662 m`) |
| **Base-Station TX Power** | `25` | `W` (`+43.98 dBm`) |
| **Base Antenna Gain & Height** | `+6.0` | `dBi` omnidirectional at `15 m AGL` |
| **Coaxial Feeder Loss (`LMR-400`)** | `1.32` | `dB` |
| **Effective Isotropic Radiated Power (`EIRP`)** | **`+48.66`** | `dBm` |
| **Handheld RX Sensitivity** | `-105.0` | `dBm` (`0 dBi` portable reference) |
| **Maximum Allowable Path Loss (`MAPL`)** | **`153.66`** | `dB` *(basic link budget before fade/body/clutter margins)* |
| **First Fresnel Radius `F1` (`10 km` midpoint)** | `40.81` | `m` (`60%` clearance = `24.49 m`) |

*Scope Note:* The Python script verifies free-space path loss and single-edge **`ITU-R P.526`** diffraction analytically, whereas rugged multi-ridge terrain over Fayfa is evaluated using **`CloudRF` Longley-Rice `ITM`**.

---

## 3. Quick Start

```bash
pip install -r requirements.txt
python scripts/tetra_450mhz_link_budget.py
python -m unittest discover -s tests -v
```
