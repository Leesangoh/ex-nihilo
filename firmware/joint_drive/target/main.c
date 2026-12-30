/* Joint drive on the STM32G431CBY, plain registers. Compiles, but has never run on a board: there is no board yet. */
#include "stm32g4xx.h"
#include "../node.h"
#include <string.h>
#define ADC_LSB (3.3f/4096)
static node_t N; static volatile uint32_t ms; static uint16_t enc_joint; static uint32_t tick; static bool go;
#define D N.d
#define PARAM ((const param_t *)0x0801F000)
/* a chip that was only programmed knows its node number (flash.py writes it) but has no calibration: it answers the service messages and nothing else */

static void pin(GPIO_TypeDef *g, int n, int mode, int af, int fast) { g->MODER = (g->MODER & ~(3u << 2*n)) | (uint32_t)mode << 2*n; g->OSPEEDR = (g->OSPEEDR & ~(3u << 2*n)) | (uint32_t)fast << 2*n; g->AFR[n >> 3] = (g->AFR[n >> 3] & ~(15u << 4*(n & 7))) | (uint32_t)af << 4*(n & 7); }
static void clocks(void) {                                       /* 16 MHz crystal, PLL to 170 MHz */
    RCC->APB1ENR1 |= RCC_APB1ENR1_PWREN; (void)RCC->APB1ENR1; PWR->CR5 &= ~PWR_CR5_R1MODE; RCC->CR |= RCC_CR_HSEON; while (!(RCC->CR & RCC_CR_HSERDY)) {}
    FLASH->ACR = FLASH_ACR_ICEN | FLASH_ACR_DCEN | FLASH_ACR_PRFTEN | 4; RCC->PLLCFGR = RCC_PLLCFGR_PLLSRC_HSE | 3u << RCC_PLLCFGR_PLLM_Pos | 85u << RCC_PLLCFGR_PLLN_Pos | RCC_PLLCFGR_PLLREN | RCC_PLLCFGR_PLLQEN | 1u << RCC_PLLCFGR_PLLQ_Pos;   /* 16/4*85/2 = 170, Q = /4 = 85 */
    RCC->CR |= RCC_CR_PLLON; while (!(RCC->CR & RCC_CR_PLLRDY)) {} RCC->CFGR = RCC_CFGR_HPRE_3 | RCC_CFGR_SW_PLL; while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {} for (volatile int i = 0; i < 200; i++) {} RCC->CFGR &= ~RCC_CFGR_HPRE;
    RCC->AHB2ENR |= RCC_AHB2ENR_GPIOAEN | RCC_AHB2ENR_GPIOBEN | RCC_AHB2ENR_GPIOCEN | RCC_AHB2ENR_ADC12EN; RCC->APB2ENR |= RCC_APB2ENR_TIM1EN | RCC_APB2ENR_SPI1EN; RCC->APB1ENR1 |= RCC_APB1ENR1_FDCANEN;
    RCC->CCIPR = 1u << RCC_CCIPR_FDCANSEL_Pos;                   /* CAN from PLL Q, 85 MHz: the crystal alone is too slow for 5 Mbit/s */
}
static void pwm(void) {                                          /* 100 kHz centre aligned, dead time 59 ns, break when the gate supply is gone */
    pin(GPIOA, 8, 2, 6, 3); pin(GPIOA, 9, 2, 6, 3); pin(GPIOA, 10, 2, 6, 3); pin(GPIOB, 13, 2, 6, 3); pin(GPIOB, 14, 2, 6, 3); pin(GPIOB, 15, 2, 4, 3); pin(GPIOB, 12, 2, 6, 0);
    TIM1->ARR = 850; TIM1->RCR = 3; TIM1->CR1 = TIM_CR1_CMS_0 | TIM_CR1_ARPE; TIM1->CR2 = 2u << TIM_CR2_MMS2_Pos;      /* update starts the converters, every second period */
    TIM1->CCMR1 = 6u << TIM_CCMR1_OC1M_Pos | TIM_CCMR1_OC1PE | 6u << TIM_CCMR1_OC2M_Pos | TIM_CCMR1_OC2PE; TIM1->CCMR2 = 6u << TIM_CCMR2_OC3M_Pos | TIM_CCMR2_OC3PE;
    TIM1->CCER = TIM_CCER_CC1E | TIM_CCER_CC1NE | TIM_CCER_CC2E | TIM_CCER_CC2NE | TIM_CCER_CC3E | TIM_CCER_CC3NE; TIM1->AF1 = TIM1_AF1_BKINE; TIM1->BDTR = 10u | TIM_BDTR_OSSI | TIM_BDTR_OSSR | TIM_BDTR_BKE;   /* break active low */
    TIM1->EGR = TIM_EGR_UG; TIM1->CR1 |= TIM_CR1_CEN;
}
static void adc_on(ADC_TypeDef *a) { a->CR = 0; a->CR = ADC_CR_ADVREGEN; for (volatile int i = 0; i < 4000; i++) {} a->CR |= ADC_CR_ADCAL; while (a->CR & ADC_CR_ADCAL) {} for (volatile int i = 0; i < 100; i++) {} a->ISR = ADC_ISR_ADRDY; a->CR |= ADC_CR_ADEN; while (!(a->ISR & ADC_ISR_ADRDY)) {} }
static void adc(void) {
    static const uint8_t an[][2] = {{0,0},{0,1},{0,2},{0,3},{0,5},{1,0},{1,2}}; for (unsigned i = 0; i < sizeof an/2; i++) pin(an[i][0] ? GPIOB : GPIOA, an[i][1], 3, 0, 0);
    ADC12_COMMON->CCR = 3u << ADC_CCR_CKMODE_Pos; adc_on(ADC1); adc_on(ADC2);                                            /* 42.5 MHz */
    #define INJ(n1, n2, n3, n4) (3u | 8u << ADC_JSQR_JEXTSEL_Pos | 1u << ADC_JSQR_JEXTEN_Pos | (n1##u) << ADC_JSQR_JSQ1_Pos | (n2##u) << ADC_JSQR_JSQ2_Pos | (n3##u) << ADC_JSQR_JSQ3_Pos | (n4##u) << ADC_JSQR_JSQ4_Pos)
    ADC1->SMPR1 = 1u << 3 | 1u << 9 | 1u << 12; ADC1->SMPR2 = 3u << 15; ADC2->SMPR1 = 1u << 6; ADC2->SMPR2 = 3u << 9 | 3u << 6;
    ADC1->JSQR = INJ(1, 3, 4, 15); ADC2->JSQR = INJ(2, 13, 12, 12); ADC1->IER = ADC_IER_JEOSIE; ADC1->CR |= ADC_CR_JADSTART; ADC2->CR |= ADC_CR_JADSTART; NVIC_SetPriority(ADC1_2_IRQn, 0); NVIC_EnableIRQ(ADC1_2_IRQn);
}
static void spi(void) { pin(GPIOB, 3, 2, 5, 2); pin(GPIOB, 5, 2, 5, 2); pin(GPIOA, 6, 2, 5, 0); GPIOA->BSRR = 1u << 15; GPIOC->BSRR = 1u << 11; pin(GPIOA, 15, 1, 0, 2); pin(GPIOC, 11, 1, 0, 2); SPI1->CR2 = 15u << SPI_CR2_DS_Pos; SPI1->CR1 = SPI_CR1_MSTR | SPI_CR1_SSM | SPI_CR1_SSI | 2u << SPI_CR1_BR_Pos | SPI_CR1_SPE; }   /* 21 MHz, mode 0 */
static uint16_t xfer(GPIO_TypeDef *g, int n, uint16_t out) { g->BRR = 1u << n; SPI1->DR = out; while (!(SPI1->SR & SPI_SR_RXNE)) {} uint16_t v = (uint16_t)SPI1->DR; g->BSRR = 1u << n; return v; }
static uint16_t angle(GPIO_TypeDef *g, int n) { return xfer(g, n, 0); }
/* CAN-FD: 1 Mbit/s and 5 Mbit/s from 85 MHz */
#define MRAM ((volatile uint32_t *)SRAMCAN_BASE)
static void can(void) {
    pin(GPIOA, 11, 2, 9, 2); pin(GPIOA, 12, 2, 9, 2); FDCAN1->CCCR = FDCAN_CCCR_INIT; while (!(FDCAN1->CCCR & FDCAN_CCCR_INIT)) {} FDCAN1->CCCR |= FDCAN_CCCR_CCE; FDCAN1->CCCR |= FDCAN_CCCR_FDOE | FDCAN_CCCR_BRSE;
    FDCAN1->NBTP = 16u << FDCAN_NBTP_NSJW_Pos | 0u << FDCAN_NBTP_NBRP_Pos | 66u << FDCAN_NBTP_NTSEG1_Pos | 16u << FDCAN_NBTP_NTSEG2_Pos;     /* 85 quanta: 1 Mbit/s, sample at 80 % */
    FDCAN1->DBTP = FDCAN_DBTP_TDC | 0u << FDCAN_DBTP_DBRP_Pos | 11u << FDCAN_DBTP_DTSEG1_Pos | 3u << FDCAN_DBTP_DTSEG2_Pos | 3u << FDCAN_DBTP_DSJW_Pos; FDCAN1->TDCR = 13u << FDCAN_TDCR_TDCO_Pos;   /* 17 quanta: 5 Mbit/s */
    for (int i = 0; i < 212; i++) MRAM[i] = 0; MRAM[0] = 2u << 30 | 1u << 27 | 0x001u << 16 | 0x7FFu; MRAM[1] = 2u << 30 | 1u << 27 | (0x100u+(N.node >> 3)) << 16 | 0x7FFu; MRAM[2] = 2u << 30 | 1u << 27 | 0x010u << 16 | 0x7FFu; MRAM[3] = 2u << 30 | 1u << 27 | (0x400u+N.node) << 16 | 0x7FFu; MRAM[4] = 0u << 30 | 2u << 27 | 0x200u << 16 | 0x21Fu;   /* the reports of the other drives go to the second queue */
    FDCAN1->RXGFC = 5u << FDCAN_RXGFC_LSS_Pos | 2u << FDCAN_RXGFC_ANFS_Pos | 2u << FDCAN_RXGFC_ANFE_Pos | FDCAN_RXGFC_RRFS | FDCAN_RXGFC_RRFE; FDCAN1->CCCR &= ~FDCAN_CCCR_INIT;
}
static const uint8_t DLC[16] = {0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64};
static void can_rx(void) {
    for (int f = 0; f < 2; f++) for (;;) {
        uint32_t s = f ? FDCAN1->RXF1S : FDCAN1->RXF0S; if (!(s & FDCAN_RXF0S_F0FL)) break; uint32_t i = (s & FDCAN_RXF0S_F0GI) >> FDCAN_RXF0S_F0GI_Pos, b[16]; volatile uint32_t *e = MRAM+(f ? 98 : 44)+18*i; int n = DLC[e[1] >> 16 & 15];
        for (int k = 0; k < (n+3)/4; k++) b[k] = e[2+k]; uint32_t id = e[0] >> 18 & 0x7FF; if (f) FDCAN1->RXF1A = i; else FDCAN1->RXF0A = i; __disable_irq(); node_rx(&N, id, (const uint8_t *)b, n); __enable_irq();
    }
}
static bool can_send(uint32_t id, const uint8_t d[16]) {
    if (FDCAN1->TXFQS & FDCAN_TXFQS_TFQF) return false; uint32_t i = (FDCAN1->TXFQS & FDCAN_TXFQS_TFQPI) >> FDCAN_TXFQS_TFQPI_Pos, w[4]; memcpy(w, d, 16); volatile uint32_t *e = MRAM+158+18*i;
    e[0] = id << 18; e[1] = 10u << 16 | 1u << 20 | 1u << 21; for (int k = 0; k < 4; k++) e[2+k] = w[k]; FDCAN1->TXBAR = 1u << i; return true;   /* 16 bytes, fast data part */
}
/* parameters: one 2 kB page is enough for the table of the wrist rods too. The motor is off while the page is written, the chip stands still for 25 ms */
static void save(void) {
    __disable_irq(); TIM1->BDTR &= ~TIM_BDTR_MOE; FLASH->KEYR = 0x45670123u; FLASH->KEYR = 0xCDEF89ABu; while (FLASH->SR & FLASH_SR_BSY) {} FLASH->SR = 0xC3FAu;
    FLASH->CR = FLASH_CR_PER | 62u << FLASH_CR_PNB_Pos; FLASH->CR |= FLASH_CR_STRT; while (FLASH->SR & FLASH_SR_BSY) IWDG->KR = 0xAAAA; FLASH->CR = FLASH_CR_PG;
    const uint32_t *s = (const uint32_t *)&N.p; volatile uint32_t *f = (volatile uint32_t *)PARAM; for (unsigned i = 0; i < (sizeof N.p+7)/8; i++) { f[2*i] = s[2*i]; __ISB(); f[2*i+1] = s[2*i+1]; while (FLASH->SR & FLASH_SR_BSY) IWDG->KR = 0xAAAA; }
    FLASH->CR = FLASH_CR_LOCK; __enable_irq();
}
static float pt1000(float v) { float r = 4700*v/(3.3f-v); return (r-1000)/3.85f; }          /* broken wire reads very hot, a short reads very cold: both stop the drive */
static float ntc(float v) { float r = 10000*v/(3.3f-v); if (r < 100) return 200; if (r > 1e6f) return -60; float l = 0; float x = r/10000; int n = 0; while (x > 1.5f) { x *= .6666667f; n++; } while (x < .6666667f) { x *= 1.5f; n--; } float y = (x-1)/(x+1); l = 2*y*(1+y*y/3)+n*.4054651f; return 1/(1/298.15f+l/3380)-273.15f; }
static input_t in; static float zero[3] = {2048, 2048, 2048};
void ADC1_2_IRQHandler(void) {                                   /* 50 kHz */
    ADC1->ISR = ADC_ISR_JEOS; float g = ADC_LSB/(D.m->amp*D.m->shunt); float raw[3] = {ADC1->JDR1, ADC2->JDR1, ADC1->JDR2};
    if (D.state == ST_OFF || D.state == ST_READY) for (int i = 0; i < 3; i++) { zero[i] += .002f*(raw[i]-zero[i]); if (zero[i] > 2098) zero[i] = 2098; if (zero[i] < 1998) zero[i] = 1998; }   /* amplifier zero, at most 2.4 % of the range */
    in.ia = (raw[0]-zero[0])*g; in.ib = (raw[1]-zero[1])*g; in.ic = (raw[2]-zero[2])*g;
    in.vbus = ADC1->JDR3*ADC_LSB*21; in.t_winding = pt1000(ADC1->JDR4*ADC_LSB); if (tick % 50 == 0) in.t_case = ntc(ADC2->JDR2*ADC_LSB); in.gate_supply = ADC2->JDR3*ADC_LSB > 2.6f;      /* 5 V through 10k and 15k gives 3.0 V */
    in.enc_motor = angle(GPIOA, 15);
    if (!IS_ROD(&D)) { if (tick % 10 == 5) enc_joint = angle(GPIOC, 11); }
    else if (tick % 10 == 5) { static int ch; uint16_t v = xfer(GPIOC, 11, (uint16_t)(((ch+1) & 3) << 11)); N.rod_raw[ch] = (int16_t)(v & 0xfff); ch = (ch+1) & 3; }   /* ADC124S021: the answer belongs to the channel asked last time */
    else if (tick % 50 == 7) enc_joint = rod_angle(&N);
    in.enc_joint = enc_joint; in.enc_ok = in.enc_motor != 0xffff || enc_joint != 0xffff;
    output_t o; drive_step(&D, &in, &o); TIM1->CCR1 = (uint32_t)(o.da*850); TIM1->CCR2 = (uint32_t)(o.db*850); TIM1->CCR3 = (uint32_t)(o.dc*850); if (o.enable && go) TIM1->BDTR |= TIM_BDTR_MOE; else TIM1->BDTR &= ~TIM_BDTR_MOE;
    tick++; IWDG->KR = 0xAAAA;                                    /* the watchdog is fed here only: no current loop, no drive */
}
void SysTick_Handler(void) { ms++; }
extern const uint8_t NODE_NUMBER;                                /* last byte before the parameters, written with the program by tools/flash.py */
int main(void) {
    SCB->CPACR |= 0xFu << 20; clocks(); pin(GPIOC, 6, 1, 0, 0); uint8_t me = *(const volatile uint8_t *)&NODE_NUMBER;
    if (!param_ok(PARAM) && me >= 30) for (;;) { GPIOC->ODR ^= 1u << 6; for (volatile int i = 0; i < 2000000; i++) {} }      /* no node number: blinks fast, stays off */
    node_init(&N, PARAM, me); spi(); if (IS_ROD(&D)) { for (int i = 0; i < 5; i++) { uint16_t v = xfer(GPIOC, 11, (uint16_t)((i & 3) << 11)); if (i) N.rod_raw[i-1] = (int16_t)(v & 0xfff); } enc_joint = rod_angle(&N); } else enc_joint = angle(GPIOC, 11); pwm(); adc(); can(); SysTick_Config(170000); IWDG->KR = 0xCCCC; IWDG->KR = 0x5555; IWDG->PR = 0; IWDG->RLR = 250; go = true;       /* 31 ms, longer than writing a page */
    for (uint32_t last = 0;;) {
        can_rx(); if (ms == last) continue; last = ms; __disable_irq(); node_ms(&N); uint8_t s[16]; node_status(&N, &in, s); __enable_irq(); if ((ms+N.node) & 1) can_send(0x200u+N.node, s);
        if (N.has_reply && can_send(0x480u+N.node, N.reply)) N.has_reply = false; if (N.save) { N.save = false; save(); } if (ms % (N.tuned ? 500 : 100) == 0) GPIOC->ODR ^= 1u << 6;
    }
}
void SystemInit(void) {} void _init(void) {} void _fini(void) {}
