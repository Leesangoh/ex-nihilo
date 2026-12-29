/* One table for all joint drives. Electrical values are calculated in hardware/joint_motors, nothing is measured yet. */
#pragma once
typedef struct {
    const char *name; int pole_pairs; float gear;      /* motor turns per joint turn */
    float r20, l_q, kt;                                /* ohm, H, Nm per A of phase current amplitude (motor shaft) */
    float i_max, i_cont;                               /* A amplitude: short, continuous */
    float shunt;                                       /* ohm */
    float speed_max;                                   /* joint, rad/s */
} motor_t;
enum { MOTOR_L, MOTOR_F, MOTOR_M, MOTOR_S, MOTOR_XS, MOTOR_COUNT };
static const motor_t MOTORS[MOTOR_COUNT] = {
    {"L",  21, 23.111f, .0162f, 25e-6f, .1086f, 146.f, 47.f, .20e-3f, 15.7f},
    {"F",  21, 18.70f,  .0205f, 32e-6f, .1177f, 127.f, 45.f, .20e-3f, 12.0f},
    {"M",  14, 25.41f,  .0255f, 40e-6f, .0771f,  98.f, 32.f, .25e-3f, 14.0f},
    {"S",  14, 13.71f,  .0957f, 60e-6f, .0892f,  48.f, 16.f, .50e-3f, 18.0f},
    {"XS",  7, 17.83f, 1.286f, 300e-6f, .1218f,  6.0f, 2.2f, 4.0e-3f, 15.0f},
};
