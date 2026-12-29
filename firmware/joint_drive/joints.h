/* Made by the script in the README from training/robot/whole.xml. The number of the line is the CAN node. Stop motion: hardware/electronics/simulation/sitdown.py */
#pragma once
#include "drive.h"
#define JOINT_COUNT 30
static const struct { const char *name; int motor; joint_t j; } JOINTS[JOINT_COUNT] = {
    {"waist_yaw", MOTOR_S, {.q_min=-1.309f,.q_max=1.309f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"waist_roll", MOTOR_M, {.q_min=-0.349f,.q_max=0.349f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"waist_pitch", MOTOR_F, {.q_min=-0.349f,.q_max=1.047f,.tau_max=140.f,.dir=1,.jdir=1,.stop_q={0.079f,0.407f,0.224f,0.098f},.stop_kp=280.f,.stop_kd=8.4f}},
    {"neck_yaw", MOTOR_XS, {.q_min=-1.222f,.q_max=1.222f,.tau_max=13.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=26.f,.stop_kd=0.8f}},
    {"left_shoulder_pitch", MOTOR_M, {.q_min=-3.142f,.q_max=1.047f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={-1.124f,1.017f,1.017f,-0.251f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"left_shoulder_roll", MOTOR_M, {.q_min=0.052f,.q_max=1.920f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"left_shoulder_yaw", MOTOR_S, {.q_min=-1.571f,.q_max=1.571f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"left_elbow", MOTOR_M, {.q_min=-2.094f,.q_max=0.000f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"left_wrist_yaw", MOTOR_XS, {.q_min=-1.571f,.q_max=1.571f,.tau_max=13.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=26.f,.stop_kd=0.8f}},
    {"right_shoulder_pitch", MOTOR_M, {.q_min=-3.142f,.q_max=1.047f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={-1.124f,1.017f,1.017f,-0.251f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"right_shoulder_roll", MOTOR_M, {.q_min=-1.920f,.q_max=-0.052f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"right_shoulder_yaw", MOTOR_S, {.q_min=-1.571f,.q_max=1.571f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"right_elbow", MOTOR_M, {.q_min=-2.094f,.q_max=0.000f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"right_wrist_yaw", MOTOR_XS, {.q_min=-1.571f,.q_max=1.571f,.tau_max=13.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=26.f,.stop_kd=0.8f}},
    {"left_hip_pitch", MOTOR_F, {.q_min=-2.007f,.q_max=0.436f,.tau_max=280.f,.dir=1,.jdir=1,.stop_q={-1.358f,-1.977f,-1.641f,-1.138f},.stop_kp=559.f,.stop_kd=16.8f}},
    {"left_hip_roll", MOTOR_M, {.q_min=-0.140f,.q_max=0.524f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"left_hip_yaw", MOTOR_S, {.q_min=-0.524f,.q_max=0.436f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"left_knee", MOTOR_L, {.q_min=0.000f,.q_max=2.094f,.tau_max=366.f,.dir=1,.jdir=1,.stop_q={1.222f,2.064f,2.064f,2.064f},.stop_kp=733.f,.stop_kd=22.0f}},
    {"left_ankle_pitch", MOTOR_M, {.q_min=-0.698f,.q_max=0.611f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={-0.668f,-0.668f,-0.379f,0.142f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"left_ankle_roll", MOTOR_S, {.q_min=-0.349f,.q_max=0.349f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"right_hip_pitch", MOTOR_F, {.q_min=-2.007f,.q_max=0.436f,.tau_max=280.f,.dir=1,.jdir=1,.stop_q={-1.358f,-1.977f,-1.641f,-1.138f},.stop_kp=559.f,.stop_kd=16.8f}},
    {"right_hip_roll", MOTOR_M, {.q_min=-0.524f,.q_max=0.140f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"right_hip_yaw", MOTOR_S, {.q_min=-0.436f,.q_max=0.524f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"right_knee", MOTOR_L, {.q_min=0.000f,.q_max=2.094f,.tau_max=366.f,.dir=1,.jdir=1,.stop_q={1.222f,2.064f,2.064f,2.064f},.stop_kp=733.f,.stop_kd=22.0f}},
    {"right_ankle_pitch", MOTOR_M, {.q_min=-0.698f,.q_max=0.611f,.tau_max=192.f,.dir=1,.jdir=1,.stop_q={-0.668f,-0.668f,-0.379f,0.142f},.stop_kp=384.f,.stop_kd=11.5f}},
    {"right_ankle_roll", MOTOR_S, {.q_min=-0.349f,.q_max=0.349f,.tau_max=59.f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=117.f,.stop_kd=3.5f}},
    {"left_wrist_rod_a", MOTOR_W, {.q_min=-1.15f,.q_max=1.20f,.tau_max=8.7f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=20.f,.stop_kd=0.8f}},
    {"left_wrist_rod_b", MOTOR_W, {.q_min=-1.15f,.q_max=1.20f,.tau_max=8.7f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=20.f,.stop_kd=0.8f}},
    {"right_wrist_rod_a", MOTOR_W, {.q_min=-1.15f,.q_max=1.20f,.tau_max=8.7f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=20.f,.stop_kd=0.8f}},
    {"right_wrist_rod_b", MOTOR_W, {.q_min=-1.15f,.q_max=1.20f,.tau_max=8.7f,.dir=1,.jdir=1,.stop_q={0.000f,0.000f,0.000f,0.000f},.stop_kp=20.f,.stop_kd=0.8f}},
};
/* Which drives hang on which fuse, from hardware/electronics/wiring/harness.csv. Limits: 30 A behind a 40 A fuse, 15 A behind a 20 A fuse, 3.5 A behind the 5 A fuse */
static const fuse_t FUSES[] = {
    {1, {17}, 30}, {1, {23}, 30},                                                        /* knees */
    {5, {14, 15, 16, 18, 19}, 30}, {3, {16, 18, 19}, 15},                                 /* left leg, thinner part */
    {5, {20, 21, 22, 24, 25}, 30}, {3, {22, 24, 25}, 15},                                 /* right leg */
    {3, {2, 1, 0}, 30}, {2, {1, 0}, 15},                                                  /* waist */
    {7, {4, 5, 6, 7, 8, 26, 27}, 30}, {5, {6, 7, 8, 26, 27}, 15},                         /* left arm */
    {7, {9, 10, 11, 12, 13, 28, 29}, 30}, {5, {11, 12, 13, 28, 29}, 15},                  /* right arm */
    {1, {3}, 3.5f},                                                                       /* neck */
};
static inline int fuses_of(int node, fuse_t out[2]) { int n = 0; for (unsigned i = 0; i < sizeof FUSES/sizeof *FUSES && n < 2; i++) for (int k = 0; k < FUSES[i].n; k++) if (FUSES[i].node[k] == node) { out[n++] = FUSES[i]; break; } return n; }
