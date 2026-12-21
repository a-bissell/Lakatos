/* Standalone host simulation. A zero exit status means every check passed. */
#include "rotary8.h"

static int sensor(int x) {
    return x == 1 || x == 3 || x == 4;
}

int main(void) {
    rotary_state state;
    int move, reached[16] = {0};
    for (int start = 0; start < 8; ++start) {
        int x = start, history = 0;
        rotary_reset(&state);
        for (int t = 0; t < 4; ++t) {
            int bit = sensor(x);
            history = 2 * history + bit;
            if (rotary_step(&state, bit, &move) != ROTARY_TICK) return 1;
            if (move < -1 || move > 1) return 2;
            x = (x + move + 8) % 8;
        }
        if (x != 0 || reached[history]) return 3;
        reached[history] = 1;
        if (rotary_step(&state, 0, &move) != ROTARY_DONE || move != 0) return 4;
        if (rotary_step(&state, 1, &move) != ROTARY_DONE || move != 0) return 5;
    }
    /* All four-bit words outside the eight nominal traces must latch a fault. */
    for (int word = 0; word < 16; ++word) {
        if (reached[word]) continue;
        rotary_reset(&state);
        int fault = 0;
        for (int shift = 3; shift >= 0; --shift) {
            int bit = (word >> shift) & 1;
            if (rotary_step(&state, bit, &move) == ROTARY_FAULT) {
                if (move != 0) return 6;
                fault = 1;
                break;
            }
        }
        if (!fault || rotary_step(&state, 0, &move) != ROTARY_FAULT || move != 0) return 7;
    }
    for (int invalid = -1; invalid <= 2; invalid += 3) {
        rotary_reset(&state);
        if (rotary_step(&state, invalid, &move) != ROTARY_FAULT || move != 0) return 8;
        if (rotary_step(&state, 1, &move) != ROTARY_FAULT || move != 0) return 9;
    }
    /* Negative control. Flip the last reading from start 5. The resulting
       word matches the valid start-6 trace, but the actuator ends at 7. */
    rotary_reset(&state);
    int x = 5;
    for (int t = 0; t < 4; ++t) {
        int bit = sensor(x) ^ (t == 3);
        if (rotary_step(&state, bit, &move) != ROTARY_TICK) return 10;
        x = (x + move + 8) % 8;
    }
    if (x != 7) return 11;
    return 0;
}
