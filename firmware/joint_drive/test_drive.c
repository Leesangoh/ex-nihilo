/* The drive core against a simulated motor: winding, magnets, gear, load, bus with battery and brake resistor, noisy sensors. */
#include "drive.h"
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef struct { const motor_t *m; float id, iq, wm, thm, J, tl, vbus, t_w, off, zero, blim; int dir, swap, jdir; bool battery; float ebrake; } plant_t;
static float rnd(void) { return rand()/(float)RAND_MAX*2-1; }
static void plant(plant_t *p, const output_t *o, bool gate) {            /* 10 small steps in one control period */
    const motor_t *m = p->m; float psi = m->kt/(1.5f*m->pole_pairs), R = m->r20*(1+.0039f*(p->t_w-20)), dt = 1/F_CTRL/10;
    for (int i = 0; i < 10; i++) {
        float th = p->thm*m->pole_pairs, we = p->wm*m->pole_pairs, vd = 0, vq = 0; bool on = o->enable && gate;
        if (on) { float n = (o->da+o->db+o->dc)/3, a = (o->da-n)*p->vbus, b = (o->db-n)*p->vbus, c = (o->dc-n)*p->vbus; if (p->swap) { float x = b; b = c; c = x; } float al = a, be = (b-c)*.57735f; vd = al*cosf(th)+be*sinf(th); vq = -al*sinf(th)+be*cosf(th); }
        else { p->id = p->iq = 0; }
        if (on) { p->id += dt*(vd-R*p->id+we*m->l_q*p->iq)/m->l_q; p->iq += dt*(vq-R*p->iq-we*(m->l_q*p->id+psi))/m->l_q; }
        float tm = m->kt*p->iq, ib = on ? 1.5f*(vd*p->id+vq*p->iq)/p->vbus : 0, q = p->thm/m->gear, tl = p->tl;
        if (q > p->blim) tl -= 3000*(q-p->blim)+40*p->wm/m->gear; if (q < -p->blim) tl -= 3000*(q+p->blim)+40*p->wm/m->gear;
        p->wm += dt*(tm+tl/m->gear)/p->J; p->thm += dt*p->wm;
        float ibat = p->battery ? (50-p->vbus)/.06f : 0; static bool br; if (p->vbus > 56.9f) br = true; if (p->vbus < 55.6f) br = false; float ir = br ? p->vbus/3 : 0; p->ebrake += ir*p->vbus*dt; p->vbus += dt*(ibat-ib-ir)/2e-3f;
        p->t_w += dt*(1.5f*R*(p->id*p->id+p->iq*p->iq)-(p->t_w-35)/1.2f)/120;
    }
}
static void sense(plant_t *p, input_t *in, bool gate) {
    const motor_t *m = p->m; float th = p->thm*m->pole_pairs, al = p->id*cosf(th)-p->iq*sinf(th), be = p->id*sinf(th)+p->iq*cosf(th), n = 1.f/(m->amp*m->shunt)*.0015f;
    in->ia = al+n*rnd(); in->ib = -.5f*al+.8660254f*be+n*rnd(); in->ic = -.5f*al-.8660254f*be+n*rnd(); if (p->swap) { float x = in->ib; in->ib = in->ic; in->ic = x; } in->vbus = p->vbus+.05f*rnd(); in->t_winding = p->t_w; in->t_case = 45; in->gate_supply = gate; in->enc_ok = true;
    in->enc_motor = (uint16_t)(int32_t)lrintf(fmodf(p->thm*m->enc_periods+(m->enc_periods == m->pole_pairs ? p->off : p->off/m->pole_pairs), 2*M_PI)/(2*M_PI)*65536+8*rnd()); in->enc_joint = (uint16_t)(int32_t)lrintf((p->thm/m->gear*p->dir+p->zero)*p->jdir/(2*M_PI)*65536+20*rnd());
}
static int bad; static void check(const char *n, bool ok, float v, const char *u) { printf("%-74s %9.3f %-5s %s\n", n, v, u, ok ? "ok" : "FAILED"); bad += !ok; }
static joint_t JT = {.q_min=-1.5f,.q_max=1.5f,.tau_max=1e4f,.elec_offset=1.1f,.joint_zero=.7f,.dir=1,.jdir=1,.turn_zero=NAN,.stop_q={.3f,.6f,.9f,1.f},.stop_kp=300,.stop_kd=12};
static void setup(drive_t *d, plant_t *p, int k, joint_t j, float load) {
    *p = (plant_t){.m=&MOTORS[k],.vbus=50,.t_w=35,.off=j.elec_offset,.zero=j.joint_zero,.dir=j.dir,.swap=j.swap,.jdir=j.jdir,.battery=true,.blim=1.7f}; p->J = load/(p->m->gear*p->m->gear)*1.35f; drive_init(d, k, &j);
}
int main(void) {
    static const float LOAD[] = {1.2f, 1.5f, .6f, .12f, .02f, .02f}; drive_t d; plant_t p; input_t in; output_t o = {0}; command_t c;
    #define STEP(gate) do { sense(&p, &in, gate); drive_step(&d, &in, &o); plant(&p, &o, gate); } while (0)
    for (int k = 0; k < MOTOR_COUNT; k++) for (int dir = 1; dir >= -1; dir -= 2) {
        joint_t j = JT; j.dir = dir; setup(&d, &p, k, j, LOAD[k]); const motor_t *m = p.m; char s[90]; float full = m->kt*m->gear*m->i_max;
        STEP(true); drive_arm(&d); p.J *= 1e3f;                                                          /* held shaft: current step */
        c = (command_t){0, 0, 0, 0, .5f*full}; int n90 = -1; float over = 0, want = .5f*m->i_max*dir;
        for (int i = 0; i < 1000; i++) { drive_command(&d, &c); STEP(true); if (n90 < 0 && p.iq/want > .9f) n90 = i; over = fmaxf(over, p.iq/want-1); }
        snprintf(s, 90, "%s dir %+d: current step to half, time to 90 %%", m->name, dir); check(s, n90 >= 0 && n90/F_CTRL < 6e-4f, n90/F_CTRL*1e6f, "us");
        snprintf(s, 90, "%s dir %+d: overshoot", m->name, dir); check(s, over < .15f, over*100, "%"); snprintf(s, 90, "%s dir %+d: current at the end against the command", m->name, dir); check(s, fabsf(p.iq/want-1) < .02f, p.iq/want, "");
        setup(&d, &p, k, j, LOAD[k]); STEP(true); drive_arm(&d); float w = sqrtf(.5f*full/.3f/LOAD[k]); w = fminf(w, 12); float kp = LOAD[k]*1.35f*w*w*6, kd = 2*.8f*sqrtf(kp*LOAD[k]*1.35f), e = 0; float f0 = fminf(1.f, .5f*w/6.28f);
        for (int i = 0; i < 2*F_CTRL; i++) { float t = i/F_CTRL; c = (command_t){.5f*sinf(6.283f*f0*t), .5f*6.283f*f0*cosf(6.283f*f0*t), kp, kd, -LOAD[k]*1.35f*.5f*powf(6.283f*f0, 2)*sinf(6.283f*f0*t)}; if (i%50 == 0) drive_command(&d, &c); STEP(true); if (t > .5f) e = fmaxf(e, fabsf(p.thm/m->gear*dir-c.q)); }
        snprintf(s, 90, "%s dir %+d: largest error on a 0.5 rad swing", m->name, dir); check(s, e < .03f && d.state == ST_RUN, e, "rad");
    }
    /* limits and faults on motor F */
    int k = MOTOR_F; joint_t j = JT; j.tau_max = 140; setup(&d, &p, k, j, 1.5f); STEP(true); drive_arm(&d); p.J *= 1e3f; c = (command_t){0,0,0,0,400}; float mx = 0;
    for (int i = 0; i < 5000; i++) { drive_command(&d, &c); STEP(true); mx = fmaxf(mx, p.m->kt*p.iq*p.m->gear); } check("waist_pitch: 400 Nm asked, 140 Nm allowed", mx < 148 && mx > 135, mx, "Nm");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); c = (command_t){3,0,400,5,0}; mx = 0; for (int i = 0; i < 2*F_CTRL; i++) { drive_command(&d, &c); STEP(true); mx = fmaxf(mx, p.thm/p.m->gear); } check("command 3 rad, range 1.5: farthest joint angle", mx < 1.53f, mx, "rad");
    c = (command_t){0,0,0,0,250}; setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); mx = 0; float vend = 0; for (int i = 0; i < 2*F_CTRL; i++) { drive_command(&d, &c); STEP(true); float q = p.thm/p.m->gear; mx = fmaxf(mx, q); if (q < 1.7f) vend = fmaxf(vend, q > 1.5f ? p.wm/p.m->gear : 0); } check("full torque into the end stop: speed when the range ends", vend < 2.f, vend, "rad/s"); check("  farthest joint angle, hard stop at 1.7", mx < 1.7f, mx, "rad");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); c = (command_t){.2f,0,300,12,0}; for (int i = 0; i < .5f*F_CTRL; i++) { drive_command(&d, &c); STEP(true); } int st = -1; float qe = 0; for (int i = 0; i < 2.6f*F_CTRL; i++) { STEP(true); if (st < 0 && d.state == ST_STOPPING) st = i; if (i == (int)(2.2f*F_CTRL)) qe = d.q; }
    check("bus goes silent: time until the sit down motion starts", st > 0 && st/F_CTRL < .035f, st/F_CTRL*1000, "ms"); check("  joint angle at its end, 1.0 wanted", fabsf(qe-1) < .03f, qe, "rad"); check("  drive is off afterwards", d.state == ST_OFF && !o.enable, d.state, "");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); c = (command_t){0,0,0,0,100}; for (int i = 0; i < 1000; i++) { drive_command(&d, &c); STEP(true); } STEP(false); check("gate supply taken away: switched off in the same step", !o.enable && d.state == ST_OFF, d.faults, ""); for (int i = 0; i < 1000; i++) { drive_command(&d, &c); STEP(true); } check("  gate supply back: stays off without the start button", !o.enable, d.state, "");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); p.J *= 1e3f; c = (command_t){0,0,0,0,300}; float tw = 0; for (int i = 0; i < 60*F_CTRL; i++) { if (i%50 == 0) drive_command(&d, &c); STEP(true); tw = fmaxf(tw, p.t_w); } check("60 s at stall with full command: hottest winding", tw < 126 && !d.faults, tw, "C"); check("  current that is left", fabsf(p.iq) > 10, p.iq, "A");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); for (int i = 0; i < 1000; i++) { drive_command(&d, &c); STEP(true); } int nf = -1; for (int i = 0; i < 50; i++) { sense(&p, &in, true); in.enc_motor += 21000*(i > 0); if (i == 0) in.enc_motor += 21000; drive_step(&d, &in, &o); plant(&p, &o, true); if (nf < 0 && d.state == ST_FAULT) nf = i; } check("motor angle jumps by 115 degrees: steps until off", nf >= 0 && nf < 6, nf, "");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); nf = -1; for (int i = 0; i < 2000; i++) { drive_command(&d, &c); sense(&p, &in, true); if (i > 1000) in.ib = 0; drive_step(&d, &in, &o); plant(&p, &o, true); if (nf < 0 && d.state == ST_FAULT) nf = i-1000; } check("one current sensor dead: steps until off", nf > 0 && nf < 60, nf, "");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); p.battery = false; p.wm = 9*p.m->gear; p.thm = -1.2f*p.m->gear; d.first = true; d.n = 0; c = (command_t){0,0,0,60,0}; float vm = 0; for (int i = 0; i < .5f*F_CTRL; i++) { drive_command(&d, &c); STEP(true); vm = fmaxf(vm, p.vbus); } check("braking from 9 rad/s with the battery gone: highest bus voltage", vm < 62, vm, "V"); check("  energy in the brake resistor", true, p.ebrake, "J");
    setup(&d, &p, k, JT, 1.5f); STEP(true); drive_arm(&d); c = (command_t){NAN,0,100,1,0}; drive_command(&d, &c); STEP(true); check("command with a NaN is ignored", d.state == ST_READY, d.state, "");
    /* calibration: random phase order, offsets and directions, as after soldering */
    for (int k = 0; k < MOTOR_COUNT; k++) for (int t = 0; t < 4; t++) {
        joint_t tr = JT, ju = JT; tr.swap = t & 1; tr.dir = t & 2 ? -1 : 1; tr.elec_offset = 2.9f*rnd(); tr.joint_zero = 3*rnd(); tr.jdir = t > 1 ? -1 : 1; ju.elec_offset = ju.joint_zero = 0; ju.jdir = tr.jdir; ju.q_min = -1.5f; ju.q_max = 1.5f;
        setup(&d, &p, k, tr, LOAD[k]); d.j = ju; p.thm = .4f*tr.dir*p.m->gear; STEP(true); drive_arm(&d); bool ok = drive_calibrate(&d, p.m->i_cont*.8f); for (int i = 0; i < 12*F_CTRL && d.state == ST_CALIB; i++) STEP(true);
        ok = ok && d.cal_done; float now = p.thm/p.m->gear*tr.dir; drive_zero(&d, now); drive_t e = d; char s[90]; joint_t cal = d.j; float off = tr.elec_offset; if (p.m->enc_periods != p.m->pole_pairs) off = tr.elec_offset; float eo = remainderf(cal.elec_offset-off, 2*M_PI);
        snprintf(s, 90, "%s calibration %d: error of the electrical angle", p.m->name, t); check(s, ok && fabsf(eo) < .08f && cal.dir == tr.dir, eo, "rad"); (void)e;
        for (int g = 0; g < 200; g++) STEP(true); c = (command_t){-.3f, 0, 60*LOAD[k], 8*LOAD[k], 0}; for (int i = 0; i < 1.5f*F_CTRL; i++) { if (i%50 == 0) drive_command(&d, &c); STEP(true); } float q = p.thm/p.m->gear*tr.dir;
        snprintf(s, 90, "  then a move to -0.3 rad ends at"); check(s, fabsf(q+.3f) < .02f && d.state == ST_RUN, q, "rad");
    }
    /* five drives behind one 40 A fuse, all asked for everything: this one is node 14, the others report 6 A each */
    { setup(&d, &p, MOTOR_F, JT, 1.5f); fuse_t f = {5, {14,15,16,18,19}, 30}; drive_fuses(&d, 14, &f, 1); STEP(true); drive_arm(&d); p.J *= .35f; p.tl = 0; float e2 = 0, tm = 0, pk = 0; c = (command_t){0,8,0,40,0};
      for (int i = 0; i < 40*F_CTRL; i++) { p.tl = -30*p.wm/p.m->gear; if (p.thm > 1e4f) p.thm -= 1e4f; if (i%50 == 0) { d.q = 0; d.theta_m = 0; d.n = d.n ? d.n : 1; drive_command(&d, &c); for (int k = 15; k < 20; k++) if (k != 17) drive_peer(&d, k, 6*d.share); d.pair_bad = 0; } STEP(true); float s = d.i_bus+24*d.share; if (i > 25*F_CTRL) { e2 += s*s; tm++; } pk = fmaxf(pk, s); }
      check("leg fuse: highest sum of bus currents", pk > 31, pk, "A"); check("  mean square current after 25 s, 30 A allowed", tm > 0 && sqrtf(e2/tm) < 31.5f, sqrtf(e2/tm), "A"); check("  torque that is left", d.share > .5f, d.share*100, "%"); }
    printf(bad ? "%d checks FAILED\n" : "all checks passed\n", bad); return bad;
}
