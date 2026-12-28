#define _GNU_SOURCE
#include <errno.h>
#include <sched.h>
#include <signal.h>
#include <sys/wait.h>
static char stack[65536] __attribute__((aligned(16)));
static int child(void *p) { return 7; }
int main(void)
{
    int st = 0, pid = clone(child, stack + sizeof stack, 0x4000 | 0x100 | SIGCHLD, 0);
    if (pid < 0) return errno;
    waitpid(pid, &st, 0);
    return WEXITSTATUS(st) == 7 ? 0 : 1;
}
