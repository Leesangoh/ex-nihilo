/* Watch controller of the power box on the STM32G431CBU. Pins: hardware/electronics/source/power.py, block 8. Compiles, has never run on a board. */
#include "../../common/chip.h"
#include "../../common/can_map.h"
#include "../watch.h"
#include "../battery.h"
static volatile uint32_t ms; static uint32_t pc_seen; static bool pc_wants_stop;
void SysTick_Handler(void) { ms++; }
/* I2C1 at 100 kHz to the battery chip, PA15 clock, PB7 data */
#define BQ 0x10u
static void i2c_on(void) { GPIOA->OTYPER |= 1u << 15; GPIOB->OTYPER |= 1u << 7; pin(GPIOA, 15, 2, 4, 0); pin(GPIOB, 7, 2, 4, 0); I2C1->CR1 = 0; I2C1->TIMINGR = 16u << I2C_TIMINGR_PRESC_Pos | 49u << I2C_TIMINGR_SCLL_Pos | 39u << I2C_TIMINGR_SCLH_Pos | 2u << I2C_TIMINGR_SDADEL_Pos | 4u << I2C_TIMINGR_SCLDEL_Pos; I2C1->CR1 = I2C_CR1_PE; }
static bool flag(uint32_t f) { uint32_t t = DWT->CYCCNT; while (!(I2C1->ISR & f)) { if (I2C1->ISR & I2C_ISR_NACKF || DWT->CYCCNT-t > 170000u*3) { I2C1->ICR = I2C_ICR_NACKCF | I2C_ICR_STOPCF; I2C1->CR1 = 0; wait_us(10); I2C1->CR1 = I2C_CR1_PE; return false; } } return true; }
static bool wr(uint8_t r, const uint8_t *d, int n) { I2C1->CR2 = BQ | (uint32_t)(n+1) << I2C_CR2_NBYTES_Pos | I2C_CR2_AUTOEND | I2C_CR2_START; if (!flag(I2C_ISR_TXIS)) return false; I2C1->TXDR = r; for (int i = 0; i < n; i++) { if (!flag(I2C_ISR_TXIS)) return false; I2C1->TXDR = d[i]; } bool ok = flag(I2C_ISR_STOPF); I2C1->ICR = I2C_ICR_STOPCF; return ok; }
static bool rd(uint8_t r, uint8_t *d, int n) { I2C1->CR2 = BQ | 1u << I2C_CR2_NBYTES_Pos | I2C_CR2_START; if (!flag(I2C_ISR_TXIS)) return false; I2C1->TXDR = r; if (!flag(I2C_ISR_TC)) return false; I2C1->CR2 = BQ | I2C_CR2_RD_WRN | (uint32_t)n << I2C_CR2_NBYTES_Pos | I2C_CR2_AUTOEND | I2C_CR2_START; for (int i = 0; i < n; i++) { if (!flag(I2C_ISR_RXNE)) return false; d[i] = (uint8_t)I2C1->RXDR; } bool ok = flag(I2C_ISR_STOPF); I2C1->ICR = I2C_ICR_STOPCF; return ok; }
static const bq_bus_t BUS = {wr, rd, wait_us};
static float volts(ADC_TypeDef *a, int ch) { return adc_one(a, ch)*(3.3f/4096); }
static float ntc(float v) { float r = 10000*v/(3.3f-v); if (!(r > 100) || r > 1e6f) return 200; return 1/(1/298.15f+__builtin_logf(r/10000)/3435)-273.15f; }       /* 10 kOhm to 3.3 V. Broken or shorted reads very hot */
static bool in_(GPIO_TypeDef *g, int n) { return g->IDR >> n & 1; }
static void out(GPIO_TypeDef *g, int n, bool v) { g->BSRR = v ? 1u << n : 1u << (n+16); }
static volatile uint32_t tach[2];
void EXTI15_10_IRQHandler(void) { for (int i = 0; i < 2; i++) if (EXTI->PR1 & 1u << (14+i)) { EXTI->PR1 = 1u << (14+i); tach[i]++; } }
static uint16_t u16(float v) { return (uint16_t)(v < 0 ? 0 : v > 65535 ? 65535 : v); }
static uint8_t u8(float v) { return (uint8_t)(v < 0 ? 0 : v > 255 ? 255 : v); }
int main(void) {
    clocks(); for (int i = 0; i < 8; i++) if (i != 6 || 1) pin(GPIOA, i, 3, 0, 0); out(GPIOB, 0, 0); out(GPIOB, 1, 0); out(GPIOB, 12, 1); out(GPIOB, 4, 0); pin(GPIOB, 0, 1, 0, 0); pin(GPIOB, 1, 1, 0, 0); pin(GPIOB, 12, 1, 0, 0); pin(GPIOB, 4, 1, 0, 0);
    pin(GPIOB, 2, 0, 0, 0); pin(GPIOB, 10, 0, 0, 0); pin(GPIOB, 11, 0, 0, 0); pin(GPIOB, 13, 0, 0, 0); pin(GPIOB, 6, 0, 0, 0); pin(GPIOB, 14, 0, 0, 0); pin(GPIOB, 15, 0, 0, 0); pin(GPIOA, 9, 1, 0, 0); pin(GPIOA, 10, 1, 0, 0);
    pin(GPIOA, 8, 2, 6, 0); TIM1->ARR = 6799; TIM1->CCMR1 = 6u << TIM_CCMR1_OC1M_Pos; TIM1->CCER = TIM_CCER_CC1E; TIM1->BDTR = TIM_BDTR_MOE; TIM1->CR1 = TIM_CR1_CEN;                       /* fans 25 kHz */
    RCC->APB2ENR |= RCC_APB2ENR_SYSCFGEN; SYSCFG->EXTICR[3] = SYSCFG_EXTICR4_EXTI14_PB | SYSCFG_EXTICR4_EXTI15_PB; EXTI->FTSR1 |= 3u << 14; EXTI->IMR1 |= 3u << 14; NVIC_EnableIRQ(EXTI15_10_IRQn);
    ADC12_COMMON->CCR = 3u << ADC_CCR_CKMODE_Pos; adc_on(ADC1); adc_on(ADC2); i2c_on(); static const uint16_t IDS[] = {0x030}; can_on(IDS, 1); SysTick_Config(170000); watchdog(100);
    watch_t w = {0}; battery_t b = {0}; bool set = false, fets = false; uint32_t last = 0, t_bat = 0, t_can = 0, t_fan = 0, fan_ms = 0, t_try = 0; uint32_t rpm[2] = {0}; static uint8_t d[64];
    out(GPIOB, 4, 1); wait_us(20000); out(GPIOB, 4, 0);                                                      /* wakes the battery chip if it was in its lowest power state */
    for (;;) {
        uint32_t id; int n; while ((n = can_get(&id, d)) >= 0) if (id == 0x030 && n == 8) { pc_seen = ms; pc_wants_stop = d[5]; if (d[4] == 0) pc_seen = ms-1000; }
        if (ms == last) continue; float dt = (ms-last)*1e-3f; last = ms; IWDG->KR = 0xAAAA; can_recover();
        if (!set) { if (ms-t_try > 200) { t_try = ms; IWDG->KR = 0xAAAA; set = battery_setup(&BUS); IWDG->KR = 0xAAAA; } }
        else if (ms-t_bat >= 100) { float q = (ms-t_bat)*1e-3f; t_bat = ms; if (!battery_read(&BUS, &b, q)) b.ok = false; }
        if (ms-t_fan >= 1000) { t_fan = ms; for (int i = 0; i < 2; i++) { rpm[i] = tach[i]*30; tach[i] = 0; } }
        watch_in_t in = {.key = volts(ADC1, 2)*21 > 20, .start = !in_(GPIOB, 11), .stop_a = volts(ADC2, 17) > 1.5f, .stop_b = volts(ADC2, 13) > 1.5f, .sto_a = volts(ADC1, 3) > 1.5f, .sto_b = volts(ADC1, 4) > 1.5f, .bms_ok = set && b.ok, .brake_on = in_(GPIOB, 13), .pg24 = in_(GPIOB, 2), .pg18 = in_(GPIOB, 10),
            .computer_alive = ms-pc_seen < 100, .v_bat = b.v_stack, .v_bus = volts(ADC1, 1)*21, .t_cell = b.t[0] > b.t[1] ? b.t[0] : b.t[1], .t_brake = ntc(volts(ADC2, 3)), .t_air = ntc(volts(ADC2, 4)), .i_bat = b.i};
        if (!set) in.v_bat = 0; watch_out_t o; fan_ms = o.fan ? fan_ms+(uint32_t)(dt*1000) : 0; in.fan_ok = fan_ms < 3000 || (rpm[0] > 600 && rpm[1] > 600);
        watch_step(&w, &in, &o, dt); if (pc_wants_stop && w.s == W_RUN) { w.s = W_STOPPING; w.t = 0; } o.send_stop |= w.s == W_STOPPING;
        out(GPIOB, 0, o.en_a); out(GPIOB, 1, o.en_b); bool want = o.precharge || o.main_on; out(GPIOB, 12, !want); if (set && want != fets) { if (battery_fets(&BUS, want)) fets = want; }
        TIM1->CCR1 = o.fan ? (in.t_air > 45 ? 6800 : 4000) : 0; bool slow = ms/500 & 1, fast = ms/100 & 1; out(GPIOA, 9, w.s == W_FAULT ? fast : w.s == W_STOPPING); out(GPIOA, 10, w.s == W_RUN ? 1 : o.charging ? fast : w.s == W_READY ? slow : 0);
        if (o.send_stop) can_put(0x001, d, 0); if (o.send_arm && ms % 20 == 0) can_put(0x010, d, 0);
        if (ms-t_can >= 20) { t_can = ms; float lo = 9, hi = 0; for (int i = 0; i < 13; i++) { if (b.v_cell[i] < lo) lo = b.v_cell[i]; if (b.v_cell[i] > hi) hi = b.v_cell[i]; }
            box_status_t s = {(uint8_t)w.s, u8(b.soc*100), (uint16_t)w.faults, (uint16_t)(b.safety[0] | b.safety[1] << 8), u16(b.v_stack*100), u16(in.v_bus*100), (int16_t)(b.i*50), {u8(b.t[0]+40), u8(b.t[1]+40)}, u8(in.t_brake+40), u8(in.t_air+40), u8(o.power_limit*100), (uint8_t)(in.key | in.stop_a << 1 | in.stop_b << 2 | o.charging << 3), u16(lo*1000), u16(hi*1000), {0}}; can_put(0x020, &s, 32); }
    }
}
void SystemInit(void) {} void _init(void) {} void _fini(void) {}
