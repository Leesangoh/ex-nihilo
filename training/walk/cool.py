"""Keeps a badly cooled card out of thermal throttling: at a set temperature training saves and ends with exit code 75.
job.sh waits until the card has cooled and starts it again from the checkpoint. Waiting inside the program does not work:
a card that a program still holds stays at full clock (105 W on an L40S here) and never cooled below 75 C.

It never touches the card's own settings, so it needs no root rights. Pauses change nothing in what is learned, only the time it takes.
"""
import csv, os, subprocess, time

Q = "temperature.gpu,power.draw,clocks.sm,clocks_throttle_reasons.sw_thermal_slowdown"


class Cool:
    def __init__(self, folder, hot=80., local=0):
        ids = [x for x in os.environ.get("CUDA_VISIBLE_DEVICES", "").split(",") if x]; self.id = ids[local] if local < len(ids) else str(local)
        self.hot, self.t = hot, 0.; self.on = hot > 0 and self.read() is not None
        if self.on:
            p = os.path.join(folder, f"temperature_{local}.csv"); new = not os.path.exists(p); self.f = open(p, "a", newline=""); self.w = csv.writer(self.f)
            if new: self.w.writerow(["clock_time", "temp_C", "power_W", "clock_MHz", "slowed_by_heat", "pausing", "iteration"])

    def read(self):
        try: r = subprocess.run(["nvidia-smi", "-i", self.id, f"--query-gpu={Q}", "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=10).stdout.strip().split(", "); return float(r[0]), r[1], r[2], r[3]
        except (OSError, ValueError, IndexError, subprocess.TimeoutExpired): return None

    def __call__(self, it):
        """call once per iteration; looks at the card every 2 s at most; True when it is too hot"""
        if not self.on or time.time() - self.t < 2: return False
        r = self.read(); self.t = time.time()
        if r is None: return False
        self.w.writerow([time.strftime("%F %T"), r[0], r[1], r[2], int(r[3] == "Active"), 0, it]); self.f.flush(); return r[0] >= self.hot
