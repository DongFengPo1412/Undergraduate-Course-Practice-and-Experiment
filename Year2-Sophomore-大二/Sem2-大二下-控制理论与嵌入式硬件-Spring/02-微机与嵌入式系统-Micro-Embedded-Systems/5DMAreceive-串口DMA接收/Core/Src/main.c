/* USER CODE BEGIN Header */
/**
  ******************************************************************************
  * @file           : main.c
  * @brief          : Main program body
  ******************************************************************************
  * @attention
  *
  * Copyright (c) 2025 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  *
  ******************************************************************************
  */
/* USER CODE END Header */
/* Includes ------------------------------------------------------------------*/
#include "main.h"
#include "dma.h"
#include "usart.h"
#include "gpio.h"

/* Private includes ----------------------------------------------------------*/
/* USER CODE BEGIN Includes */
#include <string.h>
/* USER CODE END Includes */

/* Private typedef -----------------------------------------------------------*/
/* USER CODE BEGIN PTD */

/* USER CODE END PTD */

/* Private define ------------------------------------------------------------*/
/* USER CODE BEGIN PD */

/* USER CODE END PD */

/* Private macro -------------------------------------------------------------*/
/* USER CODE BEGIN PM */

/* USER CODE END PM */

/* Private variables ---------------------------------------------------------*/

/* USER CODE BEGIN PV */
uint8_t receiveData[50];
static uint8_t txData[sizeof receiveData];
static uint8_t nextData[sizeof receiveData];
static uint16_t nextSize;
static volatile uint32_t droppedEchoes;
static volatile uint32_t receiveErrors;
static volatile uint32_t retrySince;
static volatile uint8_t retryPending;
static volatile uint8_t fixedLength;
#define RX_RETRY_MS 10U
GPIO_PinState state;
extern DMA_HandleTypeDef hdma_usart1_rx;
extern DMA_HandleTypeDef hdma_usart1_tx;
/* USER CODE END PV */

/* Private function prototypes -----------------------------------------------*/
void SystemClock_Config(void);
/* USER CODE BEGIN PFP */

/* USER CODE END PFP */

/* Private user code ---------------------------------------------------------*/
/* USER CODE BEGIN 0 */
/* USART1 and its DMA streams have the same preemption priority.
 * HAL owns txData until the USART TC interrupt. Keep one pending frame. */
static void StartEcho(const uint8_t *data, uint16_t size)
{
  memcpy(txData, data, size);
  if (HAL_UART_Transmit_DMA(&huart1, txData, size) != HAL_OK) {
    ++droppedEchoes;
  }
}

static void QueueEcho(uint16_t size)
{
  if (size == 0 || size > sizeof receiveData) {
    ++droppedEchoes;
  } else if (huart1.gState == HAL_UART_STATE_READY &&
             hdma_usart1_tx.State == HAL_DMA_STATE_READY) {
    /* A failed DMA transfer can return to READY without a TC callback. */
    if (nextSize != 0) {
      ++droppedEchoes;
      nextSize = 0;
    }
    StartEcho(receiveData, size);
  } else if (huart1.gState == HAL_UART_STATE_BUSY_TX && nextSize == 0) {
    memcpy(nextData, receiveData, size);
    nextSize = size;
  } else {
    ++droppedEchoes;
  }
}

void HAL_UART_TxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART1 && nextSize != 0) {
    uint16_t size = nextSize;
    nextSize = 0;
    StartEcho(nextData, size);
  }
}

static void ScheduleReceiveRetry(void)
{
  ++receiveErrors;
  retrySince = HAL_GetTick();
  retryPending = 1;
}

/* Normal DMA mode. Called by equal-priority callbacks or with IRQs masked. */
static void StartReceive(uint8_t fixed)
{
  fixedLength = fixed;
  if (huart1.RxState != HAL_UART_STATE_READY ||
      hdma_usart1_rx.State != HAL_DMA_STATE_READY) {
    ScheduleReceiveRetry();
    return;
  }
  HAL_StatusTypeDef status = fixed
      ? HAL_UART_Receive_DMA(&huart1, receiveData, 2)
      : HAL_UARTEx_ReceiveToIdle_DMA(&huart1, receiveData, sizeof receiveData);
  if (status != HAL_OK) {
    ScheduleReceiveRetry();
    return;
  }
  if (!fixed) __HAL_DMA_DISABLE_IT(&hdma_usart1_rx, DMA_IT_HT);
  retryPending = 0;
}

void HAL_UART_ErrorCallback(UART_HandleTypeDef *huart)
{
  if (huart != &huart1 || huart->RxState != HAL_UART_STATE_READY) return;
  /* The F7 HAL can end UART reception on a DMA error but leave DMAR
   * enabled. Finish that orphaned RX transfer without aborting TX. */
  if ((huart->Instance->CR3 & USART_CR3_DMAR) != 0U) {
    HAL_UART_AbortReceive_IT(huart);
  }
  ScheduleReceiveRetry();
}

static void RetryReceive(void)
{
  if (!retryPending) return;
  uint32_t mask = __get_PRIMASK();
  __disable_irq();
  uint32_t now = HAL_GetTick();
  if (retryPending && (uint32_t)(now - retrySince) >= RX_RETRY_MS) {
    retrySince = now;
    /* An asynchronous DMA abort can outlive the UART state transition. */
    if (huart1.RxState == HAL_UART_STATE_READY &&
        hdma_usart1_rx.State == HAL_DMA_STATE_READY) {
      __HAL_UART_CLEAR_FLAG(&huart1, UART_CLEAR_OREF | UART_CLEAR_NEF |
                                    UART_CLEAR_PEF | UART_CLEAR_FEF);
      __HAL_UART_SEND_REQ(&huart1, UART_RXDATA_FLUSH_REQUEST);
      StartReceive(fixedLength);
    }
  }
  __set_PRIMASK(mask);
}

void HAL_UART_RxCpltCallback(UART_HandleTypeDef *huart)
{
  if (huart->Instance == USART1)
  {
    QueueEcho(2);
    state = GPIO_PIN_SET;
    if (receiveData[1] == '0') {
      state = GPIO_PIN_RESET;
    }
    if (receiveData[0] == 'G') {
      HAL_GPIO_WritePin(GPIOI, GPIO_PIN_1, state);
    }
    StartReceive(1);
  }
}

void HAL_UARTEx_RxEventCallback(UART_HandleTypeDef *huart, uint16_t Size){
  if(huart->Instance == USART1){
    QueueEcho(Size);
    StartReceive(0);
  }
}
/* USER CODE END 0 */

/**
  * @brief  The application entry point.
  * @retval int
  */
int main(void)
{

  /* USER CODE BEGIN 1 */

  /* USER CODE END 1 */

  /* MCU Configuration--------------------------------------------------------*/

  /* Reset of all peripherals, Initializes the Flash interface and the Systick. */
  HAL_Init();

  /* USER CODE BEGIN Init */

  /* USER CODE END Init */

  /* Configure the system clock */
  SystemClock_Config();

  /* USER CODE BEGIN SysInit */

  /* USER CODE END SysInit */

  /* Initialize all configured peripherals */
  MX_GPIO_Init();
  MX_DMA_Init();
  MX_USART1_UART_Init();
  /* USER CODE BEGIN 2 */
  uint32_t mask = __get_PRIMASK();
  __disable_irq();
  StartReceive(0);
  __set_PRIMASK(mask);
  /* USER CODE END 2 */

  /* Infinite loop */
  /* USER CODE BEGIN WHILE */
  while (1)
  {
    /* USER CODE END WHILE */

    /* USER CODE BEGIN 3 */
    RetryReceive();
    __WFI();
  }
  /* USER CODE END 3 */
}

/**
  * @brief System Clock Configuration
  * @retval None
  */
void SystemClock_Config(void)
{
  RCC_OscInitTypeDef RCC_OscInitStruct = {0};
  RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

  /** Configure LSE Drive Capability
  */
  HAL_PWR_EnableBkUpAccess();

  /** Configure the main internal regulator output voltage
  */
  __HAL_RCC_PWR_CLK_ENABLE();
  __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

  /** Initializes the RCC Oscillators according to the specified parameters
  * in the RCC_OscInitTypeDef structure.
  */
  RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
  RCC_OscInitStruct.HSEState = RCC_HSE_ON;
  RCC_OscInitStruct.PLL.PLLState = RCC_PLL_ON;
  RCC_OscInitStruct.PLL.PLLSource = RCC_PLLSOURCE_HSE;
  RCC_OscInitStruct.PLL.PLLM = 25;
  RCC_OscInitStruct.PLL.PLLN = 432;
  RCC_OscInitStruct.PLL.PLLP = RCC_PLLP_DIV2;
  RCC_OscInitStruct.PLL.PLLQ = 2;
  if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK)
  {
    Error_Handler();
  }

  /** Activate the Over-Drive mode
  */
  if (HAL_PWREx_EnableOverDrive() != HAL_OK)
  {
    Error_Handler();
  }

  /** Initializes the CPU, AHB and APB buses clocks
  */
  RCC_ClkInitStruct.ClockType = RCC_CLOCKTYPE_HCLK|RCC_CLOCKTYPE_SYSCLK
                              |RCC_CLOCKTYPE_PCLK1|RCC_CLOCKTYPE_PCLK2;
  RCC_ClkInitStruct.SYSCLKSource = RCC_SYSCLKSOURCE_PLLCLK;
  RCC_ClkInitStruct.AHBCLKDivider = RCC_SYSCLK_DIV1;
  RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV4;
  RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV2;

  if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_7) != HAL_OK)
  {
    Error_Handler();
  }
}

/* USER CODE BEGIN 4 */

/* USER CODE END 4 */

/**
  * @brief  This function is executed in case of error occurrence.
  * @retval None
  */
void Error_Handler(void)
{
  /* USER CODE BEGIN Error_Handler_Debug */
  /* User can add his own implementation to report the HAL error return state */
  __disable_irq();
  while (1)
  {
  }
  /* USER CODE END Error_Handler_Debug */
}

#ifdef  USE_FULL_ASSERT
/**
  * @brief  Reports the name of the source file and the source line number
  *         where the assert_param error has occurred.
  * @param  file: pointer to the source file name
  * @param  line: assert_param error line source number
  * @retval None
  */
void assert_failed(uint8_t *file, uint32_t line)
{
  /* USER CODE BEGIN 6 */
  /* User can add his own implementation to report the file name and line number,
     ex: printf("Wrong parameters value: file %s on line %d\r\n", file, line) */
  /* USER CODE END 6 */
}
#endif /* USE_FULL_ASSERT */
