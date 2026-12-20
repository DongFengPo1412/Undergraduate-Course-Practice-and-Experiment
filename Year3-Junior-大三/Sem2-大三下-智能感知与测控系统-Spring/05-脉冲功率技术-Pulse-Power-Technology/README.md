# Academic Portfolio: Pulse Power Technology (脉冲电源)

This directory contains the academic portfolio for the **Pulse Power Technology (脉冲电源)** course at University of Electronic Science and Technology of China (UESTC). It includes core power electronics simulation models (PLECS), schematic/PCB design files for an Automated External Defibrillator (AED), relevant chip datasheets, slides, and three comprehensive academic reports.

## Student Information
- **Name**: 刘超然 (Chao-Ran Liu)
- **Department**: School of Automation Engineering (自动化工程学院)
- **Major**: Automation (自动化)

---

## Directory Structure

```text
05-脉冲功率技术-Pulse-Power-Technology/
├── Projects-脉冲电源工程/
├── Reports-实验与课设报告/
├── Simulation-脉冲放电仿真/
└── README.md
```

---

## Task Details & Project Descriptions

### Task 1: Flyback Converter Charger Design & Simulation
- **File**: `Projects-脉冲电源工程/flyback.plecs`
- **Methodology**:
  - Analyzes single-ended Flyback topology in continuous conduction mode (CCM) and discontinuous conduction mode (DCM).
  - Implements a constant power charging strategy to pump voltage into a $100\mu\text{F}$ capacitor from 0V to 1500V.
  - Designs a Resistor-Capacitor-Diode (RCD) snubber circuit to clamp the high-voltage transient spike induced by transformer leakage inductance:
    $$P_{\text{sn}} = \frac{1}{2} L_{\text{leak}} I_{\text{peak}}^2 f_s \cdot \frac{V_{\text{clamp}}}{V_{\text{clamp}} - n V_o}$$

### Task 2: Push-Pull Converter & DC Bias Correction
- **File**: `Projects-脉冲电源工程/推挽1-Item.plecs` and `Projects-脉冲电源工程/推挽2-Item.plecs`
- **Methodology**:
  - Investigates DC magnetization bias in double-ended push-pull topologies caused by asymmetric switching timings.
  - Deploys a closed-loop PI bias correction loop using differential peak current sensing to balance Volt-second products.
  - Integrates an RC snubber network to protect switches against drain-source transient overvoltages.

### Task 3: Medical High-Voltage Pulse (AED) Hardware Circuit Design
- **File**: `Projects-脉冲电源工程/AED.eprj2`, `Projects-脉冲电源工程/MCP14A0902.pdf` and `Projects-脉冲电源工程/sn74aup1t97.pdf`
- **Methodology**:
  - Designs hardware circuit schematics in EasyEDA Pro for a portable defibrillator (AED) charging and pulse generating board.
  - Features the **MCP14A0902** gate driver offering 9A peak source/sink current to minimize switching losses.
  - Incorporates the **SN74AUP1T97** configurable logic gate to implement a hardware-level interlock protection mechanism, generating a $1.5\mu\text{s}$ dead-time between high-side and low-side IGBTs to prevent bridge shoot-through.
  - The PLECS coursework examines a biphasic truncated exponential (BTE) discharge waveform.
