/* The one block of memory shared by the fast program (link.c, 1 ms) and the thinking program (robot.py, 20 ms).
   All joint values are joint angles in the order of the physics model: waist yaw roll pitch, neck, left arm 7, right arm 7, left leg 6, right leg 6. */
#pragma once
#include <stdint.h>
#define NJ 30
typedef struct {
    /* written by robot.py */
    uint32_t beat;                         /* goes up with every new set of targets. Older than 60 ms while running: the fast program stops the robot */
    uint32_t run, stop, setup;             /* run: send the targets. stop: ask for the sit down. setup: 1 while motors are set up one by one, missing drives are allowed */
    double q[NJ], dq[NJ], kp[NJ], kd[NJ], tau[NJ];
    double hand_q[2][16], hand_force[2]; uint32_t hand_mode[2];
    uint32_t ask, ask_id, ask_op, ask_arg; float ask_a;      /* service request: ask counts up */
    /* written by link.c */
    uint32_t ms, answer, answer_arg; float answer_a, answer_b; uint32_t answer_c;
    uint32_t alive;                        /* bit 0 all drives, bit 1 left hand, bit 2 right hand, bit 3 box, bit 4 motion sensor */
    uint32_t why;                          /* why it stopped: 1 box, 2 a drive is silent, 4 a drive has a fault, 8 targets too old, 16 asked, 32 motion sensor silent */
    double sq[NJ], sdq[NJ], stau[NJ];
    double dq_[NJ], drive_q[NJ], drive_bus[NJ]; uint32_t drive_state[NJ], drive_fault[NJ], drive_share[NJ]; double t_wind[NJ], t_case[NJ]; double v_bus;
    double shand_q[2][16], shand_i[2][16], shand_t[2][16]; uint32_t shand_state[2][16], shand_fault[2][16];
    uint32_t box_state, box_fault, box_soc, box_buttons; double box_v, box_i, box_t[4], box_cell[2], box_power;
    double quat[4], gyro[3];               /* pelvis motion sensor: world from pelvis, w first. rad/s in the pelvis */
} panel_t;
