# Motor Drives (电机拖动)

This repository contains the academic portfolio for the course **Motor Drives (电机拖动)**, completed by **Chaoran Liu (刘超然)**. 

The course covers MATLAB/Simulink models of separately excited DC motors and three-phase squirrel-cage induction motors. The archived bench report covers the DC motor.

---

## Portfolio Directory Structure

```
03-电机拖动与运动控制-Motor-Drives-and-Motion-Control/
├── Simulation-Labs-双闭环系统仿真/Source-仿真模型-src/
│   ├── DC_Motor_Open_Loop_Control.slx  (damaged archive copy)
│   ├── AC_Induction_Motor_Open_Loop_Control.slx
│   └── Motor_Mechanical_Characteristics_Plot.m
├── Simulation-Labs-仿真模型-Simulation-Models/
│   ├── dc1_op_unlinked_R2016a.slx
│   └── dc1_op_unlinked_R2016a_alt.slx
└── Reports-电机拖动实验报告/
    ├── Reports-电机拖动仿真实验报告-Motor-Simulation-Reports/
    └── Reports-物理实验报告/
```

---

## 1. Separately Excited DC Motor Control (他励直流电机控制)

The DC motor control focuses on steady-state mechanical characteristics and open-loop speed control modes.

### Mathematical Model
The speed-torque relationship of a separately excited DC motor is governed by:
$$n = \frac{U}{K_e \Phi} - \frac{R_a}{K_e K_T \Phi^2} T$$
Where:
*   $n$: Motor speed ($\text{r/min}$)
*   $U$: Armature voltage ($\text{V}$)
*   $R_a$: Armature resistance ($\Omega$)
*   $\Phi$: Excitation magnetic flux ($\text{Wb}$)
*   $T$: Electromagnetic torque ($\text{N}\cdot\text{m}$)
*   $K_e, K_T$: Back-EMF and torque constants

### Speed Control Modes
1.  **Armature Voltage Control (调压调速)**: Reducing voltage $U$ below rated voltage. The mechanical characteristic curves shift downward parallel to the original rated curve, maintaining a constant slope (no change in stiffness).
2.  **Field Weakening Control (弱磁调速)**: Reducing the excitation current (and hence flux $\Phi$) while keeping $U$ at rated. The no-load speed rises, and the slope of the curve increases, making the mechanical characteristics softer.

### Files
*   **DC machine models** (Simulink with Specialized Power Systems). Choose a copy by its saved release and open it in a separate working folder.
    *   R2023b — [dc1_op_unlinked_R2016a_alt.slx](Simulation-Labs-%E4%BB%BF%E7%9C%9F%E6%A8%A1%E5%9E%8B-Simulation-Models/dc1_op_unlinked_R2016a_alt.slx) — start here for the connected model.
    *   R2016a — [dc1_op_unlinked_R2016a.slx](Simulation-Labs-%E4%BB%BF%E7%9C%9F%E6%A8%A1%E5%9E%8B-Simulation-Models/dc1_op_unlinked_R2016a.slx) — wiring exercise with open ports, including the DC machine input.
*   **Load torque.** The R2016a model reads `TeN` from the MATLAB workspace. To reproduce the load setting in the R2023b copy, run `TeN = 20.46;` before starting the R2016a model. Both use the same five load multipliers. The R2023b copy already contains the numeric value.
*   **Archive note.** `DC_Motor_Open_Loop_Control.slx` contains only zero bytes. Its original contents are unavailable. The two models above are separate course files.
*   [DC motor simulation report (PDF)](Reports-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/Reports-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Motor-Simulation-Reports/%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%BB%BF%E7%9C%9F%E6%8A%A5%E5%91%8A%EF%BC%88%E4%B8%80%EF%BC%89-%E5%88%98%E8%B6%85%E7%84%B6-Report-Simulation.pdf)
*   [DC motor bench report (PDF)](Reports-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/Reports-%E7%89%A9%E7%90%86%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-%E5%88%98%E8%B6%85%E7%84%B6-%E7%9B%B4%E6%B5%81%E7%94%B5%E6%9C%BA%E5%AE%9E%E9%AA%8C-Lab-Report-Lab-Report.pdf)

---

## 2. Three-Phase Squirrel-Cage Induction Motor Control (三相鼠笼异步电机)

The AC motor control explores variable stator voltage control (定子降压调速) and the resulting mechanical speed-torque curves.

### Mathematical Characteristic
The electromagnetic torque is proportional to the square of the stator voltage $U_1$:
$$T = \frac{3 p U_1^2 R_2'}{s \omega_1 \left[ (R_1 + \frac{R_2'}{s})^2 + (X_1 + X_2')^2 \right]}$$
Where $s$ is the slip. Reducing $U_1$ significantly reduces the maximum torque ($T_m \propto U_1^2$), making the speed highly sensitive to load torque changes.

### MATLAB Data Analysis
The script [Motor_Mechanical_Characteristics_Plot.m](Simulation-Labs-%E5%8F%8C%E9%97%AD%E7%8E%AF%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/Source-%E4%BB%BF%E7%9C%9F%E6%A8%A1%E5%9E%8B-src/Motor_Mechanical_Characteristics_Plot.m) uses the user's simulation data to plot mechanical speed-torque curves under:
*   **Rated Voltage ($U_N$)**: Speed drops slightly from $1496\text{ r/min}$ (at $0.1T_N$) to $1464\text{ r/min}$ (at rated $T_N$).
*   **Half Voltage ($0.5U_N$)**: Speed drops significantly from $1484\text{ r/min}$ (at $0.1T_N$) down to $1256\text{ r/min}$ (at rated $T_N$), demonstrating a much softer mechanical characteristic.

### Files
*   **Simulink Model**: [AC_Induction_Motor_Open_Loop_Control.slx](Simulation-Labs-%E5%8F%8C%E9%97%AD%E7%8E%AF%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/Source-%E4%BB%BF%E7%9C%9F%E6%A8%A1%E5%9E%8B-src/AC_Induction_Motor_Open_Loop_Control.slx)
*   **Plotting Script**: [Motor_Mechanical_Characteristics_Plot.m](Simulation-Labs-%E5%8F%8C%E9%97%AD%E7%8E%AF%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/Source-%E4%BB%BF%E7%9C%9F%E6%A8%A1%E5%9E%8B-src/Motor_Mechanical_Characteristics_Plot.m)
*   [Induction motor simulation report (PDF)](Reports-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A/Reports-%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%BB%BF%E7%9C%9F%E5%AE%9E%E9%AA%8C%E6%8A%A5%E5%91%8A-Motor-Simulation-Reports/%E7%94%B5%E6%9C%BA%E6%8B%96%E5%8A%A8%E4%BB%BF%E7%9C%9F%E6%8A%A5%E5%91%8A%EF%BC%88%E4%BA%8C%EF%BC%89-%E5%88%98%E8%B6%85%E7%84%B6-Report-Simulation.pdf)
