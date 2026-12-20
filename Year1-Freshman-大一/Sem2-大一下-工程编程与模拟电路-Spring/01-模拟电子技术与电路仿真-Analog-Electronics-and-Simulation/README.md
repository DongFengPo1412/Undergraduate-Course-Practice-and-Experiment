# Academic Portfolio: Analog Electronics & Simulation (模拟电子技术仿真)

This directory contains the academic portfolio for the **Analog Electronics & Simulation (模拟电子技术仿真)** course at University of Electronic Science and Technology of China (UESTC). It includes Multisim simulation models (.ms14) and three formatted experimental reports with waveforms and analyses.

## Student Information
- **Name**: 刘超然 (Chao-Ran Liu)
- **Department**: School of Automation Engineering (自动化工程学院)
- **Major**: Automation (自动化)

---

## Directory Structure

```text
01-模拟电子技术与电路仿真-Analog-Electronics-and-Simulation/
├── Reports-实验报告/
├── Simulation-Homework-仿真作业/
├── Waveforms-电路仿真测试波形-Simulation-Waveforms/
└── README.md
```

---

## Task Details & Project Descriptions

### Task 4: Common-Drain Amplifier Simulation
- **File**: `Simulation-Homework-仿真作业/Homework-平时仿真作业工程-Simulation-Homework-Projects/设计1-Design01-设计1.ms14`
- **Report**: `Reports-实验报告/Task4_Common_Drain_Amplifier_Simulation_Report.pdf`
- **Methodology**:
  - Implements a common drain FET amplifier circuit.
  - Tests circuit performance under different input sine wave amplitudes ($50\text{mV}_{\text{pk}}$, $500\text{mV}_{\text{pk}}$, $2000\text{mV}_{\text{pk}}$) at a frequency determined by student ID.
  - Analyzes voltage magnification gain $A_{ui}$ and verifies that the output voltage tracks the input in phase with a gain slightly less than 1 ($\approx 1$).

### Task 5: Differential & Integrated Op-Amp Simulation
- **File**: `Simulation-Homework-仿真作业/Homework-平时仿真作业工程-Simulation-Homework-Projects/设计2-Design02-设计2.ms14`
- **Report**: `Reports-实验报告/Task5_Differential_and_OpAmp_Simulation_Report.pdf`
- **Methodology**:
  - Analyzes differential amplifications (differential gain, common-mode rejection ratio CMRR).
  - Employs integrated operational amplifiers (Op-Amps) to design standard inverting/non-inverting and summing math operators.

### Task 6: Waveform Generator & Active Low-pass Filter Simulation
- **File**: `Simulation-Homework-仿真作业/Homework-平时仿真作业工程-Simulation-Homework-Projects/设计3-Design03-设计3.ms14`
- **Report**: `Reports-实验报告/Task6_Waveform_Generator_and_Filter_Simulation_Report.pdf`
- **Methodology**:
  - Models square/triangular waveform generators using comparator and integrator Op-Amp stages.
  - Designs a second-order active low-pass filter (LPF) to smooth out high-frequency noise and shape output waveforms.
