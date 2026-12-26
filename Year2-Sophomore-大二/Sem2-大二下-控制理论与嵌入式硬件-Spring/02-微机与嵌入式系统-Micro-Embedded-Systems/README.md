# Rebuilding the STM32F746 labs

The five projects from `2lunxvn` through `6SmartGate` share drivers, startup code and linker scripts. To assemble complete project folders, run [export_f746.py](export_f746.py) here with Python 3.9 or later. Choose a new directory outside this repository under an existing parent.

```powershell
python .\export_f746.py "$env:TEMP\f746-labs"
```

Import the exported folders into a fresh STM32CubeIDE workspace with **File → Import → Existing Projects into Workspace**. Select the project and build it using the included sources. The original configuration targets the STM32F746NGHx with STM32CubeIDE 1.18.0, CubeMX 6.14.0 and STM32Cube FW_F7 V1.17.2. Code regeneration and separate SDK downloads are unnecessary.

The exporter uses only files in this course. It takes common F746 support from `1LED`, the runtime stubs and shared UART files from `2lunxvn`, and the matching DMA and interrupt files for `5DMAreceive` from `4DMAcode`. Only the generic CMSIS headers and their license come from `7Project`. Each project keeps its own configuration and `main.c`, including the [maintained DMA echo](5DMAreceive-串口DMA接收/README.md). Archived `Debug/` outputs are excluded.
