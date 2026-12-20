# USART1 DMA echo

[Current source](Core/Src/main.c) · [Callback regression](../../../../tests/test_dma_echo.py)

The maintained source separates receive and transmit buffers and retries failed receive setup in the main loop. Use the matching STM32 HAL project to rebuild it. The files under `Debug/`, including `5DMAreceive.elf` and `5DMAreceive.list`, preserve an earlier build with a shared buffer and no retry loop. They do not reproduce the current source.
