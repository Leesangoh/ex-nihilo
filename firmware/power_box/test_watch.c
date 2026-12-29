#include "watch.h"
#include <stdio.h>
#include <string.h>
typedef struct { float bus, ca, cb; bool short_bus, weld_a, stuck_b; } box_t; static int bad;
static void check(const char *n, bool ok, float v) { printf("%-86s %7.2f %s\n", n, v, ok ? "ok" : "FAILED"); bad += !ok; }
static void run(watch_t *w, watch_in_t *in, watch_out_t *o, box_t *b, float t) { const float dt = .001f; for (float x = 0; x < t; x += dt) {
    float r = o->main_on ? .01f : o->precharge ? 55 : 1e6f; b->bus += dt*((in->v_bat-b->bus)/r-(b->short_bus ? b->bus/.5f : b->bus/2000))/2.5e-3f*(o->main_on ? .02f : 1); if (b->bus < 0) b->bus = 0; if (b->bus > in->v_bat) b->bus = in->v_bat; in->v_bus = b->bus;
    b->ca = in->stop_a ? 4.7f : b->ca*(1-dt/4.5f); b->cb = in->stop_b ? 4.7f : b->cb*(1-dt/2.4f); in->sto_a = b->ca > 2.5f && o->en_a; in->sto_b = (b->cb > 1.7f && o->en_b) || b->stuck_b; watch_step(w, in, o, dt); } }
/* a stand-in for the battery chip: data memory, checksum, cells */
#include "battery.h"
static uint8_t mem[0x400], buf[34]; static uint16_t addr; static bool cfg, fets; static float cell[16]; static int lie;
static void nowait(int us) { (void)us; }
static bool wr(uint8_t r, const uint8_t *d, int n) {
    if (r == 0x3E) { addr = (uint16_t)(d[0] | d[1] << 8); if (addr == 0x90) cfg = true; if (addr == 0x92) cfg = false; if (addr == 0x95) fets = false; if (addr == 0x96) fets = true; memcpy(buf, d+2, (size_t)(n-2)); if (n == 2 && addr >= 0x9180) memcpy(buf, mem+addr-0x9100, 4); }
    if (r == 0x60) { uint8_t s = (uint8_t)(addr+(addr >> 8)); int k = d[1]-4; for (int i = 0; i < k; i++) s = (uint8_t)(s+buf[i]); if ((uint8_t)~s == d[0] && cfg) memcpy(mem+addr-0x9100, buf, (size_t)k); }
    return true; }
static bool rd(uint8_t r, uint8_t *d, int n) {
    int16_t v = 0; if (r == 0x3E) { d[0] = (uint8_t)addr; d[1] = (uint8_t)(addr >> 8); return true; } if (r == 0x40) { memcpy(d, buf, (size_t)n); if (lie) d[0] ^= 1; return true; }
    if (r >= 0x14 && r < 0x34) v = (int16_t)(cell[(r-0x14)/2]*1000); float s = 0; for (int i = 0; i < 16; i++) s += cell[i]; if (r == 0x34) v = (int16_t)(s*100); if (r == 0x38) v = (int16_t)(fets ? s*100 : 0); if (r == 0x3A) v = -1200; if (r == 0x70 || r == 0x74) v = 3032; if (n == 1) { d[0] = 0; return true; } d[0] = (uint8_t)v; d[1] = (uint8_t)(v >> 8); return true; }
static void chip_test(void) {
    bq_bus_t bus = {wr, rd, nowait}; battery_t s = {0}; for (int i = 0; i < 16; i++) cell[i] = i < 12 || i == 15 ? 3.85f : 0; check("battery chip: every setting written and read back", battery_setup(&bus) && !cfg, 0);
    check("  cells 1 to 12 and 16 in use", mem[0x204] == 0xFF && mem[0x205] == 0x8F, 0); check("  stays open until told", mem[0x208] == 0x3D && !fets, 0); check("  empty limit of a cell, V", mem[0x175]*.0506f > 2.7f && mem[0x175]*.0506f < 2.9f, mem[0x175]*.0506f); check("  full limit of a cell, V", mem[0x178]*.0506f > 4.2f && mem[0x178]*.0506f < 4.3f, mem[0x178]*.0506f); check("  overcurrent, A", mem[0x182] == 27, mem[0x182]*4);
    battery_read(&bus, &s, .1f); check("  13 cells add up to the stack", s.ok && s.v_stack > 49.9f && s.v_stack < 50.2f, s.v_stack); check("  current, A", s.i < -11.9f && s.i > -12.1f, s.i); check("  temperature, C", s.t[0] > 29.5f && s.t[0] < 30.5f, s.t[0]); check("  charge estimate, percent", s.soc > .5f && s.soc < .8f, s.soc*100);
    cell[4] = 0; battery_read(&bus, &s, .1f); check("  loose sense wire is noticed", !s.ok || s.v_cell[4] < 1, s.v_cell[4]); lie = 1; check("  a setting that did not stick stops everything", !battery_setup(&bus), 0); lie = 0;
}
int main(void) {
    const watch_in_t good = {.key=true,.stop_a=true,.stop_b=true,.bms_ok=true,.pg24=true,.pg18=true,.fan_ok=true,.computer_alive=true,.v_bat=50,.t_cell=30,.t_brake=30,.t_air=30}; watch_t w; watch_in_t in; watch_out_t o; box_t b;
    #define NEW() (memset(&w,0,sizeof w),memset(&o,0,sizeof o),memset(&b,0,sizeof b),in=good)
    #define UP() (NEW(),run(&w,&in,&o,&b,1.5f),in.start=true,run(&w,&in,&o,&b,.5f),in.start=false)
    NEW(); run(&w,&in,&o,&b,1.5f); check("key on: ready after pre-charge and self test", w.s==W_READY && !w.faults, w.s); check("  motors have no gate supply yet", !in.sto_a && !in.sto_b, 0);
    in.start=true; run(&w,&in,&o,&b,.5f); check("start button: both channels on", w.s==W_RUN && in.sto_a && in.sto_b, w.s);
    NEW(); in.start=true; run(&w,&in,&o,&b,2); check("start button held while switching on: does not start", w.s==W_READY, w.s);
    UP(); in.stop_a=in.stop_b=false; run(&w,&in,&o,&b,.002f); check("stop button: stop frame within 2 ms", o.send_stop, w.t); check("  power stays for the sit down motion", in.sto_a && in.sto_b, 0); run(&w,&in,&o,&b,2.35f); bool still=in.sto_a||in.sto_b; run(&w,&in,&o,&b,.6f); check("  both channels off 3 s later", !in.sto_a && !in.sto_b, still); in.stop_a=in.stop_b=true; run(&w,&in,&o,&b,2); check("  button released: no restart by itself", w.s==W_READY && !in.sto_a, w.s);
    NEW(); b.short_bus=true; run(&w,&in,&o,&b,4); check("short on the bus: main switch never closes", w.s==W_FAULT && !o.main_on && (w.faults&WF_PRECHARGE), w.faults);
    NEW(); b.stuck_b=true; run(&w,&in,&o,&b,2); check("channel B cannot switch off: found at power up", w.s==W_FAULT && (w.faults&WF_STO), w.faults);
    UP(); in.stop_a=false; run(&w,&in,&o,&b,3.5f); check("only one contact of the button opens: stops, then locked", w.s==W_FAULT && (w.faults&WF_BUTTON) && !in.sto_a && !in.sto_b, w.faults);
    UP(); in.computer_alive=false; run(&w,&in,&o,&b,.01f); check("computer silent: sit down", w.s==W_STOPPING, w.s); run(&w,&in,&o,&b,3); check("  then locked", w.s==W_FAULT, w.faults);
    UP(); in.t_cell=62; run(&w,&in,&o,&b,.01f); check("cell at 62 C: sit down and fans off", w.s==W_STOPPING && !o.fan, w.faults); run(&w,&in,&o,&b,3); check("  then the battery is cut off", !o.main_on, 0);
    UP(); in.brake_on=true; run(&w,&in,&o,&b,5); check("brake resistor stuck on: battery cut off", !o.main_on, w.faults);
    UP(); for (float x = 0; x < 20 && o.main_on; x += .05f) { in.t_brake += 15.5f*.05f; run(&w,&in,&o,&b,.05f); } check("switch of the brake resistor fused shut (900 W into two 50 W resistors): battery cut off before 200 C", !o.main_on && in.t_brake < 200, in.t_brake);
    UP(); in.v_bat=39; run(&w,&in,&o,&b,.1f); check("low battery: power limit falls", o.power_limit>.4f && o.power_limit<.6f, o.power_limit); UP(); in.fan_ok=false; run(&w,&in,&o,&b,.1f); check("fan stands still: half power", o.power_limit==.5f, o.power_limit);
    UP(); in.key=false; run(&w,&in,&o,&b,.01f); check("key off while running: sits down first", w.s==W_STOPPING, w.s); run(&w,&in,&o,&b,3); check("  then everything is off", w.s==W_OFF && !o.main_on && !in.sto_a, w.s);
    NEW(); in.i_bat=8; run(&w,&in,&o,&b,1.5f); in.start=true; run(&w,&in,&o,&b,.5f); check("charger connected: main switch closed, robot does not start", w.s==W_READY && o.main_on && o.charging && !in.sto_a, w.s); in.start=false; in.i_bat=0; run(&w,&in,&o,&b,1); in.start=true; run(&w,&in,&o,&b,.5f); check("  charger gone: starts", w.s==W_RUN, w.s);
    chip_test();
    printf(bad ? "%d checks FAILED\n" : "all checks passed\n", bad); return bad;
}
