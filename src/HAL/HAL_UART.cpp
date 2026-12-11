/**
 * @file HAL_UART.cpp
 * @brief Implementacion sobre HardwareSerial (Serial2).
 */
#include "HAL_UART.h"

Stream& HAL_UART2_Iniciar(unsigned long baudios, int8_t pinRx, int8_t pinTx)
{
    Serial2.begin(baudios, SERIAL_8N1, pinRx, pinTx);
    return Serial2;
}
