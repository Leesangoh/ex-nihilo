#include "drive.h"
#include <math.h>
#define TS (1.f/F_CTRL)
#define PI_F 3.14159265f
#define CMD_TIMEOUT ((uint32_t)(.030f*F_CTRL))    /* 30 ms without a command: sit down */
#define STOP_TIME 2.2f
static float clampf(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static float wrap(float a) { while (a > PI_F) a -= 2*PI_F; while (a < -PI_F) a += 2*PI_F; return a; }

void drive_init(drive_t *d, int motor, const joint_t *j) {
    *d = (drive_t){0}; d->m = &MOTORS[motor]; d->j = *j; d->state = ST_OFF; d->first = true; d->i_limit = d->m->i_max; d->share = 1;
}
void drive_fuses(drive_t *d, uint8_t node, const fuse_t *f, int n) { d->node = node; for (int i = 0; i < n && i < 2; i++) d->fuse[i] = f[i]; }
void drive_peer(drive_t *d, uint8_t node, float i) { if (node < 32 && isfinite(i)) { d->peer[node] = i; d->peer_age[node] = 0; } }
/* every ms. A fuse heats with the square of its current; 6 s is shorter than any blade or chip fuse of this size needs at 1.5 times its rating */
static void fuses(drive_t *d) {
    float dt = 1e-3f, want = 1; d->peer[d->node] = d->i_bus; for (int k = 0; k < 32; k++) if (k != d->node && ++d->peer_age[k] > 200) d->peer[k] = 0;
    for (int f = 0; f < 2; f++) { fuse_t *u = &d->fuse[f]; if (!u->n) continue;
        float s = 0; for (int k = 0; k < u->n; k++) s += d->peer[u->node[k] & 31]; s = fmaxf(s, 0); u->heat += dt/6*(s*s-u->heat); float r = sqrtf(u->heat)/u->limit; want = fminf(want, clampf(1-(r-.9f)/.1f*.5f, .5f, 1)); }
    d->share += clampf(want-d->share, -dt*2, dt*.5f);
}
void drive_arm(drive_t *d) { if (d->state == ST_OFF || d->state == ST_FAULT) { d->faults = 0; d->vd_i = d->vq_i = 0; d->sum_bad = d->pair_bad = d->oc_bad = d->bad_enc = 0; d->state = ST_READY; } }
void drive_command(drive_t *d, const command_t *c) {
    if (!(isfinite(c->q) && isfinite(c->dq) && isfinite(c->kp) && isfinite(c->kd) && isfinite(c->tau)) || c->kp < 0 || c->kd < 0) return; /* a broken frame counts as no frame */
    d->cmd = *c; d->since_cmd = 0; if (d->state == ST_READY) d->state = ST_RUN;
}
bool drive_calibrate(drive_t *d, float amp) {
    if (d->state != ST_READY) return false; d->j.swap = 0; d->cal_t = 0; d->cal_amp = clampf(amp, 0, d->m->i_cont); d->cal_sum = 0; d->cal_n = 0; d->cal_done = false; d->vd_i = d->vq_i = 0; d->state = ST_CALIB; return true;
}
void drive_zero(drive_t *d, float q) {
    const motor_t *m = d->m; d->j.joint_zero = wrap(d->jnt_last*(2*PI_F/65536)*d->j.jdir-q); float per = 2*PI_F/m->enc_periods, t = q*m->gear*d->j.dir-d->enc_last*(per/65536);
    d->j.turn_zero = t-per*roundf(t/per); d->n = 0; d->first = true;
}
/* the stator field is turned slowly by hand, two electrical turns forward and back; the rotor follows like a compass needle. Friction makes it lag, the way back cancels that */
#define CAL_REV 2
static float calib(drive_t *d) {
    const motor_t *m = d->m; float t = d->cal_t; d->cal_t += TS; float th = 0; const float RAMP = .6f, RUN = 2.f; d->id_ref = d->cal_amp*fminf(t/RAMP, 1); d->iq_ref = 0;
    float ratio = (float)m->pole_pairs/m->enc_periods;                                                                    /* sensor angle to electrical angle */
    if (t < RAMP+.2f) { d->cal_enc0 = d->enc_abs; d->cal_jnt0 = d->jnt_abs; return 0; }
    t -= RAMP+.2f; if (t < RUN) th = 2*PI_F*CAL_REV*t/RUN; else if (t < 2*RUN) { if (t-RUN < TS) d->cal_turn = d->enc_abs-d->cal_enc0, d->cal_jnt0 = d->jnt_abs-d->cal_jnt0; th = 2*PI_F*CAL_REV*(2*RUN-t)/RUN; }
    else {
        d->id_ref = 0; float turn = d->cal_turn*ratio/(2*PI_F*CAL_REV);                                                      /* 1 or -1 wanted */
        if (fabsf(fabsf(turn)-1) > .15f) { d->faults |= F_CALIB; d->state = ST_FAULT; return 0; }                               /* stuck, or a phase is open */
        if (turn < 0 && !d->j.swap) { d->j.swap = 1; d->cal_t = 0; d->cal_sum = 0; d->cal_n = 0; return 0; }                    /* wrong order: once more with two phases exchanged */
        d->j.elec_offset = wrap(d->cal_sum/d->cal_n); d->j.dir = d->cal_jnt0*d->j.jdir > 0 ? 1 : -1; d->cal_done = true; d->n = 0; d->first = true; d->state = ST_READY; return 0;
    }
    d->cal_sum += d->enc_abs*ratio-th; d->cal_n++; return th;
}
void drive_stop(drive_t *d) { if (d->state == ST_RUN) { d->state = ST_STOPPING; d->stop_t = 0; d->stop_from = d->q; } }

/* joint loop, 5 kHz */
static void slow(drive_t *d, const input_t *in) {
    const motor_t *m = d->m; const joint_t *j = &d->j; float dt = TS*N_SLOW;
    if (d->state == ST_RUN && d->since_cmd > CMD_TIMEOUT) drive_stop(d);
    float qd = d->cmd.q, dqd = d->cmd.dq, kp = d->cmd.kp, kd = d->cmd.kd, ff = d->cmd.tau;
    if (d->state == ST_STOPPING) {
        float s = d->stop_t/(STOP_TIME/4); int k = (int)s; if (k > 3) k = 3; float u = clampf(s-k, 0, 1), a = k ? j->stop_q[k-1] : d->stop_from, b = j->stop_q[k];
        qd = a+(b-a)*u*u*(3-2*u); dqd = s < 4 ? (b-a)*6*u*(1-u)/(STOP_TIME/4) : 0; kp = j->stop_kp; kd = j->stop_kd; ff = 0; d->stop_t += dt;
        if (d->stop_t > STOP_TIME+.1f) d->state = ST_OFF;   /* the stop chain takes the gate supply away at 2.4 s in any case */
    }
    qd = clampf(qd, j->q_min, j->q_max); dqd = clampf(dqd, -m->speed_max, m->speed_max);
    float tau = kp*(qd-d->q)+kd*(dqd-d->dq)+ff;
    /* soft end stops: allowed speed towards a stop falls with the distance */
    float room_p = j->q_max-d->q, room_n = d->q-j->q_min, tj = .8f*j->tau_max;
    float vp = 8*fmaxf(room_p, 0), vn = 8*fmaxf(room_n, 0), kb = tj/m->speed_max*4;
    if (d->dq > vp) tau = fminf(tau, -kb*(d->dq-vp)); if (d->dq < -vn) tau = fmaxf(tau, kb*(-d->dq-vn));
    if (room_p < 0) tau = fminf(tau, tj*room_p*20); if (room_n < 0) tau = fmaxf(tau, -tj*room_n*20);
    tau = clampf(tau, -j->tau_max, j->tau_max);
    /* heat: i squared model on top of the sensor, and a limit that falls from 100 to 125 C */
    float i2 = (d->id*d->id+d->iq*d->iq)/(m->i_cont*m->i_cont); d->heat += dt/8.f*(i2-d->heat);
    float lim = m->i_max*clampf((3.2f-d->heat)/.8f, 0, 1); lim = fmaxf(lim, m->i_cont); lim *= clampf((125-in->t_winding)/25, 0, 1)*clampf((105-in->t_case)/15, 0, 1);
    d->i_limit += clampf(lim-d->i_limit, -m->i_max*dt*20, m->i_max*dt*5);
    /* no more energy into a full bus: braking current fades from 56.5 to 60 V. The brake resistor starts at 56.9 V */
    float il = d->i_limit, iq = tau/(m->kt*m->gear); if (iq*d->dq < 0) il *= clampf((60-in->vbus)/3.5f, 0, 1);
    if (in->vbus < 40) il *= clampf((in->vbus-34)/6, 0, 1);
    il *= d->share; d->iq_ref = clampf(iq, -il, il)*j->dir; d->tau_est = d->iq*j->dir*m->kt*m->gear;
}
static void fail(drive_t *d, uint32_t f) { d->faults |= f; d->state = ST_FAULT; }

void drive_step(drive_t *d, const input_t *in, output_t *out) {
    const motor_t *m = d->m; const joint_t *j = &d->j; if (d->since_cmd < 0xffffffffu) d->since_cmd++;
    /* angle */
    if (in->enc_ok) {
        if (d->first) { d->enc_last = in->enc_motor; d->first = false; d->enc_turns = in->enc_motor; d->enc_abs = in->enc_motor*(2*PI_F/65536); d->jnt_last = in->enc_joint; }
        int16_t de = (int16_t)(in->enc_motor-d->enc_last); float step = de*(2*PI_F/65536)/m->enc_periods;
        if (fabsf(step)/TS > 1.6f*m->speed_max*m->gear) { if (++d->bad_enc > 3) fail(d, F_ENCODER); }
        else { d->enc_last = in->enc_motor; d->bad_enc = d->bad_enc ? d->bad_enc-1 : 0; d->theta_m += step; d->w_m += .06f*(step/TS-d->w_m); }
    } else if (++d->bad_enc > 3) fail(d, F_ENCODER);
    if (d->bad_enc && d->bad_enc <= 3) d->theta_m += d->w_m*TS;
    d->theta_e = m->enc_periods == m->pole_pairs ? wrap(d->enc_last*(2*PI_F/65536)-j->elec_offset) : wrap((uint16_t)(d->enc_last*m->pole_pairs/m->enc_periods)*(2*PI_F/65536)-j->elec_offset);
    d->enc_abs += (int16_t)(d->enc_last-(uint16_t)d->enc_turns)*(2*PI_F/65536); d->enc_turns = d->enc_last;                    /* sensor angles without the jump at a full turn, for the calibration */
    d->jnt_abs += (int16_t)(in->enc_joint-d->jnt_last)*(2*PI_F/65536); d->jnt_last = in->enc_joint;
    if (d->state == ST_CALIB) d->theta_e = calib(d);
    float qj = wrap(in->enc_joint*(2*PI_F/65536)*j->jdir-j->joint_zero), qm = d->theta_m/m->gear*j->dir;
    if (d->n == 0) {                                                        /* the output sensor gives the start angle, the motor sensor makes it exact */
        d->theta_m = qj*m->gear*j->dir; if (isfinite(j->turn_zero)) { float per = 2*PI_F/m->enc_periods, fine = d->enc_last*(per/65536)+j->turn_zero; d->theta_m = fine+per*roundf((d->theta_m-fine)/per); } qm = d->theta_m/m->gear*j->dir;
    }
    d->q = qm; d->dq = d->w_m/m->gear*j->dir; if (d->state != ST_CALIB && fabsf(wrap(qm-qj)) > .06f) { if (++d->pair_bad > 250) fail(d, F_ENCODER_PAIR); } else d->pair_bad = 0;
    /* currents */
    float s = in->ia+in->ib+in->ic, full = 1.5f/(m->amp*m->shunt);
    if (fabsf(s) > .08f*full) { if (++d->sum_bad > 5) fail(d, F_CURRENT_SUM); } else d->sum_bad = 0;
    float amax = fmaxf(fabsf(in->ia), fmaxf(fabsf(in->ib), fabsf(in->ic)));
    if (amax > 1.25f*m->i_max) { if (++d->oc_bad > 2) fail(d, F_OVERCURRENT); } else d->oc_bad = 0;
    if (in->vbus > 62) fail(d, F_BUS_HIGH); if (d->state >= ST_READY && d->state != ST_FAULT && in->vbus < 32) fail(d, F_BUS_LOW);
    if (in->t_winding > 128 || in->t_case > 108) fail(d, F_HOT); if (in->t_winding < -30 || in->t_case < -30) fail(d, F_SENSOR_TEMP);
    if (d->state >= ST_READY && d->state != ST_FAULT && !in->gate_supply) { d->state = ST_OFF; d->faults |= F_GATE_SUPPLY; }   /* safe torque off came first */
    if (d->state == ST_RUN && fabsf(d->dq) > 1.4f*m->speed_max) fail(d, F_SPEED);
    float c = cosf(d->theta_e), sn = sinf(d->theta_e), ib = j->swap ? in->ic : in->ib, ic = j->swap ? in->ib : in->ic, al = (2*in->ia-ib-ic)/3, be = (ib-ic)*.57735027f;
    d->id = al*c+be*sn; d->iq = -al*sn+be*c;
    if (d->n % (N_SLOW*5) == 0) fuses(d);
    if (d->n++ % N_SLOW == 0) { if (d->state != ST_CALIB) d->id_ref = 0; slow(d, in); if (d->state == ST_CALIB) d->iq_ref = 0; }
    bool on = d->state == ST_RUN || d->state == ST_STOPPING || d->state == ST_CALIB;
    if (!on) { out->da = out->db = out->dc = 0; out->enable = false; d->vd_i = d->vq_i = 0; d->iq_ref = 0; d->i_bus = 0; return; }
    /* current control: 2 kHz bandwidth, cross coupling and back EMF added */
    float w = 2*PI_F*2000, kp = w*m->l_q, ki = w*m->r20*1.2f*TS, we = d->w_m*m->pole_pairs, psi = m->kt/(1.5f*m->pole_pairs);
    float ed = d->id_ref-d->id, eq = d->iq_ref-d->iq, vm = .5f*in->vbus*1.1547f*.95f;
    float vd = kp*ed+d->vd_i-we*m->l_q*d->iq, vq = kp*eq+d->vq_i+we*(m->l_q*d->id+psi), v = sqrtf(vd*vd+vq*vq);
    if (v > vm) { vd *= vm/v; vq *= vm/v; } else { d->vd_i += ki*ed; d->vq_i += ki*eq; }
    d->vd_i = clampf(d->vd_i, -vm, vm); d->vq_i = clampf(d->vq_i, -vm, vm);
    d->i_bus += .01f*(1.5f*(vd*d->id+vq*d->iq)/in->vbus-d->i_bus);
    float th = d->theta_e+1.5f*TS*we, c2 = cosf(th), s2 = sinf(th), va = vd*c2-vq*s2, vb = vd*s2+vq*c2;        /* the voltage acts one and a half steps later */
    float a = va, b = -.5f*va+.8660254f*vb, e = -.5f*va-.8660254f*vb, z = -.5f*(fmaxf(a, fmaxf(b, e))+fminf(a, fminf(b, e)));
    out->da = clampf(.5f+(a+z)/in->vbus, .02f, .98f); out->db = clampf(.5f+(b+z)/in->vbus, .02f, .98f); out->dc = clampf(.5f+(e+z)/in->vbus, .02f, .98f); out->enable = true;
    if (j->swap) { float x = out->db; out->db = out->dc; out->dc = x; }
}
