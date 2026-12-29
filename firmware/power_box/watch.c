#include "watch.h"
static void go(watch_t *w, enum watch_state s) { w->s = s; w->t = 0; w->test = 0; }
static void fail(watch_t *w, uint32_t f) { w->faults |= f; if (w->s == W_RUN) go(w, W_STOPPING); else if (w->s != W_STOPPING) go(w, W_FAULT); }   /* a running robot sits down first */
void watch_step(watch_t *w, const watch_in_t *in, watch_out_t *o, float dt) {
    bool start = in->start && !w->start_last; w->start_last = in->start; w->t += dt; bool closed = in->stop_a && in->stop_b;
    if (!in->key) { if (w->s == W_RUN) go(w, W_STOPPING); else if (w->s != W_STOPPING) { w->s = W_OFF; w->t = 0; w->faults = 0; } }
    if (w->s != W_OFF) {
        if (in->stop_a != in->stop_b) { w->t_mismatch += dt; if (w->t_mismatch > .5f) fail(w, WF_BUTTON); } else w->t_mismatch = 0;                    /* one contact welded or one wire broken */
        if (!in->bms_ok) fail(w, WF_BATTERY); if (in->t_cell > 60 || in->t_cell < 0) fail(w, WF_BATTERY); if (in->t_brake > 110 || in->t_air > 60) { w->t_hot += dt; if (w->t_hot > 1) fail(w, WF_HOT); } else w->t_hot = 0;
        if (in->brake_on) { w->t_brake_on += dt; if (w->t_brake_on > 2) fail(w, WF_BRAKE); } else w->t_brake_on = 0;                                    /* brake resistor stuck on */
    }
    switch (w->s) {
    case W_OFF: if (in->key && in->bms_ok && in->v_bat > 36) go(w, W_PRECHARGE); break;
    case W_PRECHARGE: if (in->v_bat-in->v_bus < 2.5f && w->t > .3f) go(w, W_TEST); else if (w->t > 2.5f) fail(w, WF_PRECHARGE); break;                   /* a short on the bus never gets the main switch */
    case W_TEST: {  /* every power up: each channel alone must not reach the drives, and each switch must open */
        static const bool ea[] = {false, true, false, false}, eb[] = {false, false, true, false}; if (!closed) { w->t = 0; w->test = 0; break; }
        if (w->t > .1f) { if (in->sto_a != ea[w->test] || in->sto_b != eb[w->test]) { fail(w, WF_STO); break; } w->t = 0; if (++w->test == 4) { go(w, W_SUPPLY); } }
        break; }
    case W_SUPPLY: if (in->pg24 && in->pg18) go(w, W_READY); else if (w->t > 4) fail(w, WF_SUPPLY); break;                                             /* 24 V and 18 V start on their own about 1 s after the bus stands */
    case W_READY: if (in->i_bat > .4f) w->t_charge = 0; else w->t_charge += dt; if (start && closed && in->computer_alive && w->t_charge > .5f) go(w, W_RUN); break;      /* a charger is connected: no start */
    case W_RUN: if (!closed) go(w, W_STOPPING); if (!in->computer_alive) fail(w, WF_COMPUTER); if (w->t > .2f && (!in->sto_a || !in->sto_b)) fail(w, WF_STO); if (in->v_bus < 34) fail(w, WF_BUS); break;
    case W_STOPPING: if (w->t > 2.4f) go(w, w->faults ? W_FAULT : in->key ? W_TEST : W_OFF); break;       /* the button timers do the same without this program */
    case W_FAULT: break;                                                                                    /* only the key clears it */
    }
    static const bool ea[] = {false, true, false, false, false}, eb[] = {false, false, true, false, false};
    bool live = w->s == W_RUN || w->s == W_STOPPING; o->en_a = live || (w->s == W_TEST && ea[w->test]); o->en_b = live || (w->s == W_TEST && eb[w->test]);
    o->precharge = w->s == W_PRECHARGE; o->main_on = w->s >= W_TEST && !(w->s == W_FAULT && (w->faults & (WF_BATTERY|WF_PRECHARGE|WF_BRAKE|WF_HOT))); o->send_arm = w->s == W_RUN && w->t < .3f && w->t > .1f; o->send_stop = w->s == W_STOPPING;
    o->charging = w->s == W_READY && w->t_charge < .5f; o->fan = !(w->faults & WF_BATTERY) && w->s != W_OFF;                                                     /* a gassing cell must not be blown through the robot */
    float p = in->v_bat < 42 ? (in->v_bat-36)/6 : 1; if (in->t_cell > 50) { float q = (60-in->t_cell)/10; p = q < p ? q : p; } if (!in->fan_ok && p > .5f) p = .5f; o->power_limit = p < 0 ? 0 : p;
}
