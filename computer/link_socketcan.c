/* The fast program on the robot computer: runs link.c every millisecond on four real CAN-FD lines and the motion sensor.

       cc -O2 -Wall -o link_socketcan link_socketcan.c link.c -lm
       sudo ./link_socketcan can0 can1 can2 can3 /dev/ttyUSB0

   Order of the lines: left leg and waist, right leg with neck and power box, left arm and hand, right arm and hand. start.sh sets the lines up.
   It shares /dev/shm/ex-nihilo (panel.h) with the Python programs. A line given as a path is a local socket in place of a CAN line, for test_link.py. */
#define _GNU_SOURCE
#include "link.h"
#include <errno.h>
#include <fcntl.h>
#include <linux/can.h>
#include <linux/can/raw.h>
#include <net/if.h>
#include <sched.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/epoll.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <sys/socket.h>
#include <sys/timerfd.h>
#include <sys/un.h>
#include <termios.h>
#include <unistd.h>
static int line[LINES], imu = -1; static uint64_t lost[LINES], late; static volatile sig_atomic_t quit; static link_t L;
static void die(const char *s) { perror(s); exit(1); }
static void on_signal(int s) { (void)s; quit = 1; }
static void to_line(void *ctx, int k, uint32_t id, const uint8_t *d, int len) {
    static const uint8_t SIZE[] = {0,1,2,3,4,5,6,7,8,12,16,20,24,32,48,64}; (void)ctx; struct canfd_frame f; memset(&f, 0, sizeof f); f.can_id = id; f.flags = CANFD_BRS; if (len) memcpy(f.data, d, (size_t)len);
    int i = 0; while (SIZE[i] < len) i++; f.len = SIZE[i]; if (write(line[k], &f, CANFD_MTU) != CANFD_MTU) lost[k]++;                       /* a full queue: the frame is dropped, never kept for later */
}
static int open_line(const char *n) {
    if (n[0] == '/') { int s = socket(AF_UNIX, SOCK_DGRAM | SOCK_NONBLOCK, 0); struct sockaddr_un me = {.sun_family = AF_UNIX}, you = me; snprintf(me.sun_path, sizeof me.sun_path, "%s.pc", n); snprintf(you.sun_path, sizeof you.sun_path, "%s", n); unlink(me.sun_path); if (bind(s, (void *)&me, sizeof me) || connect(s, (void *)&you, sizeof you)) die(n); return s; }
    int s = socket(PF_CAN, SOCK_RAW | SOCK_NONBLOCK, CAN_RAW), on = 1; if (s < 0) die("CAN"); if (setsockopt(s, SOL_CAN_RAW, CAN_RAW_FD_FRAMES, &on, sizeof on)) die("CAN-FD");
    struct ifreq r; memset(&r, 0, sizeof r); snprintf(r.ifr_name, IFNAMSIZ, "%s", n); if (ioctl(s, SIOCGIFINDEX, &r)) die(n); struct sockaddr_can a = {.can_family = AF_CAN, .can_ifindex = r.ifr_ifindex}; if (bind(s, (void *)&a, sizeof a)) die(n); return s;
}
/* motion sensor: Xsens MTi-630, 921600 baud, 400 Hz, data message with quaternion (0x2010) and rate of turn (0x8020), both 4 byte floats, axes x forward, z up. Set once with the maker's program MT Manager */
static int open_imu(const char *n) {
    int f = open(n, O_RDWR | O_NOCTTY | O_NONBLOCK); if (f < 0) die(n); struct termios t; if (tcgetattr(f, &t)) return f; cfmakeraw(&t); cfsetspeed(&t, B921600); t.c_cflag |= CLOCAL | CREAD; t.c_cc[VMIN] = 1; t.c_cc[VTIME] = 0; tcsetattr(f, TCSANOW, &t); return f;
}
static double be(const uint8_t *p) { uint32_t u = (uint32_t)p[0] << 24 | (uint32_t)p[1] << 16 | (uint32_t)p[2] << 8 | p[3]; float x; memcpy(&x, &u, 4); return x; }
static bool imu_message(const uint8_t *b);
static void imu_byte(uint8_t c) {
    static uint8_t b[260]; static int n; b[n++] = c;
    while (n > 0) {                                                                         /* a message that turns out wrong costs one byte, not the good message behind it */
        bool wrong = b[0] != 0xFA || (n > 1 && b[1] != 0xFF) || (n > 2 && b[2] != 0x36) || (n > 3 && b[3] > 250); if (!wrong) { if (n < 5 || n < b[3]+5) return; if (imu_message(b)) { n = 0; return; } }
        int i = 1; while (i < n && b[i] != 0xFA) i++; if (i >= n) { n = 0; return; } memmove(b, b+i, (size_t)(n-i)); n -= i;
    }
}
static bool imu_message(const uint8_t *b) {
    int len = b[3]; uint8_t sum = 0; for (int i = 1; i < len+5; i++) sum = (uint8_t)(sum+b[i]); if (sum) return false;
    double q[4], g[3]; int have = 0;
    for (int i = 4; i+3 <= len+4; i += 3+b[i+2]) { int id = b[i] << 8 | b[i+1], s = b[i+2]; if (i+3+s > len+4) return true; if (id == 0x2010 && s == 16) { for (int k = 0; k < 4; k++) q[k] = be(b+i+3+4*k); have |= 1; } if (id == 0x8020 && s == 12) { for (int k = 0; k < 3; k++) g[k] = be(b+i+3+4*k); have |= 2; } }
    double m = q[0]*q[0]+q[1]*q[1]+q[2]*q[2]+q[3]*q[3]; if (have == 3 && m > .98 && m < 1.02) link_imu(&L, q, g); return true;
}
int main(int n, char **a) {
    if (n != 6) { fprintf(stderr, "usage: link_socketcan can0 can1 can2 can3 /dev/ttyUSB0\n"); return 2; }
    const char *shm = getenv("EX_NIHILO_PANEL"); int f = open(shm ? shm : "/dev/shm/ex-nihilo", O_RDWR | O_CREAT, 0666); if (f < 0 || ftruncate(f, sizeof(panel_t))) die("shared memory");
    panel_t *p = mmap(0, sizeof(panel_t), PROT_READ | PROT_WRITE, MAP_SHARED, f, 0); if (p == MAP_FAILED) die("shared memory"); memset(p, 0, sizeof *p);
    for (int k = 0; k < LINES; k++) line[k] = open_line(a[1+k]); imu = open_imu(a[5]); link_init(&L, p, to_line, 0);
    struct sched_param r = {.sched_priority = 80}; if (sched_setscheduler(0, SCHED_FIFO, &r)) fprintf(stderr, "no real-time priority: run with sudo. Without it the robot stops at every hiccup of the computer\n"); mlockall(MCL_CURRENT | MCL_FUTURE);
    struct sigaction s = {.sa_handler = on_signal}; sigaction(SIGINT, &s, 0); sigaction(SIGTERM, &s, 0);
    int t = timerfd_create(CLOCK_MONOTONIC, TFD_NONBLOCK), e = epoll_create1(0); struct itimerspec it = {{0, 1000000}, {0, 1000000}}; timerfd_settime(t, 0, &it, 0);
    for (int k = 0; k < LINES+2; k++) { struct epoll_event v = {.events = EPOLLIN, .data.u32 = (uint32_t)k}; if (epoll_ctl(e, EPOLL_CTL_ADD, k < LINES ? line[k] : k == LINES ? imu : t, &v)) die("epoll"); }
    uint32_t shown = 0;
    while (!quit) {
        struct epoll_event v[8]; int m = epoll_wait(e, v, 8, 100); if (m < 0 && errno != EINTR) die("epoll");
        for (int i = 0; i < m; i++) {
            int k = (int)v[i].data.u32;
            if (k < LINES) { struct canfd_frame c; ssize_t z; while ((z = read(line[k], &c, sizeof c)) > 0) if ((z == CANFD_MTU || z == CAN_MTU) && !(c.can_id & (CAN_ERR_FLAG | CAN_RTR_FLAG | CAN_EFF_FLAG)) && c.len <= 64) link_rx(&L, k, c.can_id & CAN_SFF_MASK, c.data, c.len); }
            else if (k == LINES) { uint8_t b[512]; ssize_t z; while ((z = read(imu, b, sizeof b)) > 0) for (ssize_t j = 0; j < z; j++) imu_byte(b[j]); if (z == 0 || (z < 0 && errno != EAGAIN && errno != EINTR)) { epoll_ctl(e, EPOLL_CTL_DEL, imu, 0); fprintf(stderr, "motion sensor unplugged\n"); } }
            else { uint64_t x = 0; if (read(t, &x, 8) == 8) { if (x > 1) late += x-1; while (x-- > 0) { bool last = x == 0; if (last) link_ms(&L); else L.ms++; } } }    /* lost milliseconds count for the time-outs, but their frames are not sent twice */
        }
        if (L.ms-shown >= 10000) { shown = L.ms; if (late || lost[0]+lost[1]+lost[2]+lost[3]) fprintf(stderr, "last 10 s: %llu ms late, frames dropped %llu %llu %llu %llu\n", (unsigned long long)late, (unsigned long long)lost[0], (unsigned long long)lost[1], (unsigned long long)lost[2], (unsigned long long)lost[3]); late = 0; memset(lost, 0, sizeof lost); }
    }
    p->stop = 1; for (int k = 0; k < 50; k++) { for (int j = 0; j < LINES; j++) to_line(0, j, 0x001, 0, 0); usleep(10000); } return 0;        /* ending the program sits the robot down */
}
