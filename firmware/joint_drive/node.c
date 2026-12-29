#include "node.h"
#include "joints.h"
#include "../common/can_map.h"
#include <math.h>
#include <string.h>
#define PI_F 3.14159265f
uint32_t param_sum(const param_t *p) { uint32_t s = 0x811c9dc5u; const uint8_t *b = (const uint8_t *)p; for (unsigned i = 0; i < sizeof *p-4; i++) s = (s^b[i])*16777619u; return s; }
bool param_ok(const param_t *p) { return p->magic == PARAM_MAGIC && p->node < JOINT_COUNT && p->check == param_sum(p); }
static void apply(node_t *n) { joint_t *j = &n->d.j; j->elec_offset = n->p.elec_offset; j->joint_zero = n->p.joint_zero; j->turn_zero = n->p.turn_zero; j->dir = n->p.dir; j->jdir = n->p.jdir; j->swap = n->p.swap; }
void node_init(node_t *n, const param_t *saved, uint8_t node) {
    memset(n, 0, sizeof *n); n->tuned = param_ok(saved); if (n->tuned) n->p = *saved; else { n->p.magic = PARAM_MAGIC; n->p.node = node; n->p.dir = n->p.jdir = 1; n->p.turn_zero = NAN; }
    n->node = n->p.node; drive_init(&n->d, JOINTS[n->node].motor, &JOINTS[n->node].j); apply(n); fuse_t f[2]; int k = fuses_of(n->node, f); drive_fuses(&n->d, n->node, f, k); n->sweep = -1;
}
static float un(uint32_t v, int bits, float m) { return ((float)v/((1u << bits)-1)*2-1)*m; }
static float i16f(int16_t v, float m) { return v*(m/32767); }
static void service(node_t *n, const service_t *q) {
    drive_t *d = &n->d; service_t r = {.op = q->op, .count = q->count}; bool still = d->state == ST_READY || d->state == ST_OFF || d->state == ST_FAULT;
    switch (q->op) {
    case OP_PING: r.arg = (uint8_t)d->state; r.a = d->q; r.b = d->m->i_cont; r.c = (uint32_t)n->tuned | (uint32_t)d->cal_done << 1 | (uint32_t)(n->sweep >= 0) << 2 | (uint32_t)(n->home_t > 0) << 3; break;
    case OP_CALIBRATE: r.arg = drive_calibrate(d, q->a); break;
    case OP_ZERO: r.arg = still && (d->cal_done || n->tuned) && fabsf(q->a) < 3.2f; if (r.arg) { drive_zero(d, q->a); if (IS_ROD(d)) { d->j.joint_zero = 0; d->theta_m = q->a*d->m->gear*d->j.dir; d->n = 1; d->first = false; } } r.a = d->j.joint_zero; r.b = d->j.turn_zero; break;
    case OP_SET: if (q->arg == 1 && still) { d->j.jdir = q->a < 0 ? -1 : 1; d->n = 0; d->first = true; if (d->state == ST_FAULT) { d->state = ST_OFF; d->faults = 0; } r.arg = 1; } break;                               /* joint sensor counts the other way */
    case OP_SWEEP: r.arg = IS_ROD(d) && d->state == ST_READY; if (r.arg) { n->sweep = 0; n->sweep_q = d->q; } break;
    case OP_HOME: r.arg = IS_ROD(d) && d->state == ST_READY && d->cal_done; if (r.arg) { n->home_t = 1e-6f; d->j.q_min = -9; d->j.q_max = 9; } break;      /* screw down gently until it stands on the rubber: that place is known */
    case OP_SAVE: if (still && (d->cal_done || n->tuned)) { joint_t *j = &d->j; n->p.elec_offset = j->elec_offset; n->p.joint_zero = j->joint_zero; n->p.turn_zero = j->turn_zero; n->p.dir = (int8_t)j->dir; n->p.jdir = (int8_t)j->jdir; n->p.swap = j->swap; n->p.check = param_sum(&n->p); n->save = n->tuned = true; r.arg = 1; } break;
    case OP_READ: { const float v[] = {d->j.elec_offset, d->j.joint_zero, d->j.turn_zero, (float)d->j.dir, (float)d->j.jdir, (float)d->j.swap}; if (q->arg < 6) { r.arg = q->arg; r.a = v[q->arg]; } break; }
    default: return; }
    memcpy(n->reply, &r, 16); n->has_reply = true;
}
void node_rx(node_t *n, uint32_t id, const uint8_t *b, int len) {
    if (id == 0x001) drive_stop(&n->d);
    else if (id == 0x010) { if (n->tuned) drive_arm(&n->d); }                                       /* without saved parameters nothing ever switches on, except for the calibration */
    else if (id == 0x100u+(n->node >> 3) && len == 64) {
        uint32_t a, c; memcpy(&a, b+8*(n->node & 7), 4); memcpy(&c, b+8*(n->node & 7)+4, 4);
        command_t m = {i16f((int16_t)(a & 0xffff), 4), i16f((int16_t)(a >> 16), 30), (c & 0xfff)*KP_UNIT(n->node), (c >> 12 & 0xff)*KD_UNIT(n->node), un(c >> 20, 12, 400)}; if (n->sweep < 0 && n->home_t <= 0 && c != 0xffffffffu) drive_command(&n->d, &m);
    }
    else if (id >= 0x200 && id < 0x220 && len == 16) drive_peer(&n->d, (uint8_t)(id-0x200), ((const joint_status_t *)b)->i_bus*.5f);
    else if (id == 0x400u+n->node && len == 16) { service_t q; memcpy(&q, b, 16); if (q.op == OP_CALIBRATE && (n->d.state == ST_OFF || n->d.state == ST_FAULT)) drive_arm(&n->d); service(n, &q); }
}
static int16_t s16(float v, float m) { v = v/m*32767; return (int16_t)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); }
static uint8_t u8(float v) { return (uint8_t)(v < 0 ? 0 : v > 255 ? 255 : v); }
int node_status(node_t *n, const input_t *in, uint8_t out[16]) {
    const drive_t *d = &n->d; float i = d->i_bus*2; joint_status_t s = {s16(d->q, 4), s16(d->dq, 30), s16(d->tau_est, 400), (uint16_t)(in->vbus*100), u8(in->t_winding+40), u8(in->t_case+40), (uint8_t)d->state, (int8_t)(i > 127 ? 127 : i < -127 ? -127 : i), (uint16_t)d->faults, u8(d->share*100), n->tuned};
    memcpy(out, &s, 16); return 16;
}
/* wrist rods: the screw is driven slowly from one end to the other while the four field sensors are written down against the motor angle */
void node_ms(node_t *n) {
    n->ms++; drive_t *d = &n->d;
    if (n->home_t > 0) {
        bool ok = d->state == ST_READY || d->state == ST_RUN; if (ok) { command_t c = {0, -.8f, 0, .5f, 0}; drive_command(d, &c); n->home_t = d->dq < -.05f ? 1e-6f : n->home_t+1e-3f; if (n->home_t < .5f) return; d->state = ST_READY; drive_zero(d, ROD_STOP); d->j.joint_zero = 0; d->theta_m = ROD_STOP*d->m->gear*d->j.dir; d->n = 1; d->first = false; d->q = ROD_STOP; }
        n->home_t = 0; d->j.q_min = JOINTS[n->node].j.q_min; d->j.q_max = JOINTS[n->node].j.q_max; return;
    }
    if (n->sweep < 0) return; if (d->state != ST_READY && d->state != ST_RUN) { n->sweep = -1; d->j.q_min = JOINTS[n->node].j.q_min; d->j.q_max = JOINTS[n->node].j.q_max; return; }
    float end = ROD_MIN+ROD_STEP*(ROD_POINTS-1), v = .6f*1e-3f; int k = n->sweep; static const float TOL = .006f;
    float want = ROD_MIN+ROD_STEP*k, lo = JOINTS[n->node].j.q_min-.035f, hi = JOINTS[n->node].j.q_max+.005f; d->j.q_min = lo; d->j.q_max = hi; float aim = want < lo ? lo : want > hi ? hi : want; n->sweep_q += n->sweep_q < aim ? fminf(v, aim-n->sweep_q) : -fminf(v, n->sweep_q-aim);
    command_t c = {n->sweep_q, 0, 30, 1.f, 0}; drive_command(d, &c); (void)end;
    if (fabsf(d->q-aim) < TOL && n->sweep_q == aim) { for (int i = 0; i < 4; i++) n->p.rod[k][i] = n->rod_raw[i]; if (++n->sweep >= ROD_POINTS) { n->sweep = -1; d->state = ST_READY; d->j.q_min = JOINTS[n->node].j.q_min; d->j.q_max = JOINTS[n->node].j.q_max; } }
}
float rod_position(const int16_t t[ROD_POINTS][4], const int16_t raw[4], float *err) {
    float best = 1e12f, at = -1; bool any = false;
    for (int k = 0; k+1 < ROD_POINTS; k++) {                                                     /* nearest point on each piece of the stored curve */
        float a = 0, b = 0, c = 0; for (int i = 0; i < 4; i++) { float s = t[k+1][i]-t[k][i], r = raw[i]-t[k][i]; a += s*s; b += s*r; c += r*r; } if (a > 0) any = true;
        float u = a > 0 ? b/a : 0; u = u < 0 ? 0 : u > 1 ? 1 : u; float e = c-2*u*b+u*u*a; if (e < best) { best = e; at = k+u; }
    }
    if (err) *err = sqrtf(best); return any ? at : -1;
}
uint16_t rod_angle(const node_t *n) {
    const drive_t *d = &n->d; float e, k = n->sweep >= 0 || d->state == ST_CALIB ? -1 : rod_position(n->p.rod, n->rod_raw, &e), q = k < 0 ? d->theta_m/d->m->gear*d->j.dir : ROD_MIN+ROD_STEP*k;   /* before the table exists the motor angle has to do */
    return (uint16_t)(int32_t)lrintf(q/(2*PI_F)*65536);
}
