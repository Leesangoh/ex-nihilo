/* Joint drive core. No hardware access here: the same file runs on the STM32G431 and in the test with a simulated motor. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#include "motor_config.h"
#define F_PWM   100000.f     /* power stage */
#define F_CTRL   50000.f     /* current loop: every second PWM period */
#define N_SLOW   10          /* joint loop every 10 current loops: 5 kHz */
enum state { ST_OFF, ST_READY, ST_RUN, ST_STOPPING, ST_FAULT, ST_CALIB };
enum fault { F_NONE=0, F_OVERCURRENT=1, F_CURRENT_SUM=2, F_BUS_HIGH=4, F_BUS_LOW=8, F_HOT=16, F_ENCODER=32, F_ENCODER_PAIR=64, F_GATE_SUPPLY=128, F_SPEED=256, F_SENSOR_TEMP=512, F_CALIB=1024 };
typedef struct { float ia, ib, ic, vbus, t_winding, t_case; uint16_t enc_motor, enc_joint; bool enc_ok, gate_supply; } input_t;
typedef struct { float da, db, dc; bool enable; } output_t;   /* duty 0..1 */
typedef struct { float q, dq, kp, kd, tau; } command_t;       /* joint side, rad, rad/s, Nm/rad, Nms/rad, Nm */
typedef struct {
    float q_min, q_max;            /* joint range, rad */
    float tau_max;                 /* hard limit at the joint, Nm: 140 for waist_pitch because of its bearing */
    float elec_offset, joint_zero; /* from calibration */
    int   dir;                     /* +1 or -1 */
    int   swap, jdir;              /* swap: phases B and C change places. jdir: sign of the joint sensor */
    float turn_zero;               /* motor angle at sensor zero, rad: picks the right turn at start. NAN: not calibrated, not used */
    float stop_q[4];               /* sit down motion at .55, 1.1, 1.65, 2.2 s, played alone when the bus is silent */
    float stop_kp, stop_kd;
} joint_t;
/* A fuse protects a cable that feeds several drives. Every drive hears the bus current that the others report and keeps the sum below what the fuse carries for ever */
#define FUSE_MAX 7
typedef struct { uint8_t n, node[FUSE_MAX]; float limit; float heat; } fuse_t;
typedef struct {
    const motor_t *m; joint_t j; enum state state; uint32_t faults;
    command_t cmd; uint32_t since_cmd; float stop_t, stop_from;
    float theta_e, theta_m, w_m; int32_t turns; uint16_t enc_last; bool first; uint32_t bad_enc;
    float q, dq, tau_est, id, iq, id_ref, iq_ref, vd_i, vq_i, i_limit, heat;
    float ia, ib, ic; uint32_t n; uint32_t sum_bad, pair_bad, oc_bad;
    float i_bus; uint8_t node; fuse_t fuse[2]; float peer[32]; uint32_t peer_age[32]; float share;
    float cal_t, cal_amp, cal_sum, cal_enc0, cal_jnt0, cal_turn; int cal_n; bool cal_done; int32_t enc_turns; float enc_abs, jnt_abs; uint16_t jnt_last;   /* share: 1 = all torque allowed, less when a fuse of this drive runs warm */
} drive_t;
void drive_init(drive_t *d, int motor, const joint_t *j);
void drive_arm(drive_t *d);                                   /* OFF or cleared FAULT to READY, needs the start button */
void drive_command(drive_t *d, const command_t *c);           /* from CAN-FD */
void drive_fuses(drive_t *d, uint8_t node, const fuse_t *f, int n);
void drive_peer(drive_t *d, uint8_t node, float i_bus);       /* bus current of another drive, from its status frame */
bool drive_calibrate(drive_t *d, float amp);                  /* only from READY, joint free to move by a few degrees: finds phase order, angle offset and direction, then READY again with cal_done */
void drive_zero(drive_t *d, float q_now);                     /* the joint stands at q_now (rad): sets joint_zero and turn_zero */
void drive_stop(drive_t *d);                                  /* stop frame from CAN-FD */
void drive_step(drive_t *d, const input_t *in, output_t *out);/* 50 kHz */
