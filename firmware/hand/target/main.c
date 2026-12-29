/* One of the four controllers of the hand board, STM32G431CBU. Pins: hardware/electronics/source/hand.py. The three outputs of each motor driver (DRV8311P) get their duty over SPI.
   Registers and frame of the driver are from TI data sheet SLVSFN2B, sections 8.5 and 9. Compiles, has never run on a board. */
#define MHZ 160
#include "../../common/chip.h"
#include "../../common/can_map.h"
#include "../hand.h"
static hand_t H; static hand_in_t in; static hand_out_t out_; static volatile uint32_t ms; static uint32_t tick; static float zero[4][2]; static bool cfg;
#define PARAM ((const hand_param_t *)0x0801F000)
extern const uint8_t NODE_NUMBER;                    /* 4*side + block, written with the program by tools/flash.py */
void SysTick_Handler(void) { ms++; }
static const struct { GPIO_TypeDef *g; uint8_t n; } CS[4] = {{GPIOB, 3}, {GPIOC, 13}, {GPIOC, 14}, {GPIOC, 15}}, HALL[4][3] = {{{GPIOB, 12}, {GPIOB, 14}, {GPIOB, 15}}, {{GPIOA, 8}, {GPIOA, 9}, {GPIOA, 10}}, {{GPIOB, 4}, {GPIOB, 5}, {GPIOB, 6}}, {{GPIOB, 7}, {GPIOB, 9}, {GPIOA, 15}}};
static uint16_t x16(uint16_t v) { SPI1->DR = v; while (!(SPI1->SR & SPI_SR_RXNE)) {} return (uint16_t)SPI1->DR; }
static void mode(uint32_t cpha) { while (SPI1->SR & SPI_SR_BSY) {} if ((SPI1->CR1 & SPI_CR1_CPHA) != cpha) { SPI1->CR1 &= ~SPI_CR1_SPE; SPI1->CR1 = (SPI1->CR1 & ~SPI_CR1_CPHA) | cpha; SPI1->CR1 |= SPI_CR1_SPE; } }   /* driver: data taken on the falling edge. Angle sensor: on the rising edge */
static uint16_t even(uint16_t v, int bit) { return (uint16_t)(v | (__builtin_popcount(v) & 1) << bit); }
/* frame: read bit 15, driver number bits 12 and 11, register bits 10 to 3, parity bit 0; then words of 15 bit with parity in bit 15 */
static uint16_t drv(int k, bool read, uint8_t reg, const uint16_t *w, int n) { uint16_t r = 0; GPIOA->BRR = 1u << 4; x16(even((uint16_t)(read << 15 | k << 11 | reg << 3), 0)); for (int i = 0; i < n; i++) r = x16(even(w[i], 15)); while (SPI1->SR & SPI_SR_BSY) {} GPIOA->BSRR = 1u << 4; return r; }
static void put(int k, uint8_t reg, uint16_t v) { drv(k, false, reg, &v, 1); }
#define TOP 312.5f                                   /* steps of the driver in one half period: 20 MHz, 32 kHz */
static float gain(int k) { return FINGERS[4*H.p.block+k].palm ? .25f : .5f; }                  /* V per A */
static void drivers(void) { mode(SPI_CR1_CPHA); for (int k = 0; k < 4; k++) {
    put(k, 0x3F, 0x5000 | 1u << 6); put(k, 0x10, 0x0125); put(k, 0x17, 1);                       /* parity on, short circuit latches, old faults cleared */
    put(k, 0x22, 0x0011); put(k, 0x23, (uint16_t)(8 | !FINGERS[4*H.p.block+k].palm)); put(k, 0x20, 0x0007); put(k, 0x1C, 0x0000); put(k, 0x18, 312); put(k, 0x1D, 1u << 10 | 2u << 5); } }   /* dead time 200 ns, 75 V/us, generator on, period from the SYNC pin */
static void sample(void) {
    uint16_t v[4][2] = {{(uint16_t)ADC2->JDR1, (uint16_t)ADC2->JDR2}, {(uint16_t)ADC1->JDR1, (uint16_t)ADC1->JDR2}, {(uint16_t)ADC1->JDR3, (uint16_t)ADC1->JDR4}, {(uint16_t)ADC2->JDR3, (uint16_t)ADC2->JDR4}};
    for (int k = 0; k < 4; k++) { float g = -3.3f/4096/gain(k), i[2]; for (int j = 0; j < 2; j++) { if (!out_.on[k]) { zero[k][j] += .004f*(v[k][j]-zero[k][j]); if (zero[k][j] < 1948) zero[k][j] = 1948; if (zero[k][j] > 2148) zero[k][j] = 2148; } i[j] = (v[k][j]-zero[k][j])*g; } in.ia[k] = i[0]; in.ib[k] = i[1]; }   /* the amplifier output falls when current flows out to the motor */
}
void ADC1_2_IRQHandler(void) {                       /* 32 kHz, every second one works */
    ADC1->ISR = ADC_ISR_JEOS; if (tick++ & 1) return; uint32_t n = tick >> 1; sample();
    for (int k = 0; k < 4; k++) { uint8_t h = 0; for (int i = 0; i < 3; i++) h |= (uint8_t)((HALL[k][i].g->IDR >> HALL[k][i].n & 1) << i); in.hall[k] = h; }
    int k = n & 3; if (FINGERS[4*H.p.block+k].sensor) { mode(0); CS[k].g->BRR = 1u << CS[k].n; uint16_t v = x16(0); while (SPI1->SR & SPI_SR_BSY) {} CS[k].g->BSRR = 1u << CS[k].n; in.enc_ok[k] = v != 0xffff && v != 0; in.enc[k] = v; }      /* one angle per step, 4 kHz each */
    in.vbus = 18; in.driver_ok = GPIOB->IDR >> 13 & 1; mode(SPI_CR1_CPHA);
    if (n % 160 == 0) { uint16_t z = 0, s = drv((int)(n/160 & 3), true, 0x20, &z, 1); bool up = (s & 0x7) == 7; if (up && !cfg) { drivers(); cfg = true; } if (!up) cfg = false; in.awake = cfg; }    /* while a stop line is low the drivers sleep, do not answer and forget their settings */
    hand_step(&H, &in, &out_);
    if (cfg) for (int m = 0; m < 4; m++) { uint16_t w[4]; for (int p = 0; p < 3; p++) w[p] = out_.on[m] ? (uint16_t)(out_.duty[m][p]*TOP) : 0; w[3] = out_.on[m] ? 0x0777 : 0; drv(m, false, 0x19, w, 4); }                                    /* duty A, B, C and the state of the outputs follow each other */
    IWDG->KR = 0xAAAA;
}
static void save(void) {
    __disable_irq(); FLASH->KEYR = 0x45670123u; FLASH->KEYR = 0xCDEF89ABu; while (FLASH->SR & FLASH_SR_BSY) {} FLASH->SR = 0xC3FAu; FLASH->CR = FLASH_CR_PER | 62u << FLASH_CR_PNB_Pos; FLASH->CR |= FLASH_CR_STRT; while (FLASH->SR & FLASH_SR_BSY) IWDG->KR = 0xAAAA; FLASH->CR = FLASH_CR_PG;
    const uint32_t *s = (const uint32_t *)&H.p; volatile uint32_t *f = (volatile uint32_t *)PARAM; for (unsigned i = 0; i < (sizeof H.p+7)/8; i++) { f[2*i] = s[2*i]; __ISB(); f[2*i+1] = s[2*i+1]; while (FLASH->SR & FLASH_SR_BSY) IWDG->KR = 0xAAAA; } FLASH->CR = FLASH_CR_LOCK; __enable_irq();
}
int main(void) {
    clocks(); uint8_t me = *(const volatile uint8_t *)&NODE_NUMBER; pin(GPIOC, 6, 1, 0, 0); if (!hand_param_ok(PARAM) && me >= 8) for (;;) { GPIOC->ODR ^= 1u << 6; wait_us(60000); }
    hand_init(&H, PARAM, me >> 2, me & 3); for (int k = 0; k < 4; k++) { CS[k].g->BSRR = 1u << CS[k].n; pin(CS[k].g, CS[k].n, 1, 0, 2); for (int i = 0; i < 3; i++) { pin(HALL[k][i].g, HALL[k][i].n, 0, 0, 0); pull_up(HALL[k][i].g, HALL[k][i].n); } zero[k][0] = zero[k][1] = 2048; }
    GPIOA->BSRR = 1u << 4; pin(GPIOA, 4, 1, 0, 2); pin(GPIOB, 13, 0, 0, 0); pin(GPIOA, 5, 2, 5, 3); pin(GPIOA, 6, 2, 5, 0); pin(GPIOA, 7, 2, 5, 3); SPI1->CR2 = 15u << SPI_CR2_DS_Pos; SPI1->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | 3u << SPI_CR1_BR_Pos | SPI_CR1_SPE;      /* 10 MHz */
    static const uint8_t an[][2] = {{0,0},{0,1},{0,2},{0,3},{1,0},{1,1},{1,2},{1,11}}; for (unsigned i = 0; i < 8; i++) pin(an[i][0] ? GPIOB : GPIOA, an[i][1], 3, 0, 0);
    ADC12_COMMON->CCR = 3u << ADC_CCR_CKMODE_Pos; adc_on(ADC1); adc_on(ADC2); ADC1->SMPR1 = ADC1->SMPR2 = ADC2->SMPR1 = ADC2->SMPR2 = 0x09249249u;                                      /* 6.5 clocks */
    #define SEQ(a, b, c, d) (3u | 2u << ADC_JSQR_JEXTSEL_Pos | 1u << ADC_JSQR_JEXTEN_Pos | (a##u) << ADC_JSQR_JSQ1_Pos | (b##u) << ADC_JSQR_JSQ2_Pos | (c##u) << ADC_JSQR_JSQ3_Pos | (d##u) << ADC_JSQR_JSQ4_Pos)      /* started by timer 2 */
    ADC1->JSQR = SEQ(3, 4, 15, 12); ADC2->JSQR = SEQ(1, 2, 12, 14); ADC1->IER = ADC_IER_JEOSIE; ADC1->CR |= ADC_CR_JADSTART; ADC2->CR |= ADC_CR_JADSTART;                              /* PA2 PA3 PB0 PB1, PA0 PA1 PB2 PB11 */
    uint16_t ids[] = {0x001, 0x010, (uint16_t)(0x300+H.p.side), (uint16_t)(0x440+4*H.p.side+H.p.block)}; can_on(ids, 4); SysTick_Config(160000); watchdog(40);
    RCC->APB1ENR1 |= RCC_APB1ENR1_TIM2EN; (void)RCC->APB1ENR1; pin(GPIOB, 10, 2, 1, 2); TIM2->ARR = 4999; TIM2->CCMR2 = 6u << TIM_CCMR2_OC3M_Pos | 7u << TIM_CCMR2_OC4M_Pos; TIM2->CCR3 = 400; TIM2->CCR4 = 2420; TIM2->CCER = TIM_CCER_CC3E; TIM2->CR2 = 7u << TIM_CR2_MMS_Pos;     /* SYNC pin at 32 kHz; currents are read half a period later, when all low sides conduct */
    NVIC_SetPriority(ADC1_2_IRQn, 1); NVIC_EnableIRQ(ADC1_2_IRQn); TIM2->CR1 = TIM_CR1_CEN;
    static uint8_t d[64]; for (uint32_t last = 0;;) {
        uint32_t id; int n; while ((n = can_get(&id, d)) >= 0) { __disable_irq(); hand_rx(&H, id, d, n); __enable_irq(); } if (ms == last) continue; last = ms; can_recover();
        if ((ms+H.p.block) % 4 == 0) { uint8_t s[32]; __disable_irq(); hand_status(&H, s); __enable_irq(); can_put(0x310u+4u*H.p.side+H.p.block, s, 32); } if (H.has_reply && can_put(0x4C0u+4u*H.p.side+H.p.block, H.reply, 16)) H.has_reply = false;
        if (H.save) { H.save = false; save(); } if (ms % (H.tuned ? 500 : 100) == 0) GPIOC->ODR ^= 1u << 6;
    }
}
void SystemInit(void) {} void _init(void) {} void _fini(void) {}
