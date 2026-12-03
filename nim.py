"""Play a game of Nim with classic or misere rules."""

import argparse
from functools import reduce
from operator import xor
import sys


def take(piles, pile, count):
    """Return the position after removing count stones from a zero-based pile."""
    if not 0 <= pile < len(piles):
        raise ValueError("No such pile.")
    if not 1 <= count <= piles[pile]:
        raise ValueError("Take at least one stone, and no more than the pile contains.")
    return (*piles[:pile], piles[pile] - count, *piles[pile + 1 :])


def choose_move(piles, *, misere=False):
    """Return an optimal (pile, count) move, or None if no move is legal."""
    if misere:
        large = [i for i, size in enumerate(piles) if size > 1]
        if len(large) == 1:
            # Leave the other player an odd number of single-stone piles.
            pile = large[0]
            leave = 1 if piles.count(1) % 2 == 0 else 0
            return pile, piles[pile] - leave
        if not large:
            return next(((i, 1) for i, size in enumerate(piles) if size), None)

    total = reduce(xor, piles, 0)
    if total:
        for pile, size in enumerate(piles):
            target = size ^ total
            if target < size:
                return pile, size - target
    # No winning move exists from this position; take one stone if possible.
    return next(((i, 1) for i, size in enumerate(piles) if size), None)


def say(text, *, end="\n"):
    sys.stdout.buffer.write((text + end).encode("utf-8"))
    sys.stdout.buffer.flush()


def play(piles, *, misere, two_player, computer_first):
    players = ("Player 1", "Player 2") if two_player else ("You", "Computer")
    turn = int(computer_first)
    say("Last stone loses." if misere else "Last stone wins.")
    while any(piles):
        say("Piles: " + "  ".join(f"{i}={size}" for i, size in enumerate(piles, 1)))
        if players[turn] == "Computer":
            pile, count = choose_move(piles, misere=misere)
            say(f"Computer takes {count} from pile {pile + 1}.")
            piles = take(piles, pile, count)
        else:
            say(f"{players[turn]}: enter PILE COUNT (or q): ", end="")
            line = sys.stdin.readline()
            if not line or line.strip().lower() == "q":
                say("Game ended.")
                return
            try:
                pile_number, count = map(int, line.split())
            except ValueError:
                say("Enter two integers: pile number and stone count.")
                continue
            try:
                piles = take(piles, pile_number - 1, count)
            except ValueError as exc:
                say(str(exc))
                continue
        turn = 1 - turn

    winner = players[turn if misere else 1 - turn]
    say("You win!" if winner == "You" else f"{winner} wins!")


def positive(text):
    try:
        n = int(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("pile size must be a positive integer") from exc
    if n < 1:
        raise argparse.ArgumentTypeError("pile size must be a positive integer")
    return n


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("piles", type=positive, nargs="*", help="starting pile sizes (default: 3 4 5)")
    parser.add_argument("--misere", action="store_true", help="taking the last stone loses")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--two-player", action="store_true", help="play with a friend at one keyboard")
    mode.add_argument("--computer-first", action="store_true", help="let the computer move first")
    args = parser.parse_args(argv)
    try:
        play(tuple(args.piles or (3, 4, 5)), misere=args.misere,
             two_player=args.two_player, computer_first=args.computer_first)
    except KeyboardInterrupt:
        say("\nGame ended.")
        return 130
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
