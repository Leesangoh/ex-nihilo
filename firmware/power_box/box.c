#include "box.h"
#include "../common/can_map.h"
#include <string.h>
static uint16_t u16(float v) { return (uint16_t)(v < 0 ? 0 : v > 65535 ? 65535 : v); }
static uint8_t u8(float v) { return (uint8_t)(v < 0 ? 0 : v > 255 ? 255 : v); }
void box_init(box_t *b, const bq_bus_t *bus) { memset(b, 0, sizeof *b); b->bus = bus; b->pc_seen = (uint32_t)-1000; b->t_try = (uint32_t)-1000; }
void box_rx(box_t *b, uint32_t id, const uint8_t *d, int len) { if (id == 0x030 && len == 8) { b->pc_wants_stop = d[5]; b->pc_seen = d[4] == 0 ? b->ms-1000 : b->ms; } }
void box_ms(box_t *b, const box_in_t *i, box_out_t *o, uint32_t ms) {
    float dt = (ms-b->ms)*1e-3f; b->ms = ms;
    if (!b->set) { if (ms-b->t_try > 200) { b->t_try = ms; b->set = battery_setup(b->bus); } }
    else if (ms-b->t_bat >= 100) { float q = (ms-b->t_bat)*1e-3f; b->t_bat = ms; if (!battery_read(b->bus, &b->b, q)) b->b.ok = false; }
    b->in = (watch_in_t){.key = i->key, .start = i->start, .stop_a = i->stop_a, .stop_b = i->stop_b, .sto_a = i->sto_a, .sto_b = i->sto_b, .bms_ok = b->set && b->b.ok, .brake_on = i->brake_on, .pg24 = i->pg24, .pg18 = i->pg18, .computer_alive = ms-b->pc_seen < 100,
        .v_bat = b->set ? b->b.v_stack : 0, .v_bus = i->v_bus, .t_cell = b->b.t[0] > b->b.t[1] ? b->b.t[0] : b->b.t[1], .t_brake = i->t_brake, .t_air = i->t_air, .i_bat = b->b.i};
    b->fan_ms = b->o.fan ? b->fan_ms+(uint32_t)(dt*1000+.5f) : 0; b->in.fan_ok = b->fan_ms < 3000 || (i->rpm[0] > 600 && i->rpm[1] > 600);
    watch_step(&b->w, &b->in, &b->o, dt); watch_out_t *w = &b->o; if (b->pc_wants_stop && b->w.s == W_RUN) { b->w.s = W_STOPPING; b->w.t = 0; } w->send_stop |= b->w.s == W_STOPPING;
    bool want = w->precharge || w->main_on; if (b->set && want != b->fets && battery_fets(b->bus, want)) b->fets = want;
    bool slow = ms/500 & 1, fast = ms/100 & 1; *o = (box_out_t){w->en_a, w->en_b, !want, w->send_stop && ms % 5 == 0, w->send_arm && ms % 20 == 0, ms % 20 == 7, w->fan ? (i->t_air > 45 ? 1 : .6f) : 0,
        b->w.s == W_FAULT ? fast : b->w.s == W_STOPPING, b->w.s == W_RUN ? 1 : w->charging ? fast : b->w.s == W_READY ? slow : 0};
}
void box_status(const box_t *b, uint8_t out[32]) {
    const battery_t *c = &b->b; float lo = 9, hi = 0; for (int i = 0; i < 13; i++) { if (c->v_cell[i] < lo) lo = c->v_cell[i]; if (c->v_cell[i] > hi) hi = c->v_cell[i]; }
    box_status_t s = {(uint8_t)b->w.s, u8(c->soc*100), (uint16_t)b->w.faults, (uint16_t)(c->safety[0] | c->safety[1] << 8), u16(c->v_stack*100), u16(b->in.v_bus*100), (int16_t)(c->i*50), {u8(c->t[0]+40), u8(c->t[1]+40)}, u8(b->in.t_brake+40), u8(b->in.t_air+40), u8(b->o.power_limit*100), (uint8_t)(b->in.key | b->in.stop_a << 1 | b->in.stop_b << 2 | b->o.charging << 3), u16(lo*1000), u16(hi*1000), {0}}; memcpy(out, &s, 32);
}
