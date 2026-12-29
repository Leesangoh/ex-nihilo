/* Watch controller of the power box. Logic only: the caller reads and drives the pins (see hardware/electronics/boards/power_supply). */
#pragma once
#include <stdbool.h>
#include <stdint.h>
enum watch_state { W_OFF, W_PRECHARGE, W_TEST, W_READY, W_RUN, W_STOPPING, W_FAULT, W_SUPPLY };
enum watch_fault { WF_PRECHARGE=1, WF_BATTERY=2, WF_STO=4, WF_BUS=8, WF_HOT=16, WF_BUTTON=32, WF_BRAKE=64, WF_SUPPLY=128, WF_COMPUTER=256 };
typedef struct { bool key, start, stop_a, stop_b;           /* stop_x: contact closed */
    bool sto_a, sto_b, bms_ok, brake_on, pg24, pg18, fan_ok, computer_alive; float v_bat, v_bus, t_cell, t_brake, t_air, i_bat; } watch_in_t;   /* i_bat: positive into the battery */
typedef struct { bool precharge, main_on, en_a, en_b, fan, send_arm, send_stop, charging; float power_limit; } watch_out_t;
typedef struct { enum watch_state s; uint32_t faults; float t, t_brake_on, t_mismatch, t_hot, t_charge; bool start_last; int test; } watch_t;
void watch_step(watch_t *w, const watch_in_t *in, watch_out_t *o, float dt);
