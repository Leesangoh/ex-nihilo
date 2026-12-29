/* Settings and readings of the battery monitor BQ76952: 13 cells in series, 2 parallel, shunt 0.5 mOhm. Register names and units: TI reference manual SLUUBY2B. */
#pragma once
#include <stdbool.h>
#include <stdint.h>
typedef struct { bool (*write)(uint8_t reg, const uint8_t *d, int n); bool (*read)(uint8_t reg, uint8_t *d, int n); void (*wait_us)(int us); } bq_bus_t;
typedef struct { float v_cell[13], v_stack, v_bus, i, t[2]; uint8_t safety[3], fet; uint16_t status; float soc; bool ok; } battery_t;
bool battery_setup(const bq_bus_t *b);              /* writes every setting and reads each one back. False: nothing may be switched on */
bool battery_read(const bq_bus_t *b, battery_t *s, float dt);
bool battery_fets(const bq_bus_t *b, bool on);      /* on: the chip charges the bus through the resistors first, then closes the main switch by itself */
