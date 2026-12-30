/* One table for all joint drives. Electrical values are calculated in hardware/joint_motors, nothing is measured yet. */
#pragma once
typedef struct {
    const char *name; int pole_pairs; float gear;      /* motor turns per joint turn */
    float r20, l_q, kt;                                /* ohm, H, Nm per A of phase current amplitude (motor shaft) */
    float i_max, i_cont;                               /* A amplitude: short, continuous */
    float shunt, amp;                                  /* ohm, gain of its amplifier: INA241A3 50, INA241A1 10 */
    float speed_max;                                   /* joint, rad/s */
    int enc_periods;                                   /* periods of the motor angle sensor per motor turn */
} motor_t;
enum { MOTOR_L, MOTOR_F, MOTOR_M, MOTOR_S, MOTOR_XS, MOTOR_W, MOTOR_COUNT };
static const motor_t MOTORS[MOTOR_COUNT] = {
    {"L",  21, 23.111f, .0162f, 25e-6f, .1086f, 146.f, 47.f, .20e-3f, 50, 15.7f, 21},
    {"F",  21, 18.70f,  .0205f, 32e-6f, .1177f, 127.f, 45.f, .20e-3f, 50, 12.0f, 21},
    {"M",  14, 25.41f,  .0255f, 40e-6f, .0771f,  98.f, 32.f, 1.0e-3f, 10, 14.0f, 14},
    {"S",  14, 13.71f,  .0957f, 60e-6f, .0892f,  48.f, 16.f, .50e-3f, 50, 18.0f, 14},
    {"XS",  7, 17.83f, 1.286f, 300e-6f, .1218f,  6.0f, 2.2f, 4.0e-3f, 50, 15.0f,  7},
    /* wrist screw: one unit of "joint angle" is 10 mm of rod travel, so 1 Nm here is 100 N at the rod. Screw lead 1 mm */
    {"W",   5, 62.832f, 1.10f,  180e-6f, .0393f,  4.3f, 1.0f, 4.0e-3f, 50, 12.1f,  1},
};
