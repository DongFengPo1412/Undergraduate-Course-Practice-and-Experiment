# Automatic Control Principles (自动控制原理)

This repository contains the academic portfolio for the course **Automatic Control Principles (自动控制原理)**, completed by **Chaoran Liu (刘超然)**. 

The portfolio covers comprehensive simulation labs in MATLAB/Simulink and physical hardware experiments on control system performance analysis, compensator design, and real-time control applications (e.g., Inverted Pendulum PID control).

---

## Portfolio Directory Structure

```
01-自动控制原理-Automatic-Control-Principles/
├── Simulation-Labs-系统仿真实验/
│   ├── Source-源码-src/               # MATLAB scripts and Simulink models
│   └── Reports-仿真实验报告/          # Reports 1–4
└── Physical-Labs-硬件物理实验/
    ├── Source-源码-src/               # Inverted_Pendulum_PID_Design.m
    ├── Part01-典型环节模拟物理实验-Typical-Elements-Physical-Lab/
    └── Part02-倒立摆PID与频域校正实验-Inverted-Pendulum-PID-Lab/
```

---

## 1. Simulation Labs (自控仿真实验)

The simulation part consists of four structured experiments focusing on modeling, classical control analysis, and discrete-time implementation using MATLAB and Simulink.

### [Lab 1: Time-Domain Analysis & System Modeling](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab1_Time_Domain_Analysis.m)
*   **Concepts**: Modeling systems using Zero-Pole-Gain (ZPK) and Transfer Functions (TF); system interconnections (series, parallel, feedback); transient step and impulse responses for first-order and second-order systems; poles analysis and steady-state error of high-order systems.
*   **MATLAB Script**: [Lab1_Time_Domain_Analysis.m](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab1_Time_Domain_Analysis.m)
*   [System modeling (PDF)](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Reports-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/2023060904025-%E5%88%98%E8%B6%85%E7%84%B6-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A1-Lab-Report-Lab-Report-Simulation-Simulation-Lab.pdf)

### [Lab 2: Root Locus Analysis & Loop Gain Control](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab2_Root_Locus_Analysis.m)
*   **Concepts**: Plotting open-loop poles/zeros configuration and root loci; studying closed-loop system stability, damping ratio, natural frequency, and transient response (overshoot, settling time) as the open-loop gain $K$ varies.
*   **MATLAB Script**: [Lab2_Root_Locus_Analysis.m](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab2_Root_Locus_Analysis.m)
*   [System dynamics and root locus (PDF)](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Reports-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/2023060904025-%E5%88%98%E8%B6%85%E7%84%B6-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A2-Lab-Report-Lab-Report-Simulation-Simulation-Lab.pdf)

### [Lab 3: Frequency-Domain Analysis & Series Lead Compensator Design](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab3_Frequency_Response_Correction.m)
*   **Concepts**: Bode plots, Nyquist stability criterion, phase margin (PM), gain margin (GM). Designing a series lead compensator to satisfy transient overshoot ($\le 25\%$), settling time ($T_s \le 0.7\text{s}$), and velocity error coefficient ($K_v \ge 12$).
*   **MATLAB Script**: [Lab3_Frequency_Response_Correction.m](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab3_Frequency_Response_Correction.m)
*   [Frequency-domain analysis (PDF)](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Reports-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/2023060904025-%E5%88%98%E8%B6%85%E7%84%B6-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A3-Lab-Report-Lab-Report-Simulation-Simulation-Lab.pdf)

### [Lab 4: Continuous and Discrete Simulink Models](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab4_Digital_Control_System.slx)
*   **Models** — The continuous model compares compensated and uncompensated loops. The digital model pairs a discrete controller with a continuous inverted-pendulum plant.
*   **Simulink Models**: 
    *   [Continuous_System_Loop.slx](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Continuous_System_Loop.slx) - Continuous loop simulation.
    *   [Lab4_Digital_Control_System.slx](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Lab4_Digital_Control_System.slx) - Discrete transfer function with a continuous plant.
*   [Simulink simulation and compensation (PDF)](Simulation-Labs-%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C/Reports-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/2023060904025-%E5%88%98%E8%B6%85%E7%84%B6-%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A4-Lab-Report-Lab-Report-Simulation-Simulation-Lab.pdf)

---

## 2. Physical & Hardware Labs (自控物理实验)

The three lab reports document inverted-pendulum experiments on parameter estimation, stability and compensation.

### Physical Lab 1: Inverted Pendulum Parameter Testing and Time-Domain Analysis
*   [Parameter testing and time-domain response (PDF)](Physical-Labs-%E7%A1%AC%E4%BB%B6%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/Part01-%E5%85%B8%E5%9E%8B%E7%8E%AF%E8%8A%82%E6%A8%A1%E6%8B%9F%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C-Typical-Elements-Physical-Lab/%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Dir/%E5%85%B8%E5%9E%8B%E7%8E%AF%E8%8A%82%E6%A8%A1%E6%8B%9F%E5%8F%8A%E9%98%B6%E8%B7%83%E5%93%8D%E5%BA%94%E6%B5%8B%E8%AF%95%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Typical-Elements-Step-Response-%E5%88%98%E8%B6%85%E7%84%B6-2023060904025.pdf)

### Physical Lab 2: Inverted Pendulum PID Control Design
*   **Description**: PID parameter design and root-locus tuning for stabilizing a linear inverted pendulum. The open-loop transfer function of the pendulum is unstable:
    $$G_0(s) = \frac{\Theta(s)}{U(s)} = \frac{2.9586}{s^2 - 28.9941}$$
    The script places a conjugate pair of zeros at $s = -6 \pm 6j$ and sets the gain to $K = 15.0$.
*   **MATLAB Code**: [Inverted_Pendulum_PID_Design.m](Physical-Labs-%E7%A1%AC%E4%BB%B6%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/Source-%E6%BA%90%E7%A0%81-src/Inverted_Pendulum_PID_Design.m)
*   [Stability and PID control (PDF)](Physical-Labs-%E7%A1%AC%E4%BB%B6%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/Part02-%E5%80%92%E7%AB%8B%E6%91%86PID%E4%B8%8E%E9%A2%91%E5%9F%9F%E6%A0%A1%E6%AD%A3%E5%AE%9E%E9%AA%8C-Inverted-Pendulum-PID-Lab/%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Dir/%E5%80%92%E7%AB%8B%E6%91%86%E7%B3%BB%E7%BB%9F%E7%A8%B3%E5%AE%9A%E6%80%A7%E4%B8%8EPID%E6%8E%A7%E5%88%B6%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Inverted-Pendulum-PID-Control-%E5%88%98%E8%B6%85%E7%84%B6-2023060904025.pdf)

### Physical Lab 3: Inverted Pendulum Frequency-Domain Compensation
*   [Frequency-domain compensation (PDF)](Physical-Labs-%E7%A1%AC%E4%BB%B6%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C/Part02-%E5%80%92%E7%AB%8B%E6%91%86PID%E4%B8%8E%E9%A2%91%E5%9F%9F%E6%A0%A1%E6%AD%A3%E5%AE%9E%E9%AA%8C-Inverted-Pendulum-PID-Lab/%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Dir/%E5%80%92%E7%AB%8B%E6%91%86%E6%8E%A7%E5%88%B6%E7%B3%BB%E7%BB%9F%E9%A2%91%E5%9F%9F%E6%A0%A1%E6%AD%A3%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Frequency-Domain-Correction-%E5%88%98%E8%B6%85%E7%84%B6-2023060904025.pdf)

---

## Key Highlights of Designs
1.  **PID controller** — The chosen gain gives $K_p = 180$, $K_i = 1080$ and $K_d = 15$. The script computes closed-loop poles and plots the impulse response.
2.  **Lead compensator** — The design script estimates a desired pole pair from the overshoot and settling-time targets and plots the compensated step response. The velocity error coefficient is a design target.
