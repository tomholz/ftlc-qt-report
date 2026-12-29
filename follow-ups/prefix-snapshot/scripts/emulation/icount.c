// icount <file> <cmd...>: run cmd, append "<user-space instructions of cmd and its children> <user s> <sys s>" to <file>
#define _GNU_SOURCE
#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <fcntl.h>
int main(int argc, char** argv) {
    struct perf_event_attr a; memset(&a, 0, sizeof a);
    a.type = PERF_TYPE_HARDWARE; a.size = sizeof a; a.config = PERF_COUNT_HW_INSTRUCTIONS;
    a.disabled = 1; a.inherit = 1; a.exclude_kernel = 1; a.exclude_hv = 1; a.enable_on_exec = 1;
    int p[2]; if (pipe(p)) return 99;
    pid_t c = fork();
    if (!c) { char b; close(p[1]); (void)!read(p[0], &b, 1); execvp(argv[2], argv + 2); _exit(127); }
    int fds[2] = {-1, -1}; const char* pm[2] = {"/sys/bus/event_source/devices/cpu_core/type", "/sys/bus/event_source/devices/cpu_atom/type"};
    for (int i = 0; i < 2; ++i) {   // hybrid processors: one counter per kind of core
        FILE* f = fopen(pm[i], "r"); unsigned t = 0;
        if (!f) { if (i == 0) fds[0] = (int)syscall(SYS_perf_event_open, &a, c, -1, -1, 0); continue; }
        if (fscanf(f, "%u", &t) == 1) { a.config = ((uint64_t)t << 32) | PERF_COUNT_HW_INSTRUCTIONS; fds[i] = (int)syscall(SYS_perf_event_open, &a, c, -1, -1, 0); }
        fclose(f);
    }
    int fd = fds[0] >= 0 || fds[1] >= 0 ? 0 : -1;
    close(p[0]); (void)!write(p[1], "x", 1); close(p[1]);
    int ws; struct rusage ru; wait4(c, &ws, 0, &ru);
    uint64_t n = 0; for (int i = 0; i < 2; ++i) { uint64_t v = 0; if (fds[i] >= 0 && read(fds[i], &v, sizeof v) == sizeof v) n += v; }
    char line[200]; int len = snprintf(line, sizeof line, "%llu %.4f %.4f\n", fd >= 0 ? (unsigned long long)n : 0ULL,
        ru.ru_utime.tv_sec + ru.ru_utime.tv_usec / 1e6, ru.ru_stime.tv_sec + ru.ru_stime.tv_usec / 1e6);
    int o = open(argv[1], O_WRONLY | O_APPEND | O_CREAT, 0644); if (o >= 0) { (void)!write(o, line, len); close(o); }
    return WIFEXITED(ws) ? WEXITSTATUS(ws) : 98;
}
