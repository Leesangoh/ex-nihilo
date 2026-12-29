#include "watch.h"
#include <stdio.h>
#include <string.h>
typedef struct { float bus, ca, cb; bool short_bus, weld_a, stuck_b; } box_t; static int bad;
static void check(const char *n, bool ok, float v) { printf("%-86s %7.2f %s\n", n, v, ok ? "ok" : "FAILED"); bad += !ok; }
static void run(watch_t *w, watch_in_t *in, watch_out_t *o, box_t *b, float t) { const float dt = .001f; for (float x = 0; x < t; x += dt) {
    float r = o->main_on ? .01f : o->precharge ? 55 : 1e6f; b->bus += dt*((in->v_bat-b->bus)/r-(b->short_bus ? b->bus/.5f : b->bus/2000))/2.5e-3f*(o->main_on ? .02f : 1); if (b->bus < 0) b->bus = 0; if (b->bus > in->v_bat) b->bus = in->v_bat; in->v_bus = b->bus;
    b->ca = in->stop_a ? 4.7f : b->ca*(1-dt/4.5f); b->cb = in->stop_b ? 4.7f : b->cb*(1-dt/2.4f); in->sto_a = b->ca > 2.5f && o->en_a; in->sto_b = (b->cb > 1.7f && o->en_b) || b->stuck_b; watch_step(w, in, o, dt); } }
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
    printf(bad ? "%d checks FAILED\n" : "all checks passed\n", bad); return bad;
}
