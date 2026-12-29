/* Watch controller of the power box on the STM32G431CBU. Pins: hardware/electronics/source/power.py, block 8. Compiles, has never run on a board. */
#include "../../common/chip.h"
#include "../../common/can_map.h"
#include "../box.h"
static volatile uint32_t ms;
void SysTick_Handler(void) { ms++; }
/* I2C1 at 100 kHz to the battery chip, PA15 clock, PB7 data */
#define BQ 0x10u
static void i2c_on(void) { GPIOA->OTYPER |= 1u << 15; GPIOB->OTYPER |= 1u << 7; pin(GPIOA, 15, 2, 4, 0); pin(GPIOB, 7, 2, 4, 0); I2C1->CR1 = 0; I2C1->TIMINGR = 16u << I2C_TIMINGR_PRESC_Pos | 49u << I2C_TIMINGR_SCLL_Pos | 39u << I2C_TIMINGR_SCLH_Pos | 2u << I2C_TIMINGR_SDADEL_Pos | 4u << I2C_TIMINGR_SCLDEL_Pos; I2C1->CR1 = I2C_CR1_PE; }
static bool flag(uint32_t f) { uint32_t t = DWT->CYCCNT; while (!(I2C1->ISR & f)) { if (I2C1->ISR & I2C_ISR_NACKF || DWT->CYCCNT-t > 170000u*3) { I2C1->ICR = I2C_ICR_NACKCF | I2C_ICR_STOPCF; I2C1->CR1 = 0; wait_us(10); I2C1->CR1 = I2C_CR1_PE; return false; } } return true; }
static bool wr(uint8_t r, const uint8_t *d, int n) { I2C1->CR2 = BQ | (uint32_t)(n+1) << I2C_CR2_NBYTES_Pos | I2C_CR2_AUTOEND | I2C_CR2_START; if (!flag(I2C_ISR_TXIS)) return false; I2C1->TXDR = r; for (int i = 0; i < n; i++) { if (!flag(I2C_ISR_TXIS)) return false; I2C1->TXDR = d[i]; } bool ok = flag(I2C_ISR_STOPF); I2C1->ICR = I2C_ICR_STOPCF; return ok; }
static bool rd(uint8_t r, uint8_t *d, int n) { I2C1->CR2 = BQ | 1u << I2C_CR2_NBYTES_Pos | I2C_CR2_START; if (!flag(I2C_ISR_TXIS)) return false; I2C1->TXDR = r; if (!flag(I2C_ISR_TC)) return false; I2C1->CR2 = BQ | I2C_CR2_RD_WRN | (uint32_t)n << I2C_CR2_NBYTES_Pos | I2C_CR2_AUTOEND | I2C_CR2_START; for (int i = 0; i < n; i++) { if (!flag(I2C_ISR_RXNE)) return false; d[i] = (uint8_t)I2C1->RXDR; } bool ok = flag(I2C_ISR_STOPF); I2C1->ICR = I2C_ICR_STOPCF; return ok; }
static void wait_fed(int us) { IWDG->KR = 0xAAAA; wait_us((uint32_t)us); }                         /* writing all settings takes longer than the watchdog allows */
static const bq_bus_t BUS = {wr, rd, wait_fed};
static float volts(ADC_TypeDef *a, int ch) { return adc_one(a, ch)*(3.3f/4096); }
static float ntc(float v) { float r = 10000*v/(3.3f-v); if (!(r > 100) || r > 1e6f) return 200; return 1/(1/298.15f+__builtin_logf(r/10000)/3435)-273.15f; }       /* 10 kOhm to 3.3 V. Broken or shorted reads very hot */
static bool in_(GPIO_TypeDef *g, int n) { return g->IDR >> n & 1; }
static void out(GPIO_TypeDef *g, int n, bool v) { g->BSRR = v ? 1u << n : 1u << (n+16); }
static volatile uint32_t tach[2];
void EXTI15_10_IRQHandler(void) { for (int i = 0; i < 2; i++) if (EXTI->PR1 & 1u << (14+i)) { EXTI->PR1 = 1u << (14+i); tach[i]++; } }
int main(void) {
    clocks(); for (int i = 0; i < 8; i++) if (i != 6 || 1) pin(GPIOA, i, 3, 0, 0); out(GPIOB, 0, 0); out(GPIOB, 1, 0); out(GPIOB, 12, 1); out(GPIOB, 4, 0); pin(GPIOB, 0, 1, 0, 0); pin(GPIOB, 1, 1, 0, 0); pin(GPIOB, 12, 1, 0, 0); pin(GPIOB, 4, 1, 0, 0);
    pin(GPIOB, 2, 0, 0, 0); pin(GPIOB, 10, 0, 0, 0); pin(GPIOB, 11, 0, 0, 0); pin(GPIOB, 13, 0, 0, 0); pin(GPIOB, 6, 0, 0, 0); pin(GPIOB, 14, 0, 0, 0); pin(GPIOB, 15, 0, 0, 0); pin(GPIOA, 9, 1, 0, 0); pin(GPIOA, 10, 1, 0, 0);
    pin(GPIOA, 8, 2, 6, 0); TIM1->ARR = 6799; TIM1->CCMR1 = 6u << TIM_CCMR1_OC1M_Pos; TIM1->CCER = TIM_CCER_CC1E; TIM1->BDTR = TIM_BDTR_MOE; TIM1->CR1 = TIM_CR1_CEN;                       /* fans 25 kHz */
    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN; SYSCFG->EXTICR[3] = SYSCFG_EXTICR4_EXTI14_PB | SYSCFG_EXTICR4_EXTI15_PB; EXTI->FTSR1 |= 3u << 14; EXTI->IMR1 |= 3u << 14; NVIC_EnableIRQ(EXTI15_10_IRQn);
    ADC12_COMMON->CCR = 3u << ADC_CCR_CKMODE_Pos; adc_on(ADC1); adc_on(ADC2); i2c_on(); static const uint16_t IDS[] = {0x030}; can_on(IDS, 1); SysTick_Config(170000); watchdog(100);
    static box_t b; uint32_t last = 0, t_fan = 0; static uint8_t d[64]; box_in_t in = {0}; box_out_t o;
    out(GPIOB, 4, 1); wait_us(20000); out(GPIOB, 4, 0);                                                      /* wakes the battery chip if it was in its lowest power state */
    box_init(&b, &BUS); for (;;) {
        uint32_t id; int n; while ((n = can_get(&id, d)) >= 0) box_rx(&b, id, d, n);
        if (ms == last) continue; last = ms; IWDG->KR = 0xAAAA; can_recover(); if (last-t_fan >= 1000) { t_fan = last; for (int i = 0; i < 2; i++) { in.rpm[i] = tach[i]*30; tach[i] = 0; } }
        in.key = volts(ADC1, 2)*21 > 20; in.start = !in_(GPIOB, 11); in.stop_a = volts(ADC2, 17) > 1.5f; in.stop_b = volts(ADC2, 13) > 1.5f; in.sto_a = volts(ADC1, 3) > 1.5f; in.sto_b = volts(ADC1, 4) > 1.5f; in.brake_on = in_(GPIOB, 13); in.pg24 = in_(GPIOB, 2); in.pg18 = in_(GPIOB, 10); in.v_bus = volts(ADC1, 1)*21; in.t_brake = ntc(volts(ADC2, 3)); in.t_air = ntc(volts(ADC2, 4));
        box_ms(&b, &in, &o, last); out(GPIOB, 0, o.en_a); out(GPIOB, 1, o.en_b); out(GPIOB, 12, o.fets_off); TIM1->CCR1 = (uint32_t)(o.fan*6800); out(GPIOA, 9, o.red); out(GPIOA, 10, o.green);
        if (o.send_stop) can_put(0x001, d, 0); if (o.send_arm) can_put(0x010, d, 0); if (o.send_status) { box_status(&b, d); can_put(0x020, d, 32); }
    }
}
void SystemInit(void) {} void _init(void) {} void _fini(void) {}
