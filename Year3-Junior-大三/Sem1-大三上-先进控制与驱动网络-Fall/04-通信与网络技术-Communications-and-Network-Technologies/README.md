# Communications and Network Technologies (通信与网络技术)

This repository contains the academic portfolio for the course **Communications and Network Technologies (通信与网络技术)**, completed by **Chaoran Liu (刘超然)**. 

The portfolio covers core communications and computer network engineering designs across multiple layers of the OSI model: from physical layer modulation (BPSK/QPSK) and data link layer error control (CRC) to network layer routing (VMware) and transport layer packet analysis (Wireshark).

---

## Portfolio Directory Structure

```text
04-通信与网络技术-Communications-and-Network-Technologies/
├── Docs-参考资料-ToStudent/
├── Network-Labs-网络实验/
├── Reports-实验报告/
├── Simulation-Labs-通信系统仿真/
└── README.md
```

---

## 1. Communications Simulation Labs (物理层与数据链路层)

Run each script from its own folder in MATLAB with Simulink and Communications Toolbox. The scripts load the adjacent models and read the simulation results. The three sweeps were checked with R2023b.

### A. QPSK Digital Carrier Transmission
*   **Measurement** — The QPSK model compares integer symbols. The historical filename `QPSK_BER_Analysis.m` is retained, but the curve shows symbol error rate (SER). At one sample per symbol the script sets the active AWGN SNR from −10 to 10 dB in 2 dB steps. It disables the display sinks during the sweep without saving changes to the model.
*   **BPSK reference** — The separate `BPSKzijian.m` example uses the adjacent `T14_Sim_BPSK_5.slx` model and reports bit error rate (BER) against Eb/N0.
*   **Simulink Model**: [QPSK_Carrier_Transmission_Sim.slx](Simulation-Labs-%E9%80%9A%E4%BF%A1%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/src/QPSK_Carrier_Transmission_Sim.slx)
*   **MATLAB Script**: [QPSK_BER_Analysis.m](Simulation-Labs-%E9%80%9A%E4%BF%A1%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/src/QPSK_BER_Analysis.m)
*   **Report**: [Simulation_Lab_Report_1_Carrier_Transmission.pdf](Simulation-Labs-%E9%80%9A%E4%BF%A1%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/docs/Simulation_Lab_Report_1_Carrier_Transmission.pdf)

### B. CRC Link Layer Error Control Coding
*   **Configuration** — Both CRC blocks use the CRC-8 polynomial $x^8+x^5+x^4+1$ (`100110001`) with 16-bit input frames. The script sets the binary symmetric channel error probability from the theoretical 16-QAM BER and reports undetected errors as a fraction of all frames.
*   **Simulink Model**: [CRC_Error_Control_Sim.slx](Simulation-Labs-%E9%80%9A%E4%BF%A1%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/src/CRC_Error_Control_Sim.slx)
*   **MATLAB Script**: [CRC_Encoding_Decoding.m](Simulation-Labs-%E9%80%9A%E4%BF%A1%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/src/CRC_Encoding_Decoding.m)
*   **Report**: [Simulation_Lab_Report_2_CRC_Coding.pdf](Simulation-Labs-%E9%80%9A%E4%BF%A1%E7%B3%BB%E7%BB%9F%E4%BB%BF%E7%9C%9F/docs/Simulation_Lab_Report_2_CRC_Coding.pdf)

---

## 2. Computer Network Labs (网络层与传输层)

The network labs focus on real-world routing and transport layer protocol verification using virtualization and packet capturing.

### A. VMware Virtual Networking & Routing
*   **Concepts**: Creating private networks using VMware Workstation virtual machines. Configuring IP addresses, subnet masks, default gateways, and static routing tables across multi-hop networks.
*   **Verification**: Path diagnostics and connectivity testing using `ping`, `tracert` (traceroute), and `pathping` command-line tools.
*   **Report**: [Network_Lab_Report_3_VMware_Routing.pdf](Network-Labs-%E7%BD%91%E7%BB%9C%E5%AE%9E%E9%AA%8C/docs/Network_Lab_Report_3_VMware_Routing.pdf)
*   **Visual Proof**: Captured VM configs and route trace screenshots stored in [captures/](Network-Labs-%E7%BD%91%E7%BB%9C%E5%AE%9E%E9%AA%8C/src/captures).

### B. Wireshark TCP/UDP Transport Layer Packet Analysis
*   **Concepts**: Network packet sniffing on Ethernet interfaces. Parsing Ethernet II frames, IPv4 packet headers (checksum, TTL, protocol type), and TCP segment formats.
*   **Three-Way Handshake**: Capture and analysis of TCP session establishment:
    1.  `SYN` (synchronize sequence number)
    2.  `SYN-ACK` (synchronize acknowledgement)
    3.  `ACK` (acknowledgement)
*   **Four-Way Teardown**: Capture and analysis of TCP connection termination:
    1.  `FIN` (finished sending data)
    2.  `ACK` (acknowledge FIN)
    3.  `FIN` (receiver finishes sending data)
    4.  `ACK` (final acknowledge)
*   **Report**: [Network_Lab_Report_4_Wireshark_TCP_Analysis.pdf](Network-Labs-%E7%BD%91%E7%BB%9C%E5%AE%9E%E9%AA%8C/docs/Network_Lab_Report_4_Wireshark_TCP_Analysis.pdf)
*   **Visual Proof**: Wireshark frame grabs and sequence diagrams stored in [captures/](Network-Labs-%E7%BD%91%E7%BB%9C%E5%AE%9E%E9%AA%8C/src/captures).
