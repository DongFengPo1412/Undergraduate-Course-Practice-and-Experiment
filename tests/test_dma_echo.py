"""Run the archived UART callbacks against an asynchronous HAL stub.

Usage: python tests/test_dma_echo.py --clang <clang> --sysroot <wasm sysroot>
Requires wasm-ld, the C headers from the sysroot, and Node.js.
"""
import argparse
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
MAIN = next(ROOT.glob("Year2*/*/02-*/5DMAreceive-*/Core/Src/main.c"))

STUB = r"""
#include <stdint.h>
#include <string.h>
void *memcpy(void *dst, const void *src, size_t count) {
    unsigned char *out = dst;
    const unsigned char *in = src;
    for (size_t i=0; i<count; ++i) out[i] = in[i];
    return dst;
}
#define USART1 1
#define HAL_OK 0
#define HAL_UART_STATE_READY 0
#define HAL_UART_STATE_BUSY_TX 1
#define GPIO_PIN_SET 1
#define GPIO_PIN_RESET 0
#define __HAL_DMA_DISABLE_IT(handle, mask) (++disabled)
#define HAL_GPIO_WritePin(port,pin,value) (led = (value))
typedef int GPIO_PinState;
typedef int DMA_HandleTypeDef;
typedef struct { int Instance, gState; } UART_HandleTypeDef;
UART_HandleTypeDef huart1 = { USART1, HAL_UART_STATE_READY };
static uint8_t *tx;
static unsigned size, disabled, led, fail_tx, fail_rx;
static int HAL_UART_Transmit_DMA(UART_HandleTypeDef *uart, uint8_t *src, uint16_t count) {
    if (fail_tx || uart->gState != HAL_UART_STATE_READY) return 1;
    tx = src; size = count; uart->gState = HAL_UART_STATE_BUSY_TX;
    return HAL_OK;
}
static int HAL_UART_Receive_DMA(UART_HandleTypeDef *u, uint8_t *data, uint16_t count) {
    for (int i=0; i<count; ++i) data[i] = 0;
    return fail_rx;
}
#define HAL_UARTEx_ReceiveToIdle_DMA HAL_UART_Receive_DMA
"""

CHECK = r"""
static void finish(void) {
    huart1.gState = HAL_UART_STATE_READY;
    HAL_UART_TxCpltCallback(&huart1);
}
int run_tests(void) {
    receiveData[0] = 1; receiveData[49] = 2;
    HAL_UARTEx_RxEventCallback(&huart1, 50);
    if (size != 50 || tx[0] != 1 || tx[49] != 2 || tx == receiveData) return 1;
    receiveData[0] = 3;
    HAL_UARTEx_RxEventCallback(&huart1, 1);
    receiveData[0] = 4;
    HAL_UARTEx_RxEventCallback(&huart1, 1);
    if (droppedEchoes != 1 || tx[0] != 1 || nextSize != 1) return 2;
    finish();
    if (size != 1 || tx[0] != 3 || nextSize != 0) return 3;
    finish();
    HAL_UARTEx_RxEventCallback(&huart1, 0);
    HAL_UARTEx_RxEventCallback(&huart1, 51);
    if (droppedEchoes != 3 || disabled != 5) return 4;
    fail_tx = fail_rx = 1;
    HAL_UARTEx_RxEventCallback(&huart1, 1);
    if (droppedEchoes != 4 || receiveErrors != 1 || disabled != 5) return 5;
    fail_tx = fail_rx = 0;
    receiveData[0] = 'G'; receiveData[1] = '1';
    HAL_UART_RxCpltCallback(&huart1);
    if (led != 1 || tx[0] != 'G' || tx[1] != '1') return 6;
    HAL_UARTEx_RxEventCallback(&huart1, 1);
    huart1.gState = HAL_UART_STATE_READY;
    receiveData[0] = 42;
    HAL_UARTEx_RxEventCallback(&huart1, 1);
    if (tx[0] != 42 || nextSize || droppedEchoes != 5) return 7;
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clang", required=True)
    parser.add_argument("--sysroot", required=True)
    args = parser.parse_args()
    source = MAIN.read_text(encoding="utf-8")
    sections = [source.split("/* USER CODE BEGIN " + name + " */")[1].split(
        "/* USER CODE END " + name + " */")[0] for name in ("PV", "0")]
    with tempfile.TemporaryDirectory() as tmp:
        c = Path(tmp) / "echo.c"
        wasm = Path(tmp) / "echo.wasm"
        c.write_text("\n".join([STUB, *sections, CHECK]), encoding="utf-8")
        subprocess.run([args.clang, "--target=wasm32", "--sysroot=" + args.sysroot,
                        "-O2", "-fno-builtin", "-nostdlib", "-Wl,--no-entry", "-Wl,--export=run_tests",
                        str(c), "-o", str(wasm)], check=True)
        subprocess.run(["node", "-e", "const m=new WebAssembly.Module(require('fs').readFileSync(process.argv[1]));"
                        "process.exit(new WebAssembly.Instance(m,{}).exports.run_tests())", str(wasm)], check=True)
    print("DMA echo callback checks passed")


if __name__ == "__main__":
    main()
