#include "hand.h"
#include "../common/can_map.h"
#include <math.h>
#include <string.h>
#define PI_F 3.14159265f
#define TS (1.f/HF)
#define PP 5
#define GEAR 75.11f
#define SLOW 16                 /* joint loop 1 kHz */
#define SIXTH (PI_F/3)
#define NOWHERE (-1 << 30)
/* 18 V windings, calculated in hardware/hand_motors. Heat: K/W winding to housing and J/K of the winding, both on the warm side, with the housing taken as 48 C */
typedef struct { float r, l, kt, i_max, i_cont, rth, cth, tau; } small_t;
static const small_t SM[2] = {{1.64f, 90e-6f, .00657f, 2.4f, .75f, 7.f, .55f, .95f}, {.53f, 45e-6f, .0082f, 3.9f, 1.5f, 5.f, 1.25f, 2.0f}};
const finger_t FINGERS[16] = {
    {"thumb_turn", 1, 1, 1.f, .698f, 1.955f, 3.5f}, {"thumb_lift", 1, 1, 1.879f, .349f, 1.222f, 9}, {"thumb_bend", 0, 1, 1.f, 0, 1.396f, 3.5f}, {"thumb_end", 0, 1, 1.f, 0, 1.484f, 3.5f},
    {"index_swing", 0, 0, 1.f, -.175f, .175f, 3.5f}, {"index_bend", 1, 1, 1.f, 0, 1.484f, 7}, {"index_curl", 0, 1, 1.f, 0, 1.571f, 3.5f}, {"middle_swing", 0, 0, 1.f, -.175f, .175f, 3.5f},
    {"middle_bend", 1, 1, 1.f, 0, 1.484f, 7}, {"middle_curl", 0, 1, 1.f, 0, 1.571f, 3.5f}, {"ring_swing", 0, 0, 1.f, -.175f, .175f, 3.5f}, {"ring_bend", 1, 1, 1.f, 0, 1.484f, 7},
    {"ring_curl", 0, 1, 1.f, 0, 1.571f, 3.5f}, {"little_swing", 0, 0, 1.f, -.175f, .175f, 3.5f}, {"little_bend", 1, 1, 1.f, 0, 1.484f, 7}, {"little_curl", 0, 1, 1.f, 0, 1.571f, 3.5f}};
static float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static float wrap(float a) { while (a > PI_F) a -= 2*PI_F; while (a < -PI_F) a += 2*PI_F; return a; }
static uint32_t sum(const hand_param_t *p) { uint32_t s = 0x811c9dc5u; const uint8_t *b = (const uint8_t *)p; for (unsigned i = 0; i < sizeof *p-4; i++) s = (s^b[i])*16777619u; return s; }
bool hand_param_ok(const hand_param_t *p) { return p->magic == HMAGIC && p->side < 2 && p->block < 4 && p->check == sum(p); }
void hand_init(hand_t *h, const hand_param_t *saved, uint8_t side, uint8_t block) {
    memset(h, 0, sizeof *h); h->tuned = hand_param_ok(saved);
    if (h->tuned) h->p = *saved; else { h->p.magic = HMAGIC; h->p.side = side; h->p.block = block; for (int m = 0; m < 4; m++) { h->p.m[m].dir = h->p.m[m].sdir = 1; memset(h->p.m[m].sector, -1, 8); } }
    for (int m = 0; m < 4; m++) h->m[m].place = NOWHERE; h->silent = 1 << 20;
}
static void fail(mstate_t *s, uint32_t f) { s->faults |= f; s->s = HS_FAULT; }

static void slow(hand_t *h, int k, const hand_in_t *in) {
    mstate_t *s = &h->m[k]; const finger_t *f = &FINGERS[4*h->p.block+k]; const small_t *c = &SM[f->palm]; const finger_param_t *p = &h->p.m[k]; const float dt = SLOW*TS, g = PP*GEAR*f->ratio;
    /* winding heat from the current. The cut-off sensors in the winding also switch the Hall sensors off on their own, which shows as a broken Hall code */
    float loss = 1.5f*c->r*(1+.0039f*(s->heat+28))*(s->id*s->id+s->iq*s->iq); s->heat += dt*(loss-s->heat/c->rth)/c->cth; float hot = 48+s->heat; if (hot > 125) fail(s, HF_HOT);
    s->q = s->th/g*p->dir+s->offset; s->dq = s->w/g*p->dir;
    if (f->sensor && in->enc_ok[k]) {
        s->qs = wrap(in->enc[k]*(2*PI_F/65536)*p->sdir-p->zero)/f->ratio;
        if (!s->placed) { s->offset += s->qs-s->q; s->q = s->qs; s->placed = true; }                      /* the angle sensor gives the start, the Hall steps the fine movement; a slow correction keeps them together */
        else { float e = wrap(s->qs-s->q); s->offset += .003f*e; if (s->s != HS_CALIB && fabsf(e) > .12f) { if (++s->bad_sensor > 60) fail(s, HF_SENSOR); } else s->bad_sensor = 0; }
    }
    float lim = c->i_max*clampf((118-hot)/20, 0, 1), top = c->tau*f->ratio;
    if (s->s == HS_RUN) {
        float kp = f->kp, vmax = 10/f->ratio, tau = kp*.02f*(clampf(50*(clampf(s->goal, f->q_min, f->q_max)-s->q), -vmax, vmax)-s->dq); tau = clampf(tau, -top*s->force, top*s->force);
        if (h->mode == 0 || h->silent > 100) tau = -kp*.004f*s->dq;                                          /* no command for 0.1 s: soft, only damped */
        s->iref = clampf(tau/(c->kt*GEAR*f->ratio*.93f), -lim, lim)*p->dir;
    } else if (s->s == HS_HOME) {                                                                          /* side swing: feel for both ends with little force */
        float v = s->phase ? -1.f : 1.f; if (s->hold < 0 || s->q*v > s->far+.01f) s->far = s->q*v, s->hold = s->hold < 0 ? s->hold+dt : 0; else s->hold += dt; s->iref = clampf(v+.25f*(v-s->dq), -1, 1)*.3f*c->i_max*p->dir;
        if (s->hold > .2f) { s->hold = -.1f; if (!s->phase) { s->end = s->q; s->phase = 1; } else { float wide = s->end-s->q, mid = (s->end+s->q)/2; if (wide < .25f || wide > 1.2f) fail(s, HF_CALIB); else { s->offset += p->zero-mid; s->q += p->zero-mid; s->placed = true; s->goal = 0; s->force = .3f; s->s = HS_RUN; h->mode = 1; h->silent = 0; } } }
    } else s->iref = 0;
}
/* the field turns slowly, two electrical turns forward and back. Each Hall code is written down with the angle at which it appears, so the order of the wires does not matter */
static float calib(hand_t *h, int k, float *amp) {
    mstate_t *s = &h->m[k]; const finger_t *f = &FINGERS[4*h->p.block+k]; finger_param_t *p = &h->p.m[k]; const float RUN = 1.2f; float t = s->cal_t; s->cal_t += TS; *amp = SM[f->palm].i_cont*fminf(t/.3f, 1);
    if (t < .4f) { s->cal_a = s->qs; return 0; } t -= .4f; if (t < RUN) s->cal_b = s->qs; if (t < 2*RUN) return t < RUN ? 4*PI_F*t/RUN : 4*PI_F*(2*RUN-t)/RUN;
    int n = 0, used = 0; float ref = 0, off = 0; bool ok = true;
    for (int i = 1; i < 7; i++) { float x = s->seen[i][0], y = s->seen[i][1]; if (x*x+y*y < 100) { ok = false; continue; } float a = atan2f(y, x); if (!n++) ref = a; float z = roundf(wrap(a-ref)/SIXTH); off += wrap(a-ref-z*SIXTH); int m = ((int)z+6) % 6; if (used >> m & 1) ok = false; used |= 1 << m; p->sector[i] = (int8_t)m; }
    p->ref = wrap(ref+off/6); if (f->sensor) { float d = wrap((s->cal_b-s->cal_a)*f->ratio);         /* the sensor may pass its own zero on the way */ if (fabsf(d) < .01f) ok = false; p->dir = d > 0 ? 1 : -1; }
    *amp = 0; s->place = NOWHERE; s->placed = false; if (ok) { s->cal_done = true; s->s = HS_READY; } else fail(s, HF_CALIB); return 0;
}
void hand_step(hand_t *h, const hand_in_t *in, hand_out_t *o) {
    if (h->n % SLOW == 0 && h->silent < 1 << 20) h->silent++;
    for (int k = 0; k < 4; k++) {
        mstate_t *s = &h->m[k]; const finger_t *f = &FINGERS[4*h->p.block+k]; const small_t *c = &SM[f->palm]; const finger_param_t *p = &h->p.m[k]; int raw = in->hall[k] & 7; float amp = 0, ang; s->since += TS;
        if (!in->awake && s->s != HS_FAULT) s->s = HS_OFF; if (in->awake && s->s == HS_OFF) s->s = HS_READY;            /* both stop lines are read back through the driver supply */
        if (raw == 0 || raw == 7) { if (++s->bad_hall > 80 && s->s != HS_OFF) fail(s, HF_HALL); } else s->bad_hall = 0;
        if (s->s == HS_CALIB) { ang = calib(h, k, &amp); if (s->s == HS_CALIB && s->cal_t > .4f && raw && raw != 7) { s->seen[raw][0] += cosf(ang); s->seen[raw][1] += sinf(ang); } s->iq = s->iq; }
        else {
            int now = raw == 0 || raw == 7 ? -1 : p->sector[raw];
            if (now >= 0) {
                if (s->place == NOWHERE) { s->place = now; s->th = p->ref+now*SIXTH; s->w = 0; s->since = 1; }
                int d = (now-s->place % 6+9+600000) % 6-3; if (d) {                                                     /* passed a sensor edge: here the angle is known exactly */
                    s->place += d; float edge = p->ref+s->place*SIXTH-(d > 0 ? SIXTH/2 : -SIXTH/2), v = (d > 0 ? SIXTH : -SIXTH)/fmaxf(s->since, TS); bool turned = d*s->way < 0; s->way = d > 0 ? 1 : -1; float fast = !turned && s->since < 12*TS && s->w*v > 0 ? 1 : 0; s->w = turned ? 0 : s->w*v > 0 ? s->w+(fast > 0 ? .25f : .6f)*(v-s->w) : .3f*v;      /* back over the same edge: that says nothing about the speed */
                    edge += .5f*s->w*TS; s->th = fast > 0 ? s->th+.35f*(edge-s->th) : edge; s->since = 0;      /* the edge is seen up to one step late, so at speed it only pulls the angle, it does not set it */
                }
            }
            float most = SIXTH/fmaxf(s->since-TS, TS); s->w = clampf(s->w, -most, most); float mid = p->ref+s->place*SIXTH; s->th = clampf(s->th+s->w*TS, mid-SIXTH*.75f, mid+SIXTH*.75f); ang = s->th;
        }
        float al = in->ia[k], be = (in->ia[k]+2*in->ib[k])*.57735027f, cs = cosf(ang), sn = sinf(ang); s->id = al*cs+be*sn; s->iq = -al*sn+be*cs;
        if (fabsf(in->ia[k])+fabsf(in->ib[k]) > 3.2f*c->i_max) { if (++s->bad_i > 3) fail(s, HF_CURRENT); } else s->bad_i = 0;
        if (!in->driver_ok && s->s != HS_OFF) { if (s->s != HS_FAULT) fail(s, HF_DRIVER); }
        if ((h->n+(uint32_t)k*4) % SLOW == 0) slow(h, k, in);
        bool on = s->s == HS_RUN || s->s == HS_CALIB || s->s == HS_HOME; o->on[k] = on; if (!on) { o->duty[k][0] = o->duty[k][1] = o->duty[k][2] = 0; s->vd = s->vq = s->iref = 0; continue; }
        float wb = 2*PI_F*900, kp = wb*c->l, ki = wb*c->r*TS, vm = .5f*in->vbus*1.1f, idr = s->s == HS_CALIB ? amp : 0, iqr = s->s == HS_CALIB ? 0 : s->iref, ed = idr-s->id, eq = iqr-s->iq, we = s->s == HS_CALIB ? 0 : s->w;
        float vd = kp*ed+s->vd-we*c->l*s->iq, vq = kp*eq+s->vq+we*c->kt/(1.5f*PP), v = sqrtf(vd*vd+vq*vq); if (v > vm) { vd *= vm/v; vq *= vm/v; } else { s->vd = clampf(s->vd+ki*ed, -vm, vm); s->vq = clampf(s->vq+ki*eq, -vm, vm); }
        float t2 = ang+1.5f*TS*we, c2 = cosf(t2), s2 = sinf(t2), va = vd*c2-vq*s2, vb = vd*s2+vq*c2, a = va, b = -.5f*va+.8660254f*vb, e = -.5f*va-.8660254f*vb, z = -.5f*(fmaxf(a, fmaxf(b, e))+fminf(a, fminf(b, e)));
        o->duty[k][0] = clampf(.5f+(a+z)/in->vbus, 0, 1); o->duty[k][1] = clampf(.5f+(b+z)/in->vbus, 0, 1); o->duty[k][2] = clampf(.5f+(e+z)/in->vbus, 0, 1);
    }
    h->n++;
}
static void service(hand_t *h, const service_t *q) {                                                    /* arg: motor 0 to 3 */
    int k = q->arg & 3; mstate_t *s = &h->m[k]; const finger_t *f = &FINGERS[4*h->p.block+k]; finger_param_t *p = &h->p.m[k]; service_t r = {.op = q->op, .arg = q->arg, .count = q->count}; bool still = s->s == HS_READY || s->s == HS_FAULT || s->s == HS_OFF;
    switch (q->op) {
    case OP_PING: r.a = s->q; r.b = f->sensor; r.c = (uint32_t)s->s | (uint32_t)s->cal_done << 8 | (uint32_t)h->tuned << 9 | (uint32_t)s->placed << 10 | s->faults << 16; break;
    case OP_CALIBRATE: if (s->s == HS_READY || s->s == HS_FAULT) { memset(s->seen, 0, sizeof s->seen); s->faults = 0; s->cal_t = 0; s->cal_done = false; s->vd = s->vq = 0; s->s = HS_CALIB; r.c = 1; } break;
    case OP_SET: if (still) { p->sdir = q->a < 0 ? -1 : 1; if (!f->sensor) p->dir = p->sdir; s->placed = false; r.c = 1; } break;   /* which way the sensor counts; side swing: which way the motor turns */
    case OP_HOME: if ((s->s == HS_READY || s->s == HS_RUN) && !f->sensor) { s->s = HS_HOME; s->phase = 0; s->hold = -.1f; r.c = 1; } break;
    case OP_ZERO: if (still || s->s == HS_RUN) { if (f->sensor) { p->zero = wrap(p->zero+(s->qs-q->a)*f->ratio); s->placed = false; } else { p->zero += q->a-s->q; s->offset += q->a-s->q; } r.a = p->zero; r.c = 1; } break;
    case OP_SAVE: h->p.check = sum(&h->p); h->save = h->tuned = true; r.c = 1; break;
    default: return; }
    memcpy(h->reply, &r, 16); h->has_reply = true;
}
void hand_rx(hand_t *h, uint32_t id, const uint8_t *b, int len) {
    if (id == 0x001) h->mode = 0;
    else if (id == 0x010) for (int k = 0; k < 4; k++) { mstate_t *s = &h->m[k]; if (s->s == HS_FAULT) { s->faults = 0; s->s = HS_OFF; s->bad_hall = s->bad_i = s->bad_sensor = 0; s->placed = false; } }
    else if (id == 0x300u+h->p.side && len == 64) {
        hand_command_t c; memcpy(&c, b, 64); h->silent = 0; h->mode = c.mode; if (!h->tuned) return;
        for (int k = 0; k < 4; k++) { mstate_t *s = &h->m[k]; int i = 4*h->p.block+k; if (s->s == HS_READY && c.mode == 1) { if (s->placed) s->s = HS_RUN; else if (!FINGERS[i].sensor) { s->s = HS_HOME; s->phase = 0; s->hold = -.1f; } } if (s->s != HS_HOME) { s->goal = c.q[i]*(4/32767.f); s->force = clampf(c.force[i]*.01f, 0, 1); } }
    }
    else if (id == 0x440u+4u*h->p.side+h->p.block && len == 16) { service_t q; memcpy(&q, b, 16); service(h, &q); }
}
void hand_status(const hand_t *h, uint8_t out[32]) {
    hand_status_t r; memset(&r, 0, sizeof r); for (int k = 0; k < 4; k++) { const mstate_t *s = &h->m[k]; r.q[k] = (int16_t)(clampf(s->q/4, -1, 1)*32767); r.current[k] = (int8_t)clampf(s->iq*h->p.m[k].dir*20, -127, 127); r.temp[k] = (uint8_t)clampf(48+s->heat+40, 0, 255); r.state[k] = (uint8_t)s->s; r.fault[k] = (uint8_t)s->faults; } memcpy(out, &r, 32);
}
