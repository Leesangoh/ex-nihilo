/* The hand program against four simulated motors: random wire order, gear, stops, a spring in the joint, noisy sensors. */
#include "hand.h"
#include "../common/can_map.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int bad; static void check(const char *n, bool ok, float v, const char *u) { printf("%-74s %9.3f %-5s %s\n", n, v, u, ok ? "ok" : "FAILED"); bad += !ok; }
static float rnd(void) { return rand()/(float)RAND_MAX*2-1; }
static const float R[2] = {1.55f, .5f}, L[2] = {90e-6f, 45e-6f}, KT[2] = {.00657f, .0082f}, J[2] = {8.03e-5f, 3.07e-4f};
typedef struct { float i0, i1, w, th, load, lo, hi, zero; int perm[3], hp[3], dir, sdir; bool cut; } plant_t;
static hand_t h; static plant_t p[4]; static hand_in_t in; static hand_out_t o; static float hottest;
static uint8_t hall(const plant_t *q) { float e = fmodf(q->th*5+.35f, 2*M_PI); if (e < 0) e += 2*M_PI; int a = e < M_PI, b = fmodf(e+4*M_PI/3, 2*M_PI) < M_PI, c = fmodf(e+2*M_PI/3, 2*M_PI) < M_PI, v[3] = {a, b, c}; return q->cut ? 7 : (uint8_t)(v[q->hp[0]] | v[q->hp[1]] << 1 | v[q->hp[2]] << 2); }
static void step(void) {
    for (int k = 0; k < 4; k++) {
        plant_t *q = &p[k]; const finger_t *f = &FINGERS[4*h.p.block+k]; int m = f->palm; float g = 75.11f*f->ratio, dt = 1/HF/8, psi = KT[m]/7.5f;
        for (int i = 0; i < 8; i++) {
            float u[3]; for (int j = 0; j < 3; j++) u[q->perm[j]] = o.duty[k][j]*18; float n = (u[0]+u[1]+u[2])/3, va = u[0]-n, vb = (u[1]-u[2])*.57735f, t = q->th*5, c = cosf(t), s = sinf(t), we = q->w*5;
            if (o.on[k]) { float vd = va*c+vb*s, vq = -va*s+vb*c; q->i0 += dt*(vd-R[m]*q->i0+we*L[m]*q->i1)/L[m]; q->i1 += dt*(vq-R[m]*q->i1-we*(L[m]*q->i0+psi))/L[m]; } else q->i0 = q->i1 = 0;
            float x = q->th/g*q->dir, tl = q->load; if (x > q->hi) tl -= 60*(x-q->hi); if (x < q->lo) tl -= 60*(x-q->lo); q->w += dt*(KT[m]*q->i1*.93f+tl*q->dir/g-.018f*(m ? 1.7f : 1)/75.11f*tanhf(q->w/3))/(J[m]/75.11f/75.11f+2e-5f/g/g); q->th += dt*q->w;
        }
        float t = q->th*5, al = q->i0*cosf(t)-q->i1*sinf(t), be = q->i0*sinf(t)+q->i1*cosf(t), ph[3] = {al, -.5f*al+.866f*be, -.5f*al-.866f*be}; in.ia[k] = ph[q->perm[0]]+.01f*rnd(); in.ib[k] = ph[q->perm[1]]+.01f*rnd(); in.hall[k] = hall(q);
        in.enc[k] = (uint16_t)(int32_t)lrintf((q->th/g*q->dir*f->ratio*q->sdir+q->zero)/(2*M_PI)*65536+25*rnd()); in.enc_ok[k] = f->sensor;
    }
    in.vbus = 18; in.driver_ok = in.awake = true; hand_step(&h, &in, &o); for (int k = 0; k < 4; k++) hottest = fmaxf(hottest, h.m[k].heat);
}
static void wait(float t) { for (int i = 0; i < t*HF; i++) step(); }
static uint32_t ask(uint8_t op, int k, float a) { service_t q = {.op = op, .arg = (uint8_t)k, .a = a}, r; hand_rx(&h, 0x440u+4u*h.p.side+h.p.block, (uint8_t *)&q, 16); memcpy(&r, h.reply, 16); return r.c; }
static void command(const float q[4], float force, float t) { hand_command_t c = {0}; c.mode = 1; for (int k = 0; k < 4; k++) { c.q[4*h.p.block+k] = (int16_t)(q[k]/4*32767); c.force[4*h.p.block+k] = (uint8_t)(force*100); } for (int i = 0; i < t*HF; i++) { if (i % 80 == 0) hand_rx(&h, 0x300u+h.p.side, (uint8_t *)&c, 64); step(); } }
static float at(int k) { return p[k].th/75.11f/FINGERS[4*h.p.block+k].ratio*p[k].dir; }
int main(void) {
    static const int P[6][3] = {{0,1,2},{1,2,0},{2,0,1},{1,0,2},{0,2,1},{2,1,0}}; char s[90];
    for (int b = 0; b < 4; b++) {
        hand_init(&h, &(hand_param_t){0}, b & 1, (uint8_t)b); memset(&o, 0, sizeof o);
        for (int k = 0; k < 4; k++) { const finger_t *f = &FINGERS[4*b+k]; plant_t q = {.lo = f->q_min-(f->sensor ? .03f : .06f), .hi = f->q_max+(f->sensor ? .03f : .02f), .zero = 3*rnd(), .dir = rand() & 1 ? 1 : -1, .sdir = rand() & 1 ? 1 : -1}; memcpy(q.perm, P[rand() % 6], 12); memcpy(q.hp, P[rand() % 6], 12); q.th = (f->q_min+f->q_max)/2*75.11f*f->ratio*q.dir; p[k] = q; }
        wait(.02f); float e = 0; int done = 0; for (int k = 0; k < 4; k++) { ask(OP_SET, k, (float)(FINGERS[4*b+k].sensor ? p[k].sdir : 1)); ask(OP_CALIBRATE, k, 0); } wait(3.2f); for (int k = 0; k < 4; k++) done += h.m[k].cal_done;
        snprintf(s, 90, "block %d: wire order of four motors found", b); check(s, done == 4, done, "");
        for (int k = 0; k < 4; k++) if (!FINGERS[4*b+k].sensor) { float x0 = at(k); ask(OP_HOME, k, 0); wait(.25f); if (at(k) < x0) { h.m[k].s = HS_READY; ask(OP_SET, k, -1); ask(OP_HOME, k, 0); } wait(2.f); ask(OP_ZERO, k, at(k)); }           /* the tool asks a person which way the finger moved */
        wait(.05f); for (int k = 0; k < 4; k++) if (FINGERS[4*b+k].sensor) ask(OP_ZERO, k, at(k)); ask(OP_SAVE, 0, 0); wait(.05f); hand_param_t saved = h.p; check("  saved", hand_param_ok(&saved), 0, "");
        hand_init(&h, &saved, 0, 0); memset(&o, 0, sizeof o); wait(.02f); float a[4], z[4]; for (int k = 0; k < 4; k++) { const finger_t *f = &FINGERS[4*b+k]; a[k] = f->q_min+.8f*(f->q_max-f->q_min); z[k] = f->q_min+.1f*(f->q_max-f->q_min); }
        command(z, 1, 2.5f); for (int k = 0; k < 4; k++) e = fmaxf(e, fabsf(at(k)-z[k])); check("  new start, side swing feels for its ends, all at the first goal", e < .02f, e, "rad");
        command(a, 1, .35f); e = 0; for (int k = 0; k < 4; k++) e = fmaxf(e, fabsf(at(k)-a[k])); check("  70 % of the range in 0.35 s", e < .06f, e, "rad"); command(a, 1, .3f); e = 0; for (int k = 0; k < 4; k++) e = fmaxf(e, fabsf(at(k)-a[k])); check("  error at rest", e < .02f, e, "rad");
        int stop = 0; for (int j = 0; j < 160; j++) { float g[4]; for (int k = 0; k < 4; k++) { const finger_t *f = &FINGERS[4*b+k]; g[k] = f->q_min+(.5f+.5f*rnd())*(f->q_max-f->q_min); } command(g, 1, .06f+.2f*fabsf(rnd())); for (int k = 0; k < 4; k++) if (h.m[k].s == HS_FAULT) { stop++; h.m[k].faults = 0; h.m[k].s = HS_RUN; } } check("  160 random jumps of the goal: motors that switched off", stop == 0, stop, ""); command(a, 1, .6f);
        for (int k = 0; k < 4; k++) p[k].load = -fminf(.5f*(FINGERS[4*b+k].palm ? 1.4f : .55f)*FINGERS[4*b+k].ratio, .1f*FINGERS[4*b+k].kp); command(a, 1, .5f); e = 0; int run = 0; for (int k = 0; k < 4; k++) e = fmaxf(e, fabsf(at(k)-a[k])), run += h.m[k].s == HS_RUN; check("  pushed away: gives way like a spring", e > .04f && e < .14f && run == 4, e, "rad");
    }
    for (int k = 0; k < 4; k++) p[k].load = 0; float a[4] = {0, 3, 3, 0}, z0[4] = {0, .2f, .2f, .2f}; command(z0, 1, .6f); p[1].hi = p[2].hi = .7f; hottest = 0; command(a, 1, 60); check("finger pushes against something hard for 60 s, full force: hottest winding", hottest+48 < 122 && h.m[2].s == HS_RUN && h.m[3].s == HS_RUN, hottest+48, "C"); check("  force that is left there", h.m[2].iq*h.p.m[2].dir > .4f, h.m[2].iq*h.p.m[2].dir, "A");
    p[1].cut = true; wait(.01f); check("winding over 120 C: the cut-off kills the Hall signals, motor off after", h.m[1].s == HS_FAULT && !o.on[1], 5, "ms"); check("  the other three go on", h.m[0].s != HS_FAULT && h.m[2].s != HS_FAULT, 0, ""); p[1].cut = false;
    wait(.2f); check("computer silent: fingers soft", fabsf(h.m[2].iref) < .1f, h.m[2].iref, "A"); in.awake = false; hand_step(&h, &in, &o); in.awake = false; hand_step(&h, &in, &o); check("stop line drops: all four off", !o.on[0] && !o.on[2] && !o.on[3], 0, "");
    printf(bad ? "%d checks FAILED\n" : "all checks passed\n", bad); return bad;
}
