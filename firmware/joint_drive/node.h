/* What a joint drive does with CAN frames and its saved parameters. No registers here: the same file runs on the chip and in the simulation of the whole robot. */
#pragma once
#include "drive.h"
#define PARAM_MAGIC 0x4E494846u
#define ROD_POINTS 48                 /* wrist rods: field of four sensors every 0.49 mm */
typedef struct { uint32_t magic; uint8_t node, spare; int8_t dir, jdir; int32_t swap; float elec_offset, joint_zero, turn_zero; int16_t rod[ROD_POINTS][4]; uint32_t check; } param_t;
typedef struct { drive_t d; param_t p; uint8_t node; bool save, tuned; uint32_t ms; int sweep; float sweep_q, home_t; int16_t rod_raw[4]; uint8_t reply[16]; bool has_reply; } node_t;
uint32_t param_sum(const param_t *p);
bool param_ok(const param_t *p);
void node_init(node_t *n, const param_t *saved, uint8_t node);
void node_rx(node_t *n, uint32_t id, const uint8_t *data, int len);
int  node_status(node_t *n, const input_t *in, uint8_t out[16]);
void node_ms(node_t *n);                                        /* call every ms */
float rod_position(const int16_t table[ROD_POINTS][4], const int16_t raw[4], float *err);   /* 0 .. ROD_POINTS-1, or -1 without a table */
uint16_t rod_angle(const node_t *n);                            /* the same as a joint sensor reading */
#define IS_ROD(d) ((d)->m->name[0] == 'W')
#define ROD_MIN  -1.02f              /* unit 10 mm: first point of the table, 0.25 mm before the lower rubber */
#define ROD_STEP .049f
#define ROD_STOP -1.041f             /* the piston touches the lower rubber */
