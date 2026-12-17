#include <stdio.h>
#include <unistd.h>
#include "hwut_runner.h"
static void a(void) { printf("line 1\n"); sleep(2); printf("line 2\n"); }
int main(int argc, char** argv) {
    static const HwutRunner_Choice choice_list[] = { { "a", a }, { NULL, NULL } };
    HwutRunner runner;
    HwutRunner_init(&runner, argc, argv, "probe;", choice_list);
    return HwutRunner_run(&runner);
}
