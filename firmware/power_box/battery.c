#include "battery.h"
#include <math.h>
#include <string.h>
#define CELL_MASK 0x8FFFu        /* cells on inputs 1 to 12 and 16: the chip needs a real cell at the top input. Inputs 13 to 15 are shorted on the board */
typedef struct { uint16_t addr; uint8_t n; uint32_t v; } set_t;
#define MV(x) ((uint32_t)((x)/50.6f+.5f))
#define MS(x) ((uint32_t)(((x)-6.6f)/3.3f+.5f))
#define A2(x) ((uint32_t)((x)*.5f/2+.5f))              /* amps to steps of 2 mV over 0.5 mOhm */
static const set_t SETTINGS[] = {
    {0x9234, 2, 0x2882},                               /* no sleep: the switch must not open by itself */
    {0x9236, 1, 0x0D}, {0x9237, 1, 0x01},               /* 3.3 V output on */
    {0x92FB, 1, 0x42},                                 /* pin DFETOFF high opens both switches, from the watch controller, without any message */
    {0x92FD, 1, 0x07}, {0x92FE, 1, 0x00}, {0x92FF, 1, 0x07},   /* cell temperature on TS1 and TS3: 10 kOhm NTC, 103AT curve */
    {0x9303, 1, 0x06},                                 /* units 10 mV and 10 mA */
    {0x9304, 2, CELL_MASK},
    {0x9275, 1, MV(2830)}, {0x9276, 2, MS(1000)}, {0x927B, 1, MV(200)},      /* cell empty 2.83 V */
    {0x9278, 1, MV(4250)}, {0x9279, 2, MS(1000)}, {0x927C, 1, MV(100)},      /* cell too full 4.25 V */
    {0x9280, 1, A2(40)},  {0x9281, 1, 120},             /* charge 40 A for 0.4 s: braking energy may flow back */
    {0x9282, 1, A2(108)}, {0x9283, 1, 127},             /* discharge 108 A for 0.43 s */
    {0x9284, 1, A2(180)}, {0x9285, 1, 10},              /* 180 A for 40 ms */
    {0x9286, 1, 6}, {0x9287, 1, 3}, {0x9295, 1, 1},      /* short circuit: 125 mV = 250 A for 30 us, stays off until the key is turned */
    {0x929A, 1, 45}, {0x929C, 1, 42}, {0x929D, 1, 60}, {0x929F, 1, 55}, {0x92A6, 1, 2}, {0x92A8, 1, 5}, {0x92A9, 1, (uint8_t)-10}, {0x92AB, 1, (uint8_t)-5},   /* charge 2 to 45 C, discharge -10 to 60 C */
    {0x9261, 1, 0xFC}, {0x9262, 1, 0x77}, {0x9263, 1, 0x40},
    {0x9308, 1, 0x3D}, {0x930E, 1, 0}, {0x930F, 1, 150},   /* start open, bus through the resistors first. No time limit: into a short the main switch never closes. Closes at 1.5 V difference */
    {0x9335, 1, 0x03}, {0x933B, 2, 3900}, {0x933D, 1, 15}, {0x933E, 1, 8}, {0x933F, 2, 3900}, {0x9341, 1, 15}, {0x9342, 1, 8},   /* balance above 3.9 V */
    {0x9343, 2, 0x0050},                               /* chip drives the switches */
};
static bool sub(const bq_bus_t *b, uint16_t c) { uint8_t d[2] = {(uint8_t)c, (uint8_t)(c >> 8)}; bool ok = b->write(0x3E, d, 2); b->wait_us(2000); return ok; }
static bool put(const bq_bus_t *b, uint16_t a, uint32_t v, int n) {
    uint8_t d[6] = {(uint8_t)a, (uint8_t)(a >> 8)}, s = (uint8_t)(d[0]+d[1]); for (int i = 0; i < n; i++) { d[2+i] = (uint8_t)(v >> 8*i); s = (uint8_t)(s+d[2+i]); }
    uint8_t c[2] = {(uint8_t)~s, (uint8_t)(n+4)}; bool ok = b->write(0x3E, d, 2+n) && b->write(0x60, c, 2); b->wait_us(1000); return ok;
}
static bool get(const bq_bus_t *b, uint16_t a, uint32_t *v, int n) {
    uint8_t d[4] = {0}, e[2] = {(uint8_t)a, (uint8_t)(a >> 8)}, r[2]; if (!b->write(0x3E, e, 2)) return false;
    for (int i = 0; i < 20; i++) { b->wait_us(300); if (!b->read(0x3E, r, 2)) return false; if (r[0] == e[0] && r[1] == e[1]) { if (!b->read(0x40, d, n)) return false; *v = 0; for (int k = 0; k < n; k++) *v |= (uint32_t)d[k] << 8*k; return true; } }
    return false;
}
bool battery_setup(const bq_bus_t *b) {
    float gain = 7.4768f/.5f, cap = gain*298261.6178f; uint32_t g, c, v; memcpy(&g, &gain, 4); memcpy(&c, &cap, 4); if (!sub(b, 0x0095) || !sub(b, 0x0090)) return false; b->wait_us(5000);
    bool ok = put(b, 0x91A8, g, 4) && put(b, 0x91AC, c, 4); for (unsigned i = 0; ok && i < sizeof SETTINGS/sizeof *SETTINGS; i++) ok = put(b, SETTINGS[i].addr, SETTINGS[i].v, SETTINGS[i].n);
    ok = ok && get(b, 0x91A8, &v, 4) && v == g; for (unsigned i = 0; ok && i < sizeof SETTINGS/sizeof *SETTINGS; i++) ok = get(b, SETTINGS[i].addr, &v, SETTINGS[i].n) && v == SETTINGS[i].v;
    if (!sub(b, 0x0092)) return false; b->wait_us(5000); return ok;
}
static bool r2(const bq_bus_t *b, uint8_t a, int16_t *v) { uint8_t d[2]; if (!b->read(a, d, 2)) return false; *v = (int16_t)(d[0] | d[1] << 8); return true; }
bool battery_fets(const bq_bus_t *b, bool on) { return sub(b, on ? 0x0096 : 0x0095); }
/* state of charge: counted current, pulled slowly to the voltage curve when little current flows. Curve of a common 5 Ah high power cell, to be measured on the real one */
static float ocv(float v) { static const float V[] = {3.0f, 3.3f, 3.45f, 3.55f, 3.63f, 3.70f, 3.80f, 3.90f, 4.00f, 4.08f, 4.18f}; if (v <= V[0]) return 0; for (int i = 0; i < 10; i++) if (v < V[i+1]) return (i+(v-V[i])/(V[i+1]-V[i]))*.1f; return 1; }
bool battery_read(const bq_bus_t *b, battery_t *s, float dt) {
    int16_t x = 0; bool ok = true; float sum = 0; for (int i = 0; i < 13; i++) { ok &= r2(b, (uint8_t)(0x14+2*(i < 12 ? i : 15)), &x); s->v_cell[i] = x*1e-3f; sum += s->v_cell[i]; }
    ok &= r2(b, 0x34, &x); s->v_stack = x*.01f; ok &= r2(b, 0x38, &x); s->v_bus = x*.01f; ok &= r2(b, 0x3A, &x); s->i = x*.01f; ok &= r2(b, 0x70, &x); s->t[0] = x*.1f-273.15f; ok &= r2(b, 0x74, &x); s->t[1] = x*.1f-273.15f;
    ok &= b->read(0x03, &s->safety[0], 1) && b->read(0x05, &s->safety[1], 1) && b->read(0x07, &s->safety[2], 1) && b->read(0x7F, &s->fet, 1); if (!ok) { s->ok = false; return false; }
    float est = ocv(sum/13+.0008f*-s->i); if (s->soc <= 0) s->soc = est; s->soc += s->i*dt/(10*3600); s->soc += (est-s->soc)*dt/(fabsf(s->i) < 3 ? 120 : 1200); s->soc = s->soc < 0 ? 0 : s->soc > 1 ? 1 : s->soc;
    s->ok = !(s->safety[0] | (s->safety[1] & 0x77) | (s->safety[2] & 0x60)) && fabsf(sum-s->v_stack) < 1.5f; return true;      /* sum of cells against the stack: a loose sense wire shows here */
}
