#include "link.h"
#include "linkage_tables.h"
#include "../firmware/common/can_map.h"
#include <math.h>
#include <string.h>
const int NODE_OF[NJ] = {0,1,2,3, 4,5,6,7,8,26,27, 9,10,11,12,13,28,29, 14,15,16,17,18,19, 20,21,22,23,24,25};
const int PAIRS[5][2] = {{2,-1},{22,23},{28,29},{9,10},{16,17}};
static const map_t *const MAP[5] = {&MAP_WAIST, &MAP_ANKLE, &MAP_ANKLE, &MAP_WRIST, &MAP_WRIST};
/* ends of the joints that go through rods, a little inside the table */
static const double LIM[5][2][2] = {{{-.36, 1.06}, {0, 0}}, {{-.70, .615}, {-.355, .355}}, {{-.70, .615}, {-.355, .355}}, {{-1.082, 1.082}, {-.611, .611}}, {{-1.082, 1.082}, {-.611, .611}}};
int node_line(int n) { return n < 3 || (n >= 14 && n < 20) ? 0 : n == 3 || (n >= 20 && n < 26) ? 1 : n < 9 || n == 26 || n == 27 ? 2 : 3; }
static double cl(double x, double a, double b) { return x < a ? a : x > b ? b : x; }
static void map(const map_t *m, double a, double b, double o[2], double J[2][2]) {
    double pa[LN], pb[LN]; pa[0] = pb[0] = 1; for (int i = 1; i < LN; i++) pa[i] = pa[i-1]*a, pb[i] = pb[i-1]*b;
    for (int k = 0; k < 2; k++) { double v = 0, da = 0, db = 0; for (int i = 0; i < LN; i++) for (int j = 0; i+j < LN; j++) { double c = m->c[k][i][j]; if (c == 0) continue; v += c*pa[i]*pb[j]; if (i) da += c*i*pa[i-1]*pb[j]; if (j) db += c*j*pa[i]*pb[j-1]; } o[k] = v; J[k][0] = da; J[k][1] = db; }
}
static void pair_in(int p, const double q[NJ], double *a, double *b) { *a = cl(q[PAIRS[p][0]], LIM[p][0][0], LIM[p][0][1]); *b = PAIRS[p][1] < 0 ? 0 : cl(q[PAIRS[p][1]], LIM[p][1][0], LIM[p][1][1]); if (p >= 3) { double s = fabs(*a)+1.2*fabs(*b), top = 62*M_PI/180; if (s > top) { *a *= top/s; *b *= top/s; } } }
void drive_jacobian(int p, const double q[NJ], double J[2][2]) { double a, b, o[2]; pair_in(p, q, &a, &b); map(MAP[p], a, b, o, J); if (PAIRS[p][1] < 0) { J[0][1] = J[1][0] = 0; J[1][1] = 1; } }
void joints_to_drives(const double q[NJ], double d[NJ]) {
    for (int i = 0; i < NJ; i++) d[NODE_OF[i]] = q[i];
    for (int p = 0; p < 5; p++) { double a, b, o[2], J[2][2]; pair_in(p, q, &a, &b); map(MAP[p], a, b, o, J); d[NODE_OF[PAIRS[p][0]]] = o[0]; if (PAIRS[p][1] >= 0) d[NODE_OF[PAIRS[p][1]]] = o[1]; }
}
void drives_to_joints(const double d[NJ], double q[NJ]) {
    for (int i = 0; i < NJ; i++) { bool rod = false; for (int p = 0; p < 5; p++) rod |= PAIRS[p][0] == i || PAIRS[p][1] == i; if (!rod) q[i] = d[NODE_OF[i]]; }
    for (int p = 0; p < 5; p++) {
        int i = PAIRS[p][0], j = PAIRS[p][1]; double a = cl(q[i], LIM[p][0][0]-.1, LIM[p][0][1]+.1), b = j < 0 ? 0 : cl(q[j], LIM[p][1][0]-.1, LIM[p][1][1]+.1), o[2], J[2][2]; if (!(a == a)) a = 0; if (!(b == b)) b = 0;
        for (int n = 0; n < 8; n++) { map(MAP[p], a, b, o, J); double e0 = d[NODE_OF[i]]-o[0], e1 = j < 0 ? 0 : d[NODE_OF[j]]-o[1]; if (j < 0) { a += e0/J[0][0]; } else { double D = J[0][0]*J[1][1]-J[0][1]*J[1][0]; a += (J[1][1]*e0-J[0][1]*e1)/D; b += (J[0][0]*e1-J[1][0]*e0)/D; } a = cl(a, LIM[p][0][0]-.1, LIM[p][0][1]+.1); if (j >= 0) b = cl(b, LIM[p][1][0]-.1, LIM[p][1][1]+.1); if (fabs(e0)+fabs(e1) < 1e-7) break; }
        q[i] = a; if (j >= 0) q[j] = b;
    }
}
void link_init(link_t *l, panel_t *p, send_t send, void *ctx) { memset(l, 0, sizeof *l); l->p = p; l->send = send; l->ctx = ctx; l->ask = p->ask; l->beat = p->beat; p->quat[0] = 1; for (int i = 0; i < NJ; i++) l->seen[i] = (uint32_t)-100000; l->box_seen = l->imu_seen = (uint32_t)-100000; for (int i = 0; i < 8; i++) l->hand_seen[i/4][i%4] = (uint32_t)-100000; }
static void everywhere(link_t *l, int but, uint32_t id) { for (int k = 0; k < LINES; k++) if (k != but) l->send(l->ctx, k, id, 0, 0); }
void link_rx(link_t *l, int line, uint32_t id, const uint8_t *b, int len) {
    panel_t *p = l->p;
    if (id == 0x001) { everywhere(l, line, 0x001); if (p->run && !l->stopping) { l->stopping = true; p->why |= 1; } }                         /* the power box sits on line 2 only: its stop and start frames are passed on at once */
    else if (id == 0x010) everywhere(l, line, 0x010);
    else if (id >= 0x200 && id < 0x200+NJ && len == 16) {
        joint_status_t s; memcpy(&s, b, 16); int n = (int)id-0x200, i = 0; while (NODE_OF[i] != n) i++; l->seen[n] = l->ms;
        p->drive_q[n] = s.q*(4/32767.); p->dq_[n] = s.dq*(30/32767.); l->tau[n] = s.tau*(400/32767.); p->v_bus = s.vbus*.01; p->t_wind[i] = s.t_winding-40.; p->t_case[i] = s.t_case-40.; p->drive_state[i] = s.state; p->drive_fault[i] = s.faults; p->drive_share[i] = s.share; p->drive_bus[i] = s.i_bus*.5;
    }
    else if (id >= 0x310 && id < 0x318 && len == 32) { hand_status_t s; memcpy(&s, b, 32); int h = (int)(id-0x310)/4, k = (int)(id-0x310)%4; l->hand_seen[h][k] = l->ms; for (int i = 0; i < 4; i++) { p->shand_q[h][4*k+i] = s.q[i]*(4/32767.); p->shand_i[h][4*k+i] = s.current[i]*.05; p->shand_t[h][4*k+i] = s.temp[i]-40.; p->shand_state[h][4*k+i] = s.state[i]; p->shand_fault[h][4*k+i] = s.fault[i]; } }
    else if (id == 0x020 && len == 32) { box_status_t s; memcpy(&s, b, 32); l->box_seen = l->ms; p->box_state = s.state; p->box_fault = s.faults | (uint32_t)s.bms_faults << 16; p->box_soc = s.soc; p->box_buttons = s.buttons; p->box_v = s.v_bat*.01; p->box_i = s.i_bat*.02; p->box_t[0] = s.t_cell[0]-40.; p->box_t[1] = s.t_cell[1]-40.; p->box_t[2] = s.t_brake-40.; p->box_t[3] = s.t_air-40.; p->box_cell[0] = s.v_cell_min*.001; p->box_cell[1] = s.v_cell_max*.001; p->box_power = s.power_limit*.01; }
    else if (id >= 0x480 && id < 0x4C8 && len == 16) { service_t s; memcpy(&s, b, 16); if (s.count != (uint16_t)p->ask) return; p->answer_arg = s.arg; p->answer_a = s.a; p->answer_b = s.b; p->answer_c = s.c; p->answer = p->ask; }
}
void link_imu(link_t *l, const double q[4], const double g[3]) { l->imu_seen = l->ms; memcpy(l->p->quat, q, 32); memcpy(l->p->gyro, g, 24); }
static uint32_t bits(double v, double unit, uint32_t top) { v = v/unit+.5; return v < 0 ? 0 : v > top ? top : (uint32_t)v; }
static int16_t s16(double v, double m) { return (int16_t)(cl(v/m, -1, 1)*32767); }
static void targets(link_t *l) {
    panel_t *p = l->p; double d[NJ], dd[NJ], kp[NJ], kd[NJ], tau[NJ]; joints_to_drives(p->q, d);
    for (int i = 0; i < NJ; i++) { int n = NODE_OF[i]; dd[n] = p->dq[i]; kp[n] = p->kp[i]; kd[n] = p->kd[i]; tau[n] = p->tau[i]; }
    for (int k = 0; k < 5; k++) {                                                            /* springs of the joints become springs of the motors; what couples the two motors goes into the torque */
        int i = PAIRS[k][0], j = PAIRS[k][1], a = NODE_OF[i], b = j < 0 ? -1 : NODE_OF[j]; double J[2][2]; drive_jacobian(k, p->sq, J);
        if (b < 0) { double r = 1/J[0][0]; kp[a] *= r*r; kd[a] *= r*r; tau[a] *= r; dd[a] /= r; continue; }
        double D = J[0][0]*J[1][1]-J[0][1]*J[1][0], I[2][2] = {{J[1][1]/D, -J[0][1]/D}, {-J[1][0]/D, J[0][0]/D}}, K0 = p->kp[i], K1 = p->kp[j], C0 = p->kd[i], C1 = p->kd[j];
        kp[a] = I[0][0]*I[0][0]*K0+I[1][0]*I[1][0]*K1; kp[b] = I[0][1]*I[0][1]*K0+I[1][1]*I[1][1]*K1; double kx = I[0][0]*I[0][1]*K0+I[1][0]*I[1][1]*K1; kd[a] = I[0][0]*I[0][0]*C0+I[1][0]*I[1][0]*C1; kd[b] = I[0][1]*I[0][1]*C0+I[1][1]*I[1][1]*C1; double cx = I[0][0]*I[0][1]*C0+I[1][0]*I[1][1]*C1;
        double va = J[0][0]*p->dq[i]+J[0][1]*p->dq[j], vb = J[1][0]*p->dq[i]+J[1][1]*p->dq[j], ta = I[0][0]*p->tau[i]+I[1][0]*p->tau[j], tb = I[0][1]*p->tau[i]+I[1][1]*p->tau[j]; dd[a] = va; dd[b] = vb;
        tau[a] = ta+kx*(d[b]-p->drive_q[b])+cx*(vb-p->dq_[b]); tau[b] = tb+kx*(d[a]-p->drive_q[a])+cx*(va-p->dq_[a]);
    }
    for (int g = 0; g < 4; g++) for (int k = 0; k < LINES; k++) {
        uint8_t f[64]; memset(f, 0xff, 64); bool any = false;
        for (int s = 0; s < 8 && 8*g+s < NJ; s++) { int n = 8*g+s; if (node_line(n) != k) continue; any = true; int16_t q = s16(d[n], 4), v = s16(dd[n], 30); uint32_t c = bits(kp[n], KP_UNIT(n), 4095) | bits(kd[n], KD_UNIT(n), 255) << 12 | bits(tau[n]+400, 800/4095., 4094) << 20; memcpy(f+8*s, &q, 2); memcpy(f+8*s+2, &v, 2); memcpy(f+8*s+4, &c, 4); }
        if (any) l->send(l->ctx, k, 0x100u+(uint32_t)g, f, 64);
    }
}
void link_ms(link_t *l) {
    panel_t *p = l->p; l->ms++; p->ms = l->ms; drives_to_joints(p->drive_q, p->sq);
    for (int i = 0; i < NJ; i++) { p->sdq[i] = p->dq_[NODE_OF[i]]; p->stau[i] = l->tau[NODE_OF[i]]; }
    for (int k = 0; k < 5; k++) { int i = PAIRS[k][0], j = PAIRS[k][1]; double J[2][2], v0 = p->dq_[NODE_OF[i]], v1 = j < 0 ? 0 : p->dq_[NODE_OF[j]]; double t0 = l->tau[NODE_OF[i]], t1 = j < 0 ? 0 : l->tau[NODE_OF[j]]; drive_jacobian(k, p->sq, J); p->stau[i] = J[0][0]*t0+J[1][0]*t1; if (j < 0) { p->sdq[i] = v0/J[0][0]; continue; } p->stau[j] = J[0][1]*t0+J[1][1]*t1; double D = J[0][0]*J[1][1]-J[0][1]*J[1][0]; p->sdq[i] = (J[1][1]*v0-J[0][1]*v1)/D; p->sdq[j] = (J[0][0]*v1-J[1][0]*v0)/D; }
    bool all = true, fault = false; for (int n = 0; n < NJ; n++) { all &= l->ms-l->seen[n] < 20; fault |= p->drive_fault[n] != 0; }
    bool h[2]; for (int s = 0; s < 2; s++) { h[s] = true; for (int k = 0; k < 4; k++) h[s] &= l->ms-l->hand_seen[s][k] < 40; } bool box = l->ms-l->box_seen < 100, imu = l->ms-l->imu_seen < 20;
    p->alive = (uint32_t)all | (uint32_t)h[0] << 1 | (uint32_t)h[1] << 2 | (uint32_t)box << 3 | (uint32_t)imu << 4;
    if (p->beat != l->beat) { l->beat = p->beat; l->beat_ms = l->ms; }
    if (p->run && !l->stopping) { uint32_t w = (all ? 0 : 2) | (fault ? 4u : 0) | (l->ms-l->beat_ms > 60 ? 8u : 0) | (p->stop ? 16u : 0) | (imu ? 0 : 32u); if (w) { p->why |= w; l->stopping = true; } }
    if (!p->run) { l->stopping = false; l->beat_ms = l->ms; }
    if (l->stopping) { if (l->ms % 10 == 0) everywhere(l, -1, 0x001); }                       /* repeated until the program has let go of run */
    else if (p->run) { if (l->ms % 2 == 0) targets(l); }
    if (l->ms % 5 == 1) for (int s = 0; s < 2; s++) { hand_command_t c; memset(&c, 0, sizeof c); c.mode = p->run && !l->stopping ? (uint8_t)p->hand_mode[s] : 0; for (int i = 0; i < 16; i++) { c.q[i] = s16(p->hand_q[s][i], 4); c.force[i] = (uint8_t)(cl(p->hand_force[s], 0, 1)*100); } l->send(l->ctx, 2+s, 0x300u+(uint32_t)s, (uint8_t *)&c, 64); }
    if (l->ms % 10 == 3) { uint8_t b[8] = {0}; memcpy(b, &l->ms, 4); b[4] = (uint8_t)(p->setup ? 1 : !(all && imu && h[0] && h[1]) ? 0 : p->run ? 2 : 1); b[5] = l->stopping; l->send(l->ctx, 1, 0x030, b, 8); }
    if (p->ask != l->ask) { l->ask = p->ask; service_t s = {(uint8_t)p->ask_op, (uint8_t)p->ask_arg, (uint16_t)p->ask, p->ask_a, 0, 0}; uint32_t id = p->ask_id; int line = id < 0x440 ? node_line((int)id-0x400) : id < 0x444 ? 2 : 3; l->send(l->ctx, line, id, (uint8_t *)&s, 16); }
}
