/* Every message on the four CAN-FD lines (1 Mbit/s, data part 5 Mbit/s, 11 bit identifiers, little endian).
   Lines: 1 left leg and waist, 2 right leg, neck and power box, 3 left arm and hand, 4 right arm and hand.

   id            sender      length  content
   0x001         box, PC     0       STOP: every joint drive starts its sit down motion, hands go soft
   0x010         box         0       ARM: OFF or cleared FAULT to READY. Only the power box sends it, after the start button
   0x020         box  50 Hz  32      box_status_t
   0x030         PC  100 Hz  8       heartbeat: uint32 counter, uint8 state (0 not ready, 1 ready, 2 running), uint8 wants_stop, 2 spare
   0x100 + g     PC  500 Hz  64      joint commands for nodes 8g to 8g+7, 8 bytes each: q int16 (4 rad), dq int16 (30 rad/s), kp 12 bit (KP_UNIT), kd 8 bit (KD_UNIT), tau 12 bit (400 Nm)
   0x200 + n     node n 500 Hz 16    joint_status_t
   0x300 + s     PC  200 Hz  64      hand command, s 0 left, 1 right: hand_command_t
   0x310 + 4s+b  hand 250 Hz 32      hand_status_t of block b (4 motors)
   0x400 + n     PC          16      service request to joint drive n
   0x440 + 4s+b  PC          16      service request to hand block
   0x480 + n, 0x4C0 + 4s+b   16      answers
   Nodes 0 to 25: joints in the order of joints.h. 26, 27 left wrist rods, 28, 29 right wrist rods. */
#pragma once
#include <stdint.h>
#define SMALL_DRIVE(n) ((n) >= 26 || (n) == 3 || (n) == 8 || (n) == 13)      /* neck, wrist turn and wrist rods: finer steps */
#define KP_UNIT(n) (SMALL_DRIVE(n) ? .1f : 1.f)      /* Nm/rad */
#define KD_UNIT(n) (SMALL_DRIVE(n) ? .02f : .2f)     /* Nms/rad */
#pragma pack(push, 1)
typedef struct { int16_t q, dq, tau; uint16_t vbus; uint8_t t_winding, t_case, state; int8_t i_bus; uint16_t faults; uint8_t share, spare; } joint_status_t;   /* 4 rad, 30 rad/s, 400 Nm full scale; 10 mV; C+40; 0.5 A; percent */
typedef struct { uint8_t state, soc; uint16_t faults, bms_faults; uint16_t v_bat, v_bus; int16_t i_bat; uint8_t t_cell[2], t_brake, t_air, power_limit, buttons; uint16_t v_cell_min, v_cell_max; uint8_t spare[10]; } box_status_t;   /* 10 mV, 10 mA*2, C+40, percent, mV */
typedef struct { int16_t q[16]; uint8_t force[16]; uint8_t mode, spare[15]; } hand_command_t;      /* q: 4 rad full scale. force: percent of the peak torque. mode 0 soft, 1 hold */
typedef struct { int16_t q[4]; int8_t current[4]; uint8_t temp[4]; uint8_t state[4], fault[4]; uint8_t spare[8]; } hand_status_t;
typedef struct { uint8_t op, arg; uint16_t count; float a, b; uint32_t c; } service_t;
#pragma pack(pop)
enum { OP_NONE, OP_PING, OP_CALIBRATE, OP_ZERO, OP_SAVE, OP_READ, OP_SWEEP, OP_SET, OP_HOME };
_Static_assert(sizeof(joint_status_t) == 16 && sizeof(box_status_t) == 32 && sizeof(hand_command_t) == 64 && sizeof(hand_status_t) == 32 && sizeof(service_t) == 16, "frame sizes");
