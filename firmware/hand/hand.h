/* One controller of the hand board: four small motors, each with three Hall sensors, two current amplifiers and (except the side swing of the fingers) an angle sensor on its output.
   No registers here: the same file runs on the chip and in the simulation of the whole robot. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
#define HF 16000.f             /* current loop */
#define HMAGIC 0x48414E46u
enum hand_state { HS_OFF, HS_READY, HS_RUN, HS_FAULT, HS_CALIB, HS_HOME };
enum hand_fault { HF_HALL = 1, HF_CURRENT = 2, HF_SENSOR = 4, HF_HOT = 8, HF_DRIVER = 16, HF_CALIB = 32, HF_BUS = 64 };
typedef struct { const char *name; uint8_t palm, sensor; float ratio, q_min, q_max, kp; } finger_t;       /* ratio: joint torque per output torque of the motor. kp: Nm/rad, the soft spring that the grasping network was trained with */
extern const finger_t FINGERS[16];                                                                    /* order of the physics model. Motor m of block b is 4b+m */
typedef struct { int8_t sector[8]; int8_t dir, sdir, pad[2]; float ref, zero; } finger_param_t;         /* sector: place of each Hall code in the electrical turn, steps of 60 degrees. ref: electrical angle of place 0. zero: sensor reading at joint angle 0, or for the side swing the middle between its ends */
typedef struct { uint32_t magic; uint8_t side, block, pad[2]; finger_param_t m[4]; uint32_t check; } hand_param_t;
typedef struct { float ia[4], ib[4], vbus; uint8_t hall[4]; uint16_t enc[4]; bool enc_ok[4], driver_ok, awake; } hand_in_t;
typedef struct { float duty[4][3]; bool on[4]; } hand_out_t;
typedef struct {
    enum hand_state s; uint32_t faults; int place; float th, w, since, id, iq, vd, vq, iref, heat, q, dq, offset, goal, force, qs; bool placed, cal_done; uint32_t bad_hall, bad_sensor, bad_i;
    int way; float cal_t, seen[8][2], cal_a, cal_b, hold, far, end; int phase;
} mstate_t;
typedef struct { hand_param_t p; mstate_t m[4]; uint32_t n, silent; uint8_t mode; bool save, tuned; uint8_t reply[16]; bool has_reply; } hand_t;
void hand_init(hand_t *h, const hand_param_t *saved, uint8_t side, uint8_t block);
void hand_step(hand_t *h, const hand_in_t *in, hand_out_t *out);                                      /* 16 kHz */
void hand_rx(hand_t *h, uint32_t id, const uint8_t *d, int len);
void hand_status(const hand_t *h, uint8_t out[32]);
bool hand_param_ok(const hand_param_t *p);
