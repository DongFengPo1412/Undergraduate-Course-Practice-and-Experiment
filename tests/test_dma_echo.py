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
typedef struct { uint32_t CR3; } Usart;
static Usart port;
#define USART1 (&port)
#define USART_CR3_DMAR 64
#define HAL_UART_STATE_BUSY_RX 2
#define HAL_DMA_STATE_READY 0
#define HAL_DMA_STATE_BUSY 1
#define HAL_DMA_STATE_ABORT 2
#define __HAL_UART_SEND_REQ(handle, req) (++flushes)
#define __HAL_UART_CLEAR_FLAG(handle, flags) (++clears)
typedef int HAL_StatusTypeDef;
static uint32_t tick, mask, attempts, length, flushes, clears, aborts;
static uint32_t HAL_GetTick(void) { return tick; }
static uint32_t __get_PRIMASK(void) { return mask; }
static void __disable_irq(void) { mask = 1; }
static void __set_PRIMASK(uint32_t m) { mask = m; }
#define HAL_OK 0
#define HAL_UART_STATE_READY 0
#define HAL_UART_STATE_BUSY_TX 1
#define GPIO_PIN_SET 1
#define GPIO_PIN_RESET 0
#define __HAL_DMA_DISABLE_IT(handle, mask) (++disabled)
#define HAL_GPIO_WritePin(port,pin,value) (led = (value))
typedef int GPIO_PinState;
typedef struct { int State; } DMA_HandleTypeDef;
DMA_HandleTypeDef hdma_usart1_rx, hdma_usart1_tx;
typedef struct { Usart *Instance; int gState, RxState; } UART_HandleTypeDef;
UART_HandleTypeDef huart1 = { USART1, HAL_UART_STATE_READY };
static uint8_t *tx;
static unsigned size, disabled, led, fail_tx, fail_rx;
static int HAL_UART_Transmit_DMA(UART_HandleTypeDef *uart, uint8_t *src, uint16_t count) {
    if (fail_tx || uart->gState != HAL_UART_STATE_READY) return 1;
    tx = src; size = count; uart->gState = HAL_UART_STATE_BUSY_TX;
    return HAL_OK;
}
static int HAL_UART_Receive_DMA(UART_HandleTypeDef *u, uint8_t *data, uint16_t count) {
    attempts++;
    length = count;
    if (fail_rx || u->RxState != HAL_UART_STATE_READY ||
        hdma_usart1_rx.State != HAL_DMA_STATE_READY) return 1;
    for (int i=0; i<count; ++i) data[i] = 0;
    u->RxState = HAL_UART_STATE_BUSY_RX;
    hdma_usart1_rx.State = HAL_DMA_STATE_BUSY;
    u->Instance->CR3 |= USART_CR3_DMAR;
    return HAL_OK;
}
static int HAL_UART_AbortReceive_IT(UART_HandleTypeDef *u) {
    aborts++;
    u->Instance->CR3 &= ~USART_CR3_DMAR;
    hdma_usart1_rx.State = HAL_DMA_STATE_ABORT;
    return HAL_OK;
}
#define HAL_UARTEx_ReceiveToIdle_DMA HAL_UART_Receive_DMA
"""

CHECK = r"""
static void end_rx(void) {
    huart1.RxState = HAL_UART_STATE_READY;
    hdma_usart1_rx.State = HAL_DMA_STATE_READY;
    port.CR3 &= ~USART_CR3_DMAR;
}
static void idle(uint16_t n) {
    end_rx();
    HAL_UARTEx_RxEventCallback(&huart1, n);
}
static void finish(void) {
    huart1.gState = HAL_UART_STATE_READY;
    HAL_UART_TxCpltCallback(&huart1);
}
int run_tests(void) {
    receiveData[0] = 1; receiveData[49] = 2;
    idle(50);
    if (size != 50 || tx[0] != 1 || tx[49] != 2 || tx == receiveData) return 1;
    receiveData[0] = 3;
    idle(1);
    receiveData[0] = 4;
    idle(1);
    if (droppedEchoes != 1 || tx[0] != 1 || nextSize != 1) return 2;
    finish();
    if (size != 1 || tx[0] != 3 || nextSize != 0) return 3;
    finish();
    idle(0);
    idle(51);
    if (droppedEchoes != 3 || disabled != 5) return 4;
    fail_tx = fail_rx = 1;
    idle(1);
    if (droppedEchoes != 4 || receiveErrors != 1 || disabled != 5) return 5;
    /* Failed rearm backs off. No spinning or flushing until the deadline. */
    for (int i = 0; i < 100; ++i) RetryReceive();
    tick = 9;
    RetryReceive();
    if (attempts != 6 || flushes || clears || mask) return 8;
    tick = 10;
    RetryReceive();
    RetryReceive();
    if (attempts != 7 || receiveErrors != 2 || !retryPending || mask) return 9;
    fail_tx = fail_rx = 0;
    tick = 20;
    RetryReceive();
    if (attempts != 8 || retryPending || length != 50 || disabled != 6 ||
        flushes != 2 || clears != 2 || mask) return 10;
    end_rx();
    receiveData[0] = 'G'; receiveData[1] = '1';
    HAL_UART_RxCpltCallback(&huart1);
    if (led != 1 || tx[0] != 'G' || tx[1] != '1') return 6;
    idle(1);
    huart1.gState = HAL_UART_STATE_READY;
    receiveData[0] = 42;
    idle(1);
    if (tx[0] != 42 || nextSize || droppedEchoes != 5) return 7;
    /* A callback from another UART or with RX still active must not touch it. */
    UART_HandleTypeDef other = {0};
    HAL_UART_ErrorCallback(&other);
    HAL_UART_ErrorCallback(&huart1);
    if (retryPending || aborts || receiveErrors != 2) return 11;

    /* Simulate a receive fault with DMAR left on by the F7 HAL. */
    huart1.RxState = HAL_UART_STATE_READY;
    tick = UINT32_MAX - 4U;
    HAL_UART_ErrorCallback(&huart1);
    if (aborts != 1 || !retryPending || receiveErrors != 3 || port.CR3) return 12;
    uint32_t before = attempts;
    tick = 4;
    RetryReceive();
    if (attempts != before || retrySince != UINT32_MAX - 4U) return 13;
    tick = 5;
    RetryReceive(); /* The RX DMA abort is still pending. */
    if (attempts != before || retrySince != 5 || flushes != 2) return 14;
    end_rx();
    tick = 15;
    RetryReceive();
    if (retryPending || attempts != before + 1 || length != 50 || tx[0] != 42 ||
        huart1.gState != HAL_UART_STATE_BUSY_TX || flushes != 3 || clears != 3) return 15;
    finish();

    /* A fixed-length transfer must recover in the same mode. */
    end_rx();
    receiveData[0] = 'G'; receiveData[1] = '0';
    fail_rx = 1;
    HAL_UART_RxCpltCallback(&huart1);
    if (led || !retryPending || receiveErrors != 4 || length != 2) return 16;
    fail_rx = 0;
    before = disabled;
    tick += 10;
    mask = 1;
    RetryReceive();
    if (retryPending || length != 2 || mask != 1 || disabled != before) return 17;
    mask = 0;
    end_rx(); /* Error callback after normal HAL abort completion. */
    HAL_UART_ErrorCallback(&huart1);
    if (aborts != 1 || !retryPending || receiveErrors != 5) return 18;
    tick += 10;
    RetryReceive();
    if (retryPending || length != 2 || disabled != before) return 19;

    /* Starting the first receive can fail too. */
    end_rx();
    fail_rx = 1;
    StartReceive(0);
    if (!retryPending || receiveErrors != 6) return 20;
    tick += 10;
    fail_rx = 0;
    RetryReceive();
    if (retryPending || length != 50 || disabled != before + 1) return 21;

    /* A UART-ready indication alone must not overwrite a DMA-owned buffer. */
    finish();
    before = droppedEchoes;
    hdma_usart1_tx.State = HAL_DMA_STATE_BUSY;
    receiveData[0] = 99;
    idle(1);
    if (droppedEchoes != before + 1 || tx[0] != 'G') return 22;
    hdma_usart1_tx.State = HAL_DMA_STATE_READY;
    receiveData[0] = 87;
    idle(1);
    if (tx[0] != 87 || retryPending) return 23;
    return 0;
}
"""


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--clang", required=True)
    parser.add_argument("--sysroot", required=True)
    args = parser.parse_args()
    source = MAIN.read_text(encoding="utf-8")
    assert "RetryReceive();" in source.split("/* USER CODE BEGIN 3 */")[1]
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
