from functools import cache
from itertools import product
from pathlib import Path
import subprocess
import sys
import unittest

from nim import choose_move, take


@cache
def winning(state, misere):
    """Independent exhaustive reference; it does not use the Nim strategy."""
    if not any(state):
        return misere
    return any(
        not winning(state[:i] + (left,) + state[i + 1 :], misere)
        for i, size in enumerate(state)
        for left in range(size)
    )


class NimRulesTests(unittest.TestCase):
    def test_take_changes_exactly_one_pile(self):
        original = (2, 4, 1)
        self.assertEqual(take(original, 1, 3), (2, 1, 1))
        self.assertEqual(original, (2, 4, 1))

    def test_out_of_bounds_moves(self):
        for pile, count in [(-1, 1), (3, 1), (0, 0), (1, -1), (1, 5), (2, 1)]:
            with self.subTest(pile=pile, count=count), self.assertRaises(ValueError):
                take((2, 4, 0), pile, count)

    def test_misere_one_large_pile(self):
        self.assertEqual(choose_move((1, 5, 1), misere=True), (1, 4))
        self.assertEqual(choose_move((1, 5, 0), misere=True), (1, 5))

    def test_strategy_matches_exhaustive_reference(self):
        for misere in (False, True):
            won = lost = 0
            for width in range(1, 5):
                for state in product(range(6), repeat=width):
                    move = choose_move(state, misere=misere)
                    if not any(state):
                        self.assertIsNone(move)
                        continue
                    self.assertIsNotNone(move, (state, misere))
                    i, count = move
                    self.assertTrue(0 <= i < width and 1 <= count <= state[i], (state, move))
                    new_state = state[:i] + (state[i] - count,) + state[i + 1 :]
                    can_win = winning(state, misere)
                    self.assertEqual(can_win, not winning(new_state, misere), (state, misere))
                    won += can_win
                    lost += not can_win
            self.assertGreater(won, 0)
            self.assertGreater(lost, 0)


class CommandLineTests(unittest.TestCase):
    def run_game(self, *args, moves=b""):
        script = Path(__file__).resolve().with_name("nim.py")
        return subprocess.run([sys.executable, str(script), *args], input=moves,
                              capture_output=True, timeout=5)

    def test_last_stone_wins_in_classic_game(self):
        result = self.run_game("1", "--two-player", moves=b"1 1\n")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.endswith(b"Player 1 wins!\n"))

    def test_last_stone_loses_in_misere_game(self):
        result = self.run_game("1", "--misere", moves=b"1 1\n")
        self.assertEqual(result.returncode, 0)
        self.assertTrue(result.stdout.endswith(b"Computer wins!\n"))

    def test_computer_can_move_first(self):
        result = self.run_game("1", "--computer-first", "--misere")
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"Computer takes 1 from pile 1.\n", result.stdout)
        self.assertTrue(result.stdout.endswith(b"You win!\n"))

    def test_bad_moves_do_not_consume_turn(self):
        result = self.run_game("1", "--two-player", moves=b"oops\n0 1\n1 2\n1 1\n")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.count(b"Player 1: enter"), 4)
        self.assertNotIn(b"Player 2: enter", result.stdout)
        self.assertIn(b"Enter two integers", result.stdout)
        self.assertIn(b"No such pile.", result.stdout)
        self.assertIn(b"Take at least one stone", result.stdout)

    def test_quit_and_eof(self):
        for moves in (b"q\n", b""):
            with self.subTest(moves=moves):
                result = self.run_game(moves=moves)
                self.assertEqual(result.returncode, 0)
                self.assertIn(b"Piles: 1=3  2=4  3=5\n", result.stdout)
                self.assertTrue(result.stdout.endswith(b"Game ended.\n"))

    def test_invalid_arguments(self):
        for args, message in [(('0',), b"positive integer"),
                              (('x',), b"positive integer"),
                              (('--two-player', '--computer-first'), b"not allowed")]:
            with self.subTest(args=args):
                result = self.run_game(*args)
                self.assertEqual(result.returncode, 2)
                self.assertIn(message, result.stderr)
                self.assertEqual(result.stdout, b"")


if __name__ == "__main__":
    unittest.main()
