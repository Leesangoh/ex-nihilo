/* Frames, saved parameters and the first set-up of a wrist rod: phase order, end stop, table of the position sensors, new start at any place. */
#include "node.h"
#include "../common/can_map.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int bad; static void check(const char *n, bool ok, float v, const char *u) { printf("%-74s %9.3f %-5s %s\n", n, v, u, ok ? "ok" : "FAILED"); bad += !ok; }
static float rnd(void) { return rand()/(float)RAND_MAX*2-1; }
/* rod: 0.02 kg hand share, screw, friction, rubber at both ends */
typedef struct { float id, iq, w, th, off; int swap; } plant_t;
static const motor_t *W = &MOTORS[MOTOR_W];
static float field(float q, int i) { float x = (q*10-(-9.f+6.f*i))*1.f, d = 4.2f, r2 = d*d+x*x; return 4000*(2*d*d-x*x)/powf(r2, 2.5f)*d*d*d/2*.45f; }      /* four sensors 6 mm apart, magnet passes at 4.2 mm */
static void step(node_t *n, plant_t *p, input_t *in, output_t *o) {
    float dt = 1/F_CTRL/10, psi = W->kt/(1.5f*W->pole_pairs), R = W->r20*1.1f;
    for (int i = 0; i < 10; i++) {
        float t = p->th*W->pole_pairs, we = p->w*W->pole_pairs, vd = 0, vq = 0; bool on = o->enable;
        if (on) { float m = (o->da+o->db+o->dc)/3, a = (o->da-m)*48, b = (o->db-m)*48, c = (o->dc-m)*48; if (p->swap) { float x = b; b = c; c = x; } float be = (b-c)*.57735f; vd = a*cosf(t)+be*sinf(t); vq = -a*sinf(t)+be*cosf(t); p->id += dt*(vd-R*p->id+we*W->l_q*p->iq)/W->l_q; p->iq += dt*(vq-R*p->iq-we*(W->l_q*p->id+psi))/W->l_q; } else p->id = p->iq = 0;
        float q = p->th/W->gear, tl = 0; if (q > 1.2175f) tl = -2500*(q-1.2175f); if (q < -1.17f) tl = -2500*(q+1.17f); tl -= .05f*tanhf(p->w/2); p->w += dt*(W->kt*p->iq+tl/W->gear-1e-5f*p->w)/2.4e-6f; p->th += dt*p->w;
    }
    float t = p->th*W->pole_pairs, al = p->id*cosf(t)-p->iq*sinf(t), be = p->id*sinf(t)+p->iq*cosf(t), k = .008f; in->ia = al+k*rnd(); in->ib = -.5f*al+.866f*be+k*rnd(); in->ic = -.5f*al-.866f*be+k*rnd(); if (p->swap) { float x = in->ib; in->ib = in->ic; in->ic = x; }
    in->vbus = 48; in->t_winding = 40; in->t_case = 35; in->gate_supply = in->enc_ok = true; in->enc_motor = (uint16_t)(int32_t)lrintf((p->th+p->off)/(2*M_PI)*65536+6*rnd()); for (int i = 0; i < 4; i++) { float v = 2048+field(p->th/W->gear, i)+1.2f*rnd(); n->rod_raw[i] = (int16_t)(v > 4095 ? 4095 : v < 0 ? 0 : v); }
    static int c; if (c % 50 == 0) in->enc_joint = rod_angle(n); drive_step(&n->d, in, o); if (++c % 50 == 0) node_ms(n);
}
static void ask(node_t *n, uint8_t op, uint8_t arg, float a, service_t *r) { service_t q = {.op = op, .arg = arg, .a = a}; n->has_reply = false; node_rx(n, 0x400u+n->node, (uint8_t *)&q, 16); memcpy(r, n->reply, 16); }
int main(void) {
    node_t n; plant_t p = {.off = 1.7f, .swap = 1, .th = 13.3f}; input_t in = {0}; output_t o = {0}; service_t r; node_init(&n, &(param_t){0}, 28);
    for (int i = 0; i < 100; i++) step(&n, &p, &in, &o); node_rx(&n, 0x010, 0, 0); check("new board: the start button does nothing", n.d.state == ST_OFF, n.d.state, "");
    ask(&n, OP_CALIBRATE, 0, .8f, &r); check("calibration starts", r.arg == 1, r.arg, ""); for (int i = 0; i < 12*F_CTRL && n.d.state == ST_CALIB; i++) step(&n, &p, &in, &o); check("  phase order found by itself", n.d.cal_done && n.d.j.swap == 1, n.d.j.swap, "");
    /* against the lower stop with little current, that is where 0 is known from */
    n.d.j.q_min = -9; n.d.j.q_max = 9; for (int i = 0; i < 6*F_CTRL; i++) { if (i%100 == 0) drive_command(&n.d, &(command_t){0, -.8f, 0, .4f, 0}); step(&n, &p, &in, &o); } n.d.state = ST_READY; for (int i = 0; i < 2000; i++) step(&n, &p, &in, &o);
    check("  rod stands at the lower stop", fabsf(p.th/W->gear+1.17f) < .01f, p.th/W->gear*10, "mm"); n.d.j.q_min = -1.15f; n.d.j.q_max = 1.2f;
    ask(&n, OP_ZERO, 0, -1.17f, &r); for (int i = 0; i < 2000; i++) step(&n, &p, &in, &o); check("  zero set", r.arg == 1 && fabsf(n.d.q-p.th/W->gear) < .01f, (n.d.q-p.th/W->gear)*10, "mm");
    ask(&n, OP_SWEEP, 0, 0, &r); check("sweep starts", r.arg == 1, r.arg, ""); int t = 0; for (; t < 30*F_CTRL && n.sweep >= 0; t++) step(&n, &p, &in, &o); check("  table of 48 points written", n.sweep < 0 && n.d.state == ST_READY, t/F_CTRL, "s");
    ask(&n, OP_SAVE, 0, 0, &r); check("  saved", r.arg == 1 && param_ok(&n.p), r.arg, ""); param_t saved = n.p; param_t broken = saved; broken.rod[5][1] ^= 4; check("  one wrong bit in the memory is noticed", !param_ok(&broken), 0, "");
    float e = 0, ec = 0; for (int k = 0; k < 40; k++) { float q = -1.14f+2.3f*k/39; p = (plant_t){.off = 1.7f, .swap = 1, .th = q*W->gear}; o = (output_t){0}; node_init(&n, &saved, 28); for (int i = 0; i < 4; i++) n.rod_raw[i] = (int16_t)fminf(4095, 2048+field(q, i)+rnd()); in = (input_t){0}; in.enc_joint = rod_angle(&n); float err = rod_position(n.p.rod, n.rod_raw, 0), x = fabsf(ROD_MIN+.05f*err-q); if (x*10 > .2f) printf("   at %.2f mm: %.2f mm off\n", q*10, x*10); ec = fmaxf(ec, x); for (int i = 0; i < 100; i++) step(&n, &p, &in, &o); e = fmaxf(e, fabsf(n.d.q-p.th/W->gear)); }
    check("40 new starts: worst position from the four sensors alone", ec*10 < .3f, ec*10, "mm"); check("  after the motor angle picked the right turn", e*10 < .05f, e*10, "mm");
    node_rx(&n, 0x010, 0, 0); uint8_t f[64]; memset(f, 0xff, 64); int16_t q16 = (int16_t)(.5f/4*32767); uint32_t c = 15u | 2u << 12 | 2048u << 20; memcpy(f+32, &q16, 2); memset(f+34, 0, 2); memcpy(f+36, &c, 4); float te = 0; for (int i = 0; i < F_CTRL; i++) { if (i%100 == 0) node_rx(&n, 0x103, f, 64); step(&n, &p, &in, &o); } te = p.th/W->gear;
    check("command frame moves the rod to 5 mm", fabsf(te-.5f) < .03f && n.d.state == ST_RUN, te*10, "mm"); uint8_t s[16]; node_status(&n, &in, s); const joint_status_t *js = (void *)s; check("  status frame says the same", fabsf(js->q*4/32767.f-te) < .001f && js->state == ST_RUN, js->q*40/32767.f, "mm");
    for (int i = 0; i < .2f*F_CTRL; i++) step(&n, &p, &in, &o); check("no more frames: stops by itself", n.d.state == ST_STOPPING, n.d.state, "");
    printf(bad ? "%d checks FAILED\n" : "all checks passed\n", bad); return bad;
}
