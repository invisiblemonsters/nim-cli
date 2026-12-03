# Nim CLI

Play the classic stone-taking game in your terminal. On each turn, remove at least one stone from a single pile. The last stone wins in classic Nim and loses in misère Nim. Play against an optimal computer opponent or share the keyboard with a friend.

## Play

Requires Python 3.9 or newer. No dependencies.

```sh
python nim.py                          # Default piles: 3, 4, 5
python nim.py 2 4 6 --misere            # Custom piles, last stone loses
python nim.py 3 4 --two-player         # Play with a friend
python nim.py --computer-first         # Let the computer go first
```

At the prompt, enter the pile number and the number of stones to take, such as `2 1` to take one stone from pile 2. Type `q` to quit.

## Tests

```sh
python -m unittest -v
```

The suite checks both rules against a brute-force game-tree search on all arrangements of up to four piles with zero to five stones in each. It also exercises complete games and invalid input through the CLI.

MIT license. See [LICENSE](LICENSE).
