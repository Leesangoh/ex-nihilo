/* The program of the power box without registers: reads the battery chip, runs the watch, speaks CAN. The same file runs on the chip and in the simulation of the whole robot. */
#pragma once
#include "watch.h"
#include "battery.h"
typedef struct { bool key, start, stop_a, stop_b, sto_a, sto_b, brake_on, pg24, pg18; float v_bus, t_brake, t_air; uint32_t rpm[2]; } box_in_t;
typedef struct { bool en_a, en_b, fets_off, send_stop, send_arm, send_status; float fan; bool red, green; } box_out_t;
typedef struct { watch_t w; battery_t b; const bq_bus_t *bus; bool set, fets, pc_wants_stop; uint32_t ms, pc_seen, t_try, t_bat, fan_ms; watch_out_t o; watch_in_t in; } box_t;
void box_init(box_t *b, const bq_bus_t *bus);
void box_rx(box_t *b, uint32_t id, const uint8_t *d, int len);
void box_ms(box_t *b, const box_in_t *in, box_out_t *o, uint32_t ms);
void box_status(const box_t *b, uint8_t out[32]);
