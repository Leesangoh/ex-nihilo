/* Everything electric in the robot, simulated, with the real programs inside: 30 joint drives, 8 hand controllers with 32 motors, power box, battery chip,
   four CAN lines and the fast program of the computer. The bodies move in MuJoCo (whole_robot.py), which hands over joint angles and takes back torques.
   A drive with bench = 1 is not connected to the body yet and turns a small load of its own: that is how it is set up before assembly. */
#include "../firmware/joint_drive/node.h"
#include "../firmware/joint_drive/joints.h"
#include "../firmware/hand/hand.h"
#include "../firmware/power_box/box.h"
#include "../firmware/common/can_map.h"
#include "../computer/link.h"
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define SUB 4
#define Q 512
typedef struct { int from, len; uint32_t id; uint8_t d[64]; } frame_t;
typedef struct { frame_t q[Q]; int n; double busy; frame_t now; bool on; double load, t0; uint32_t sent, late; } line_t;
typedef struct { float id, iq; double th, w; float off, jzero, load; int swap, dir, jdir; int32_t dropped; } motor_state_t;
typedef struct { float i0, i1; double th, w; float zero; int perm[3], hp[3], dir, sdir; bool cut; } small_state_t;
typedef struct {
    double t; long k; uint32_t rng; panel_t panel; link_t link;
    node_t node[NJ]; input_t in[NJ]; output_t out[NJ]; motor_state_t mot[NJ]; int bench[NJ]; param_t saved[NJ]; bool has_saved[NJ];
    hand_t hand[8]; hand_in_t hin[8]; hand_out_t hout[8]; small_state_t sm[8][4]; int hbench[2]; hand_param_t hsaved[8]; bool has_hsaved[8];
    box_t box; box_in_t bin; box_out_t bout; bool switched, main_on; double t_on; double vbus, ibat, ocv, cap, rbat; bool brake; double e_brake, en_d, en_s; bool d_on, s_on; double ca, cb, i_peak, e_used;
    int key, start, stop_a, stop_b, computer_on, cut_line, imu_on; double bms_t; float cell_min;
    line_t line[LINES]; int logn; double fuse_i2[12], node_i[NJ], tau_sum[NJ]; double i_line[NJ];
} world_t;
static world_t *G; static float rnd(void) { G->rng = G->rng*1664525u+1013904223u; return (int32_t)G->rng*(1/2147483648.f); }
/* ------------------------------------------------ battery chip */
static uint8_t mem[0x400], buf[34]; static uint16_t addr; static bool cfg;
static void nowait(int us) { (void)us; }
static bool bq_wr(uint8_t r, const uint8_t *d, int n) {
    if (r == 0x3E) { addr = (uint16_t)(d[0] | d[1] << 8); if (addr == 0x90) cfg = true; if (addr == 0x92) cfg = false; if (addr == 0x95) { G->switched = G->main_on = false; } if (addr == 0x96 && !G->switched) { G->switched = true; G->t_on = G->t; } memcpy(buf, d+2, (size_t)(n-2)); if (n == 2 && addr >= 0x9180) memcpy(buf, mem+addr-0x9100, 4); }
    if (r == 0x60) { uint8_t s = (uint8_t)(addr+(addr >> 8)); int k = d[1]-4; for (int i = 0; i < k; i++) s = (uint8_t)(s+buf[i]); if ((uint8_t)~s == d[0] && cfg) memcpy(mem+addr-0x9100, buf, (size_t)k); }
    return true; }
static bool bq_rd(uint8_t r, uint8_t *d, int n) {
    if (r == 0x3E) { d[0] = (uint8_t)addr; d[1] = (uint8_t)(addr >> 8); return true; } if (r == 0x40) { memcpy(d, buf, (size_t)n); return true; } if (n == 1) { d[0] = 0; return true; }
    double cell = (G->ocv-G->ibat*G->rbat)/13, v = 0; if (r >= 0x14 && r < 0x34) { int c = (r-0x14)/2; v = c < 12 || c == 15 ? cell*1000 : 0; } if (r == 0x34) v = cell*13*100; if (r == 0x38) v = G->vbus*100; if (r == 0x3A) v = -G->ibat*100; if (r == 0x70 || r == 0x74) v = 3032; int16_t x = (int16_t)(v > 32767 ? 32767 : v < -32767 ? -32767 : v); d[0] = (uint8_t)x; d[1] = (uint8_t)(x >> 8); return true; }
static const bq_bus_t BUS = {bq_wr, bq_rd, nowait};
/* ------------------------------------------------ CAN: one frame at a time on each line, lowest number first */
static double frame_time(int len) { return 32e-6+(len ? (8*len+(len > 16 ? 21 : 17)+10)*1.12/5e6 : 25/5e6); }
static void put(int line, int from, uint32_t id, const void *d, int len) { line_t *l = &G->line[line]; if (l->n >= Q) { l->late++; return; } for (int i = 0; i < l->n; i++) if (l->q[i].from == from && l->q[i].id == id && id < 0x400) { memcpy(l->q[i].d, d, (size_t)len); if (len) l->late++; return; } frame_t *f = &l->q[l->n++]; f->from = from; f->id = id; f->len = len; if (len) memcpy(f->d, d, (size_t)len); }
static void from_pc(void *c, int line, uint32_t id, const uint8_t *d, int len) { (void)c; put(line, 100, id, d, len); }
static void deliver(int line, const frame_t *f) {
    if (line == G->cut_line) return;
    for (int i = 0; i < NJ; i++) if (node_line(i) == line && f->from != i) node_rx(&G->node[i], f->id, f->d, f->len);
    if (line >= 2) for (int b = 0; b < 4; b++) { int h = 4*(line-2)+b; if (f->from != 32+h) hand_rx(&G->hand[h], f->id, f->d, f->len); }
    if (line == 1 && f->from != 50) box_rx(&G->box, f->id, f->d, f->len);
    if (f->from != 100 && G->computer_on && G->s_on) link_rx(&G->link, line, f->id, f->d, f->len);
}
static void lines(void) {
    for (int k = 0; k < LINES; k++) { line_t *l = &G->line[k];
        while (1) { if (l->on) { if (l->busy > G->t) break; l->on = false; l->sent++; deliver(k, &l->now); } if (!l->n) break; int b = 0; for (int i = 1; i < l->n; i++) if (l->q[i].id < l->q[b].id) b = i; l->now = l->q[b]; l->q[b] = l->q[--l->n]; double dt = frame_time(l->now.len), s = l->busy > G->t-2e-5 ? l->busy : G->t; l->busy = s+dt; l->load += dt; l->on = true; } }
}
/* ------------------------------------------------ joint motors */
static float hall_field(float q, int i) { float x = q*10-(-10.f+5.f*i), d = 4.2f, r2 = d*d+x*x; return 4000*(2*d*d-x*x)/powf(r2, 2.5f)*d*d*d/2*.45f; }
static float LOAD[] = {.35f, .30f, .20f, .03f, .012f, .025f};
static double motor(int n, bool gate, double bus) {
    motor_state_t *p = &G->mot[n]; output_t *o = &G->out[n]; const motor_t *m = G->node[n].d.m; const float dt = 1/F_CTRL/SUB, psi = m->kt/(1.5f*m->pole_pairs), R = m->r20*1.1f; double ib = 0; bool on = o->enable && gate; float tq = 0;
    if (!on) p->id = p->iq = 0; else {
        float g = (o->da+o->db+o->dc)/3, a = (o->da-g)*(float)bus, b = (o->db-g)*(float)bus, c = (o->dc-g)*(float)bus; if (p->swap) { float x = b; b = c; c = x; } float be = (b-c)*.57735f, th0 = (float)fmod(p->th*m->pole_pairs, 2*M_PI), we = (float)p->w*m->pole_pairs, cs = cosf(th0), sn = sinf(th0), dc = cosf(we*dt), ds = sinf(we*dt);
        for (int i = 0; i < SUB; i++) { float vd = a*cs+be*sn, vq = -a*sn+be*cs; p->id += dt*(vd-R*p->id+we*m->l_q*p->iq)/m->l_q; p->iq += dt*(vq-R*p->iq-we*(m->l_q*p->id+psi))/m->l_q; ib += 1.5f*(vd*p->id+vq*p->iq)/bus/SUB; tq += p->iq*m->kt/SUB; float x = cs*dc-sn*ds; sn = sn*dc+cs*ds; cs = x; }
    }
    if (G->bench[n]) { double q = p->th/m->gear*p->dir, jt = LOAD[JOINTS[n].motor], tl = 0, hi = 9, lo = -9; if (IS_ROD(&G->node[n].d)) { hi = 1.285; lo = -1.04; jt = .012+2.4e-6*m->gear*m->gear; } double v = p->w/m->gear*p->dir; if (q > hi) tl = -2500*(q-hi)-20*v; if (q < lo) tl = -2500*(q-lo)-20*v; double fr = .012*m->kt*m->gear*m->i_max*.6+.02;
        v += (tq*m->gear*p->dir+tl-fr*tanh(v/.02))/jt/F_CTRL; q += v/F_CTRL; p->w = v*m->gear*p->dir; p->th = q*m->gear*p->dir; }
    else p->th += p->w/F_CTRL;
    G->tau_sum[n] += tq*m->gear*p->dir; return ib;
}
static uint16_t turn16(double a) { return (uint16_t)(int32_t)lrint(fmod(a, 2*M_PI)/(2*M_PI)*65536); }
static void sense(int n, bool gate) {
    motor_state_t *p = &G->mot[n]; input_t *in = &G->in[n]; const motor_t *m = G->node[n].d.m; float th = (float)fmod(p->th*m->pole_pairs, 2*M_PI), c = cosf(th), s = sinf(th), al = p->id*c-p->iq*s, be = p->id*s+p->iq*c, k = 1.f/(m->amp*m->shunt)*.0015f;
    in->ia = al+k*rnd(); in->ib = -.5f*al+.8660254f*be+k*rnd(); in->ic = -.5f*al-.8660254f*be+k*rnd(); if (p->swap) { float x = in->ib; in->ib = in->ic; in->ic = x; } in->vbus = (float)G->vbus+.05f*rnd(); in->t_winding = 45; in->t_case = 40; in->gate_supply = gate; in->enc_ok = true;
    in->enc_motor = turn16(p->th*m->enc_periods+p->off+8e-4*rnd()); double q = p->th/m->gear*p->dir;
    if (G->k % 10 != 5) return; node_t *N = &G->node[n];
    if (IS_ROD(&N->d)) { int i = (int)(G->k/10) & 3; float v = 2048+hall_field((float)q, i)+1.2f*rnd(); N->rod_raw[i] = (int16_t)(v > 4095 ? 4095 : v < 0 ? 0 : v); if (G->k % 50 == 5) in->enc_joint = rod_angle(N); } else in->enc_joint = turn16((q+p->jzero)*p->jdir+2e-3*rnd());
}
/* ------------------------------------------------ hand motors */
static const float HR[2] = {1.55f, .5f}, HL[2] = {90e-6f, 45e-6f}, HKT[2] = {.00657f, .0082f}, HJ[2] = {8.03e-5f, 3.07e-4f}; double HT[2][16];
static uint8_t hall(const small_state_t *q) { double e = fmod(q->th*5+.35, 2*M_PI); if (e < 0) e += 2*M_PI; int v[3] = {e < M_PI, fmod(e+4*M_PI/3, 2*M_PI) < M_PI, fmod(e+2*M_PI/3, 2*M_PI) < M_PI}; return q->cut ? 7 : (uint8_t)(v[q->hp[0]] | v[q->hp[1]] << 1 | v[q->hp[2]] << 2); }
static void hands(bool gate, double h) {                                                             /* 16 kHz */
    for (int b = 0; b < 8; b++) for (int k = 0; k < 4; k++) {
        small_state_t *q = &G->sm[b][k]; hand_out_t *o = &G->hout[b]; hand_in_t *in = &G->hin[b]; const finger_t *f = &FINGERS[4*(b & 3)+k]; int m = f->palm; float g = 75.11f*f->ratio, dt = (float)h/8, psi = HKT[m]/7.5f; float tq = 0;
        for (int i = 0; i < 8; i++) {
            float u[3]; for (int j = 0; j < 3; j++) u[q->perm[j]] = o->duty[k][j]*18; float n = (u[0]+u[1]+u[2])/3, va = u[0]-n, vb = (u[1]-u[2])*.57735f, t = (float)fmod(q->th*5, 2*M_PI), c = cosf(t), s = sinf(t), we = (float)q->w*5;
            if (o->on[k] && gate) { float vd = va*c+vb*s, vq = -va*s+vb*c; q->i0 += dt*(vd-HR[m]*q->i0+we*HL[m]*q->i1)/HL[m]; q->i1 += dt*(vq-HR[m]*q->i1-we*(HL[m]*q->i0+psi))/HL[m]; } else q->i0 = q->i1 = 0; tq += HKT[m]*q->i1*.93f/8;
            if (G->hbench[b/4]) { double x = q->th/g*q->dir, lo = f->q_min-(f->sensor ? .03 : .06), hi = f->q_max+(f->sensor ? .03 : .02), tl = x > hi ? -60*(x-hi) : x < lo ? -60*(x-lo) : 0; q->w += dt*(HKT[m]*q->i1*.93+tl*q->dir/g-.018*(m ? 1.7 : 1)/75.11*tanh(q->w/3))/(HJ[m]/75.11/75.11+2e-5/g/g); }
            q->th += dt*q->w;
        }
        HT[b/4][4*(b & 3)+k] += tq*g*q->dir; float t = (float)fmod(q->th*5, 2*M_PI), al = q->i0*cosf(t)-q->i1*sinf(t), be = q->i0*sinf(t)+q->i1*cosf(t), ph[3] = {al, -.5f*al+.866f*be, -.5f*al-.866f*be}; in->ia[k] = ph[q->perm[0]]+.01f*rnd(); in->ib[k] = ph[q->perm[1]]+.01f*rnd(); in->hall[k] = hall(q);
        in->enc[k] = turn16(q->th/g*q->dir*f->ratio*q->sdir+q->zero+2e-3*rnd()); in->enc_ok[k] = f->sensor; in->vbus = 18; in->driver_ok = true; in->awake = gate;
    }
    for (int b = 0; b < 8; b++) hand_step(&G->hand[b], &G->hin[b], &G->hout[b]);
}
/* ------------------------------------------------ one step of 20 us */
static void step(void) {
    world_t *w = G; w->k++; w->t += 1/F_CTRL; bool gate = w->ca > 2.5 && w->bout.en_a && w->cb > 1.7 && w->bout.en_b && w->vbus > 30; double i = 0;
    for (int n = 0; n < NJ; n++) { sense(n, gate); if (w->d_on) drive_step(&w->node[n].d, &w->in[n], &w->out[n]); else w->out[n].enable = false; double x = motor(n, gate, w->vbus > 1 ? w->vbus : 1); w->node_i[n] = x; i += x; }
    static double th; if (w->k == 1) th = 0; th += 1/F_CTRL; if (th >= 1/16000.) { th -= 1/16000.; if (w->s_on) hands(gate, 1/16000.); }
    /* bus: battery with 60 mOhm behind the switch, 55 Ohm for the slow charge, 3.3 mF, brake resistor */
    if (w->switched && !w->main_on && w->ocv-w->vbus < 1.5 && w->t-w->t_on > .05) w->main_on = true; double r = w->main_on ? w->rbat : w->switched ? 55 : 1e7, dt = 1/F_CTRL, il;
    /* the supplies of the drives and of the computer wait behind a capacitor on their enable pin until the bus is charged: 2.2M/91k with 10 uF, 1M/36k with 22 uF. All drives together 15 W, computer, cameras and hands 60 W */
    w->en_d += dt*(w->vbus*.0397-w->en_d)/.874; w->en_s += dt*(w->vbus*.03475-w->en_s)/.764; if (w->en_d > 1.22) w->d_on = true; if (w->en_d < 1.08 || w->vbus < 6) w->d_on = false; if (w->en_s > 1.2) w->s_on = true; if (w->en_s < 1. || w->vbus < 8) w->s_on = false;
    il = .01+(w->d_on ? 15/w->vbus : 0)+(w->s_on ? 60/w->vbus : 0);
    if (w->vbus > 56.9) w->brake = true; if (w->vbus < 55.6) w->brake = false; double ir = w->brake ? w->vbus/3 : 0; double gt = dt/r/w->cap; double v = (w->vbus+gt*w->ocv-dt/w->cap*(i+il+ir))/(1+gt); w->ibat = (w->ocv-v)/r; w->vbus = v < 0 ? 0 : v; w->e_brake += ir*v*dt; if (w->ibat > w->i_peak) w->i_peak = w->ibat; w->e_used += w->ocv*w->ibat*dt;
    static const int GRP[12][7] = {{17,-1},{23,-1},{14,15,16,18,19,-1},{16,18,19,-1},{20,21,22,24,25,-1},{22,24,25,-1},{2,1,0,-1},{1,0,-1},{4,5,6,7,8,26,27},{6,7,8,26,27,-1},{9,10,11,12,13,28,29},{11,12,13,28,29,-1}};
    for (int g = 0; g < 12; g++) { double s = 0; for (int j = 0; j < 7 && GRP[g][j] >= 0; j++) s += w->node_i[GRP[g][j]]; w->fuse_i2[g] += s*s*dt; }
    /* stop timers of the power box: 4.5 s and 2.4 s time constants */
    w->ca = w->stop_a ? 4.7 : w->ca*(1-dt/4.5); w->cb = w->stop_b ? 4.7 : w->cb*(1-dt/2.4);
    if (w->k % 50 == 0) {
        uint32_t ms = (uint32_t)(w->k/50); bool live = w->d_on;
        if (live) for (int n = 0; n < NJ; n++) { node_ms(&w->node[n]); node_t *N = &w->node[n]; uint8_t s[16]; if ((ms+(uint32_t)n) & 1) { node_status(N, &w->in[n], s); put(node_line(n), n, 0x200u+(uint32_t)n, s, 16); } if (N->has_reply) { put(node_line(n), n, 0x480u+(uint32_t)n, N->reply, 16); N->has_reply = false; } if (N->save) { N->save = false; w->saved[n] = N->p; w->has_saved[n] = true; } }
        if (w->s_on) for (int h = 0; h < 8; h++) { hand_t *H = &w->hand[h]; uint8_t s[32]; if ((ms+(uint32_t)h) % 4 == 0) { hand_status(H, s); put(2+h/4, 32+h, 0x310u+(uint32_t)h, s, 32); } if (H->has_reply) { put(2+h/4, 32+h, 0x4C0u+(uint32_t)h, H->reply, 16); H->has_reply = false; } if (H->save) { H->save = false; w->hsaved[h] = H->p; w->has_hsaved[h] = true; } }
        if (w->key || w->box.w.s != W_OFF) { w->bin = (box_in_t){.key = w->key, .start = w->start, .stop_a = w->stop_a, .stop_b = w->stop_b, .sto_a = w->ca > 2.5 && w->bout.en_a, .sto_b = w->cb > 1.7 && w->bout.en_b, .brake_on = w->brake, .pg24 = w->s_on, .pg18 = w->s_on, .v_bus = (float)w->vbus, .t_brake = 35, .t_air = 35, .rpm = {5000, 5000}}; box_ms(&w->box, &w->bin, &w->bout, ms); if (w->bout.send_stop) put(1, 50, 0x001, 0, 0); if (w->bout.send_arm) put(1, 50, 0x010, 0, 0); if (w->bout.send_status) { uint8_t s[32]; box_status(&w->box, s); put(1, 50, 0x020, s, 32); } }
        if (w->computer_on && w->s_on) link_ms(&w->link);
    }
    lines();
}
/* ------------------------------------------------ for Python */
world_t *world_new(unsigned seed) {
    static const int P[6][3] = {{0,1,2},{1,2,0},{2,0,1},{1,0,2},{0,2,1},{2,1,0}}; world_t *w = G = calloc(1, sizeof *w); w->rng = seed*2654435761u+12345; for (int i = 0; i < 20; i++) rnd(); w->ocv = 49.5; w->cap = 3.3e-3; w->rbat = .06; w->stop_a = w->stop_b = 1; w->ca = w->cb = 4.7; w->computer_on = 1; w->cut_line = -1; w->imu_on = 1; memset(mem, 0, sizeof mem);
    link_init(&w->link, &w->panel, from_pc, w); box_init(&w->box, &BUS); w->hbench[0] = w->hbench[1] = 1;
    #define COIN (rnd() > 0)
    #define PICK P[(int)((rnd()+1)*2.999f)]
    for (int n = 0; n < NJ; n++) { w->bench[n] = 1; w->mot[n] = (motor_state_t){.off = 3.1f*rnd(), .jzero = 1.5f*rnd(), .swap = COIN, .dir = COIN ? 1 : -1, .jdir = COIN ? 1 : -1}; if (n >= 26) { w->mot[n].dir = 1; w->mot[n].jdir = 1; w->mot[n].swap = COIN; } w->mot[n].th = .3*rnd()*MOTORS[JOINTS[n].motor].gear; node_init(&w->node[n], &(param_t){0}, (uint8_t)n); }
    for (int b = 0; b < 8; b++) { hand_init(&w->hand[b], &(hand_param_t){0}, (uint8_t)(b/4), (uint8_t)(b & 3)); for (int k = 0; k < 4; k++) { const finger_t *f = &FINGERS[4*(b & 3)+k]; small_state_t *q = &w->sm[b][k]; q->zero = 3*rnd(); q->dir = COIN ? 1 : -1; q->sdir = COIN ? 1 : -1; memcpy(q->perm, PICK, 12); memcpy(q->hp, PICK, 12); q->th = (f->q_min+f->q_max)/2*75.11*f->ratio*q->dir; } }
    return w;
}
void world_free(world_t *w) { free(w); }
panel_t *world_panel(world_t *w) { return &w->panel; }
/* power off and on again: every program starts new with what it has saved */
void world_reboot(world_t *w) { G = w; for (int n = 0; n < NJ; n++) { node_init(&w->node[n], w->has_saved[n] ? &w->saved[n] : &(param_t){0}, (uint8_t)n); w->out[n].enable = false; } for (int b = 0; b < 8; b++) { hand_init(&w->hand[b], w->has_hsaved[b] ? &w->hsaved[b] : &(hand_param_t){0}, (uint8_t)(b/4), (uint8_t)(b & 3)); memset(&w->hout[b], 0, sizeof w->hout[b]); } w->vbus = w->en_d = w->en_s = 0; w->d_on = w->s_on = false; w->switched = w->main_on = false; box_init(&w->box, &BUS); memset(&w->bout, 0, sizeof w->bout); for (int k = 0; k < LINES; k++) { w->line[k].n = 0; w->line[k].on = false; } }
int  world_saved(world_t *w, void *out, int n) { int s = (int)(sizeof w->saved+sizeof w->has_saved+sizeof w->hsaved+sizeof w->has_hsaved+sizeof w->mot+sizeof w->sm); if (n < s) return s; char *p = out; 
    #define X(f) memcpy(p, &w->f, sizeof w->f); p += sizeof w->f;
    X(saved) X(has_saved) X(hsaved) X(has_hsaved) X(mot) X(sm)
    #undef X
    return s; }
void world_load(world_t *w, const void *in) { const char *p = in;
    #define X(f) memcpy(&w->f, p, sizeof w->f); p += sizeof w->f;
    X(saved) X(has_saved) X(hsaved) X(has_hsaved) X(mot) X(sm)
    #undef X
    world_reboot(w); }
void world_bench(world_t *w, int drives, int left_hand, int right_hand) { for (int n = 0; n < NJ; n++) w->bench[n] = drives; w->hbench[0] = left_hand; w->hbench[1] = right_hand; }
void world_switch(world_t *w, int key, int start, int a, int b) { w->key = key; w->start = start; w->stop_a = a; w->stop_b = b; }
void world_set(world_t *w, int what, double v) { if (what == 0) w->computer_on = (int)v; if (what == 1) w->cut_line = (int)v; if (what == 2) w->ocv = v; if (what >= 100 && what < 132) w->sm[(what-100)/4][(what-100)%4].cut = v > 0; }
void world_imu(world_t *w, const double q[4], const double g[3]) { if (w->computer_on) link_imu(&w->link, q, g); }
/* runs for dt with the body at q, dq (joint angles and speeds, order of the model; hands: motor joints). Gives the mean torques */
void world_run(world_t *w, double dt, const double *q, const double *dq, const double *hq, const double *hdq, double *tau, double *htau) {
    G = w; int steps = (int)lrint(dt*F_CTRL); double d[NJ], dd[NJ]; joints_to_drives(q, d); for (int i = 0; i < NJ; i++) dd[NODE_OF[i]] = dq[i];
    double J[5][2][2]; for (int k = 0; k < 5; k++) { int i = PAIRS[k][0], j = PAIRS[k][1]; drive_jacobian(k, q, J[k]); double a = dq[i], b = j < 0 ? 0 : dq[j]; dd[NODE_OF[i]] = J[k][0][0]*a+J[k][0][1]*b; if (j >= 0) dd[NODE_OF[j]] = J[k][1][0]*a+J[k][1][1]*b; }
    for (int n = 0; n < NJ; n++) { w->tau_sum[n] = 0; if (!w->bench[n]) { float g = w->node[n].d.m->gear*w->mot[n].dir; double end = (d[n]+dd[n]*dt)*g, now = w->mot[n].th; if (fabs(d[n]*g-now) > .3) now = d[n]*g; w->mot[n].th = now; w->mot[n].w = (end-now)/dt; } }                      /* smooth from where the motor stands to where the body will be */
    for (int s = 0; s < 2; s++) if (!w->hbench[s]) for (int i = 0; i < 16; i++) { small_state_t *p = &w->sm[4*s+i/4][i%4]; double g = 75.11*FINGERS[i].ratio*p->dir; int j = 16*s+i; double end = (hq[j]+hdq[j]*dt)*g, now = p->th; if (fabs(hq[j]*g-now) > .3) now = hq[j]*g; p->th = now; p->w = (end-now)/dt; } memset(HT, 0, sizeof HT);
    for (int i = 0; i < steps; i++) step();
    double td[NJ]; for (int n = 0; n < NJ; n++) td[n] = w->tau_sum[n]/steps; for (int i = 0; i < NJ; i++) tau[i] = td[NODE_OF[i]];
    for (int k = 0; k < 5; k++) { int i = PAIRS[k][0], j = PAIRS[k][1]; double a = td[NODE_OF[i]], b = j < 0 ? 0 : td[NODE_OF[j]]; tau[i] = J[k][0][0]*a+J[k][1][0]*b; if (j >= 0) tau[j] = J[k][0][1]*a+J[k][1][1]*b; }
    double hs = dt*16000; for (int s = 0; s < 2; s++) for (int i = 0; i < 16; i++) htau[16*s+i] = HT[s][i]/hs;
}
void world_truth(world_t *w, double *drive_q, double *hand_q) { for (int n = 0; n < NJ; n++) drive_q[n] = w->mot[n].th/w->node[n].d.m->gear*w->mot[n].dir; for (int i = 0; i < 32; i++) { small_state_t *p = &w->sm[i/4][i%4]; hand_q[i] = p->th/75.11/FINGERS[i%16].ratio*p->dir; } }
void world_info(world_t *w, double *o) { o[0] = w->t; o[1] = w->vbus; o[2] = w->ibat; o[3] = w->i_peak; o[4] = w->e_brake; o[5] = w->e_used; for (int k = 0; k < 4; k++) { o[6+k] = w->line[k].load; o[10+k] = w->line[k].late; } for (int g = 0; g < 12; g++) o[14+g] = w->fuse_i2[g]; o[26] = w->box.w.s; o[27] = w->box.w.faults; }
void world_mark(world_t *w) { w->i_peak = 0; w->e_used = w->e_brake = 0; for (int k = 0; k < 4; k++) w->line[k].load = 0, w->line[k].late = 0; memset(w->fuse_i2, 0, sizeof w->fuse_i2); }
void world_nudge(world_t *w, int n, double a) { w->mot[n].th += a*w->node[n].d.m->gear*w->mot[n].dir; }
int world_jdir(world_t *w, int n) { return w->mot[n].jdir; }
int world_sdir(world_t *w, int i) { return w->sm[i/4][i%4].sdir; }
int panel_size(void) { return (int)sizeof(panel_t); }
