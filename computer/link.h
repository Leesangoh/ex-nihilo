/* Fast half of the robot computer: four CAN lines, relay of the stop and start frames, conversion between joints and motors.
   No operating system in here: link_socketcan.c runs it on the robot, simulation/world.c runs the same file in the simulation. */
#pragma once
#include "panel.h"
#include <stdbool.h>
#define LINES 4
typedef void (*send_t)(void *ctx, int line, uint32_t id, const uint8_t *d, int len);
typedef struct { panel_t *p; uint32_t ms, seen[NJ], hand_seen[2][4], box_seen, imu_seen, beat, beat_ms, ask; bool stopping; double tau[NJ]; send_t send; void *ctx; } link_t;
void link_init(link_t *l, panel_t *p, send_t send, void *ctx);
void link_rx(link_t *l, int line, uint32_t id, const uint8_t *d, int len);
void link_imu(link_t *l, const double quat[4], const double gyro[3]);
void link_ms(link_t *l);                                   /* every millisecond */
int  node_line(int node);
void joints_to_drives(const double q[NJ], double d[NJ]);     /* d in the order of the CAN nodes */
void drives_to_joints(const double d[NJ], double q[NJ]);     /* q: start values in, result out */
void drive_jacobian(int pair, const double q[NJ], double J[2][2]);   /* pair 0 waist, 1 2 ankles left right, 3 4 wrists. d(drive)/d(joint) */
extern const int NODE_OF[NJ];                              /* joint to node. Wrist pitch and side stand for rods a and b */
extern const int PAIRS[5][2];                              /* joints of each pair, second -1 for the waist */
