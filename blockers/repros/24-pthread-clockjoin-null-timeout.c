#define _GNU_SOURCE
#include <pthread.h>
#include <time.h>
static void *f(void *p) { return p; }
int main(void)
{
    pthread_t t;
    pthread_create(&t, 0, f, 0);
    return pthread_clockjoin_np(t, 0, CLOCK_MONOTONIC, 0);
}
