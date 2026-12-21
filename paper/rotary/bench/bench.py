"""Hand-operated bench trial. Input only the visible bit, never the slot."""
import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from domains.rotary import solve
from one_error import controller, replay


TRACKS = {"A": (0,), "B": (0, 3, 6), "C": (1, 3, 4), "D": (0, 1, 2, 3)}
DIRECTIONS = {-1: "Counterclockwise 45 degrees", 0: "Hold", 1: "Clockwise 45 degrees"}


def build(track, tolerate_flip):
    marks = TRACKS[track]
    if tolerate_flip:
        ticks = {"C": 8, "D": 7}[track]
        policy = controller(sum(1 << i for i in marks), ticks)
        if policy is None:
            raise ValueError("missing one-error policy")
        return ticks, policy
    model = solve(8, marks)
    policy = {}
    for row in model.replay():
        for t, action in enumerate(row.actions):
            key = row.observations[:t+1]
            if policy.setdefault(key, action) != action:
                raise ValueError("conflicting action")
    return model.horizon, policy


def self_test():
    runs = 0
    for track, expected in zip(TRACKS, (7, 8, 4, 4)):
        ticks, policy = build(track, False)
        if ticks != expected:
            raise ValueError(("unexpected nominal horizon", track, ticks))
        for x in range(8):
            history = ""
            for _ in range(ticks):
                history += str(int(x in TRACKS[track]))
                x = (x + policy[history]) % 8
            if x:
                raise ValueError(("missed home", track, history))
            runs += 1
    for track in ("C", "D"):
        ticks, policy = build(track, True)
        runs += replay(TRACKS[track], ticks, policy)
    print("PASS  manual bench policies,", runs, "simulated runs")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--disc", choices=TRACKS, default="C")
    parser.add_argument("--one-error", action="store_true",
                        help="tolerate at most one wrong reading on C or D")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if args.one_error and args.disc not in ("C", "D"):
        parser.error("the one-error presets are C and D")
    ticks, policy = build(args.disc, args.one_error)
    print(f"Disc {args.disc}, {ticks} ticks. Keep the reader at 12 o'clock.")
    print("Use the printed targets face up. Enter 1 for black and 0 for white.")
    history = ""
    for t in range(ticks):
        try:
            bit = input(f"Tick {t+1}/{ticks}, bit? ").strip()
        except EOFError:
            raise SystemExit("Stopped before the next command. No final result.")
        if bit not in ("0", "1") or history + bit not in policy:
            raise SystemExit("Invalid reading or impossible history. Stop and recheck the setup.")
        history += bit
        print(DIRECTIONS[policy[history]])
    print(f"Readings {history}. After the final command, check the slot independently. Expected 0.")


if __name__ == "__main__":
    main()
