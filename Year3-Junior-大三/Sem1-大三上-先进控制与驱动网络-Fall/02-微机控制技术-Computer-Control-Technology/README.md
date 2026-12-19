# Computer Control Technology (计算机控制技术)

This repository contains the academic portfolio for the course **Computer Control Technology (计算机控制技术)**, completed by **Chaoran Liu (刘超然)**.

The portfolio showcases discrete-time control engineering designs, including **Digital PID Control Systems** and **Minimal Prototype (Deadbeat) Control Systems** modeled and simulated using MATLAB and Simulink.

---

## Portfolio Directory Structure

```
02-微机控制技术-Computer-Control-Technology/
├── Reports-实验报告/
│   ├── Z1.slx
│   ├── Z2.slx
│   └── untitled.slx
└── Simulation-Labs-控制系统仿真/docs/
    ├── Lab_Report_1_Digital_PID_Control.pdf
    └── Lab_Report_2_Deadbeat_Control.pdf
```

---

## 1. Digital PID Control System (数字 PID 控制)

In computer control systems, the analog PID controller is discretized into either positional (位置式) or incremental (增量式) PID algorithms.

### Mathematical Formulation
The discrete positional PID control law is represented as:
$$u(k) = K_p \left[ e(k) + \frac{T}{T_i} \sum_{j=0}^{k} e(j) + \frac{T_d}{T} (e(k) - e(k-1)) \right]$$
Where:
*   $u(k)$ is the control output at step $k$.
*   $e(k) = r(k) - y(k)$ is the system error.
*   $K_p$ is the proportional gain.
*   $T_i$ and $T_d$ are the integral and derivative time constants.
*   $T$ is the sampling period.

### Design and Analysis
[Z1.slx](Reports-%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/Z1.slx) combines proportional, discrete integral and difference paths with a 0.1 s zero-order hold and the plant $10/(s^2+3s+2)$.
Detailed analysis is provided in the report [Lab_Report_1_Digital_PID_Control.pdf](Simulation-Labs-%E6%8E%A7%E5%88%B6%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/docs/Lab_Report_1_Digital_PID_Control.pdf).

---

## 2. Minimal Prototype (Deadbeat) Control System (最少拍与无纹波控制)

Minimal prototype (deadbeat) control is a classic discrete design method. The objective is to design a digital controller $D(z)$ such that the system's closed-loop output tracks a specific reference input (step, ramp, etc.) without steady-state error in the minimum number of sampling periods.

### Mathematical Design and Discretization
Given the continuous-time control plant:
$$G(s) = \frac{10}{s(s+1)}$$
Under a zero-order hold (ZOH) with a sampling period of $T = 1\text{s}$, the pulse transfer function $G(z)$ is computed as:
$$G(z) = (1 - z^{-1}) \mathcal{Z}\left\{ \frac{10}{s^2(s+1)} \right\} = \frac{3.678 z + 2.644}{(z - 1)(z - 0.3679)}$$

### Deadbeat vs. Ripple-Free Deadbeat
1.  **Standard deadbeat control** targets the sampled tracking error. The continuous output may still deviate from the reference between samples.
2.  **Ripple-free deadbeat control** adds constraints on the control sequence to suppress intersample ripple. For a step input, the control signal must also settle after finitely many samples.

### Files
*   [Z2.slx](Reports-%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/Z2.slx) contains four discrete controllers for the plant above. [untitled.slx](Reports-%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/untitled.slx) includes two further configurations with 0.1 s holds.
*   **Simulation Report**: [Lab_Report_2_Deadbeat_Control.pdf](Simulation-Labs-%E6%8E%A7%E5%88%B6%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/docs/Lab_Report_2_Deadbeat_Control.pdf)

## Verification scope

The model descriptions follow the archived Simulink block settings. The reports document earlier experiments. The simulations have not been rerun for this review.
