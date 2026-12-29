/* STM32G431 set-up shared by the power box and the hand: clock 170 MHz from a 16 MHz crystal, pins, CAN-FD at 1 and 5 Mbit/s. Plain registers. Never run on a board yet. */
#pragma once
#include "stm32g4xx.h"
#include <stdbool.h>
#include <string.h>
#ifndef MHZ
#define MHZ 170                              /* the hand runs at 160: its motor drivers take 10 MHz on SPI at most */
#endif
static inline void pin(GPIO_TypeDef *g, int n, int mode, int af, int fast) { g->MODER = (g->MODER & ~(3u << 2*n)) | (uint32_t)mode << 2*n; g->OSPEEDR = (g->OSPEEDR & ~(3u << 2*n)) | (uint32_t)fast << 2*n; g->AFR[n >> 3] = (g->AFR[n >> 3] & ~(15u << 4*(n & 7))) | (uint32_t)af << 4*(n & 7); }   /* mode 0 in, 1 out, 2 function, 3 analog */
static inline void pull_up(GPIO_TypeDef *g, int n) { g->PUPDR = (g->PUPDR & ~(3u << 2*n)) | 1u << 2*n; }
static inline void clocks(void) {
    SCB->CPACR |= 0xFu << 20; RCC->APB1ENR1 |= RCC_APB1ENR1_PWREN; (void)RCC->APB1ENR1; PWR->CR5 &= ~PWR_CR5_R1MODE; RCC->CR |= RCC_CR_HSEON; while (!(RCC->CR & RCC_CR_HSERDY)) {}
    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_PRFTEN | 4; RCC->PLLCFGR = RCC_PLLCFGR_PLLSRC_HSE | 3u << RCC_PLLCFGR_PLLM_Pos | (uint32_t)(MHZ/2) << RCC_PLLCFGR_PLLN_Pos | RCC_PLLCFGR_PLLREN | RCC_PLLCFGR_PLLQEN | 1u << RCC_PLLCFGR_PLLQ_Pos;
    RCC->CR |= RCC_CR_PLLON; while (!(RCC->CR & RCC_CR_PLLRDY)) {} RCC->CFGR = RCC_CFGR_HPRE_3 | RCC_CFGR_SW_PLL; while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {} for (volatile int i = 0; i < 200; i++) {} RCC->CFGR &= ~RCC_CFGR_HPRE;
    RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN | RCC_AHB2ENR_GPIOBEN | RCC_AHB2ENR_GPIOCEN | RCC_AHB2ENR_ADC12EN; RCC->APB2ENR |= RCC_APB2ENR_TIM1EN | RCC_APB2ENR_SPI1EN; RCC->APB1ENR1 |= RCC_APB1ENR1_FDCANEN | RCC_APB1ENR1_I2C1EN; RCC->CCIPR = 1u << RCC_CCIPR_FDCANSEL_Pos;
    DWT->CTRL |= 1; CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk; DWT->CTRL |= 1;
}
static inline void wait_us(int us) { uint32_t t = DWT->CYCCNT; while (DWT->CYCCNT-t < (uint32_t)us*MHZ) {} }
#define MRAM ((volatile uint32_t *)SRAMCAN_BASE)
/* filters: list of exact identifiers, both queues share one: everything wanted goes to queue 0 */
static inline void can_on(const uint16_t *ids, int n) {
    pin(GPIOA, 11, 2, 9, 2); pin(GPIOA, 12, 2, 9, 2); FDCAN1->CCCR = FDCAN_CCCR_INIT; while (!(FDCAN1->CCCR & FDCAN_CCCR_INIT)) {} FDCAN1->CCCR |= FDCAN_CCCR_CCE; FDCAN1->CCCR |= FDCAN_CCCR_FDOE | FDCAN_CCCR_BRSE;
    FDCAN1->NBTP = 15u << FDCAN_NBTP_NSJW_Pos | 0u << FDCAN_NBTP_NBRP_Pos | (uint32_t)(MHZ/2-19) << FDCAN_NBTP_NTSEG1_Pos | 16u << FDCAN_NBTP_NTSEG2_Pos; FDCAN1->DBTP = FDCAN_DBTP_TDC | 0u << FDCAN_DBTP_DBRP_Pos | (uint32_t)(MHZ/10-6) << FDCAN_DBTP_DTSEG1_Pos | 3u << FDCAN_DBTP_DTSEG2_Pos | 3u << FDCAN_DBTP_DSJW_Pos; FDCAN1->TDCR = (uint32_t)(MHZ/10-4) << FDCAN_TDCR_TDCO_Pos;
    for (int i = 0; i < 212; i++) MRAM[i] = 0; for (int i = 0; i < n; i++) MRAM[i] = 2u << 30 | 1u << 27 | (uint32_t)ids[i] << 16 | 0x7FFu;
    FDCAN1->RXGFC = (uint32_t)n << FDCAN_RXGFC_LSS_Pos | 2u << FDCAN_RXGFC_ANFS_Pos | 2u << FDCAN_RXGFC_ANFE_Pos | FDCAN_RXGFC_RRFS | FDCAN_RXGFC_RRFE; FDCAN1->CCCR &= ~FDCAN_CCCR_INIT;
}
static inline int can_get(uint32_t *id, uint8_t d[64]) {
    static const uint8_t DLC[16] = {0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64}; uint32_t s = FDCAN1->RXF0S, b[16]; if (!(s & FDCAN_RXF0S_F0FL)) return -1; uint32_t i = (s & FDCAN_RXF0S_F0GI) >> FDCAN_RXF0S_F0GI_Pos; volatile uint32_t *e = MRAM+44+18*i;
    int n = DLC[e[1] >> 16 & 15]; for (int k = 0; k < (n+3)/4; k++) b[k] = e[2+k]; *id = e[0] >> 18 & 0x7FF; memcpy(d, b, (size_t)n); FDCAN1->RXF0A = i; return n;
}
static inline bool can_put(uint32_t id, const void *d, int n) {      /* n: 0, 8, 16, 32 or 64 */
    if (FDCAN1->TXFQS & FDCAN_TXFQS_TFQF) return false; uint32_t i = (FDCAN1->TXFQS & FDCAN_TXFQS_TFQPI) >> FDCAN_TXFQS_TFQPI_Pos, w[16] = {0}; memcpy(w, d, (size_t)n); volatile uint32_t *e = MRAM+158+18*i;
    e[0] = id << 18; e[1] = (n <= 8 ? (uint32_t)n : n == 16 ? 10u : n == 32 ? 13u : 15u) << 16 | 1u << 20 | 1u << 21; for (int k = 0; k < (n+3)/4; k++) e[2+k] = w[k]; FDCAN1->TXBAR = 1u << i; return true;
}
static inline void can_recover(void) { if (FDCAN1->PSR & FDCAN_PSR_BO) FDCAN1->CCCR &= ~FDCAN_CCCR_INIT; }   /* after bus off the chip waits for this */
static inline void adc_on(ADC_TypeDef *a) { a->CR = 0; a->CR = ADC_CR_ADVREGEN; wait_us(30); a->CR |= ADC_CR_ADCAL; while (a->CR & ADC_CR_ADCAL) {} wait_us(2); a->ISR = ADC_ISR_ADRDY; a->CR |= ADC_CR_ADEN; while (!(a->ISR & ADC_ISR_ADRDY)) {} }
static inline uint16_t adc_one(ADC_TypeDef *a, int ch) { a->SQR1 = (uint32_t)ch << ADC_SQR1_SQ1_Pos; a->SMPR1 = 0x36DB6DB6u; a->SMPR2 = 0x06DB6DB6u; a->CR |= ADC_CR_ADSTART; while (!(a->ISR & ADC_ISR_EOC)) {} return (uint16_t)a->DR; }
static inline void watchdog(int ms) { IWDG->KR = 0xCCCC; IWDG->KR = 0x5555; IWDG->PR = 0; IWDG->RLR = (uint32_t)(ms*8 > 4095 ? 4095 : ms*8); }
