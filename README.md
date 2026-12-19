<div align="center">
  <img src="assets/bsnu.png" width="84" alt="Beni Suef National University">
  <h1>Water Jug Studio</h1>
  <p><strong>Can you measure exactly 2 litres with unmarked 4 L and 3 L jugs?</strong></p>
  <p>Watch BFS and DFS solve the same puzzle, then inspect every move and every expanded state.</p>
  <p><a href="docs/Water-Jug-Studio.pdf">Project report</a> · <a href="docs/Gallery.md">Screenshot gallery</a> · <a href="docs/videos/search.mp4">Video demo</a> · <a href="docs/Discussion-AR.md">دليل المناقشة بالعربي</a></p>
</div>

![Solver paths for two litres. BFS finishes in four moves, DFS in six.](docs/images/search.gif)

*This animation replays the paths returned by the two solvers. Each move takes the same amount of screen time so you can compare the paths.*

## What the comparison shows

BFS reaches the goal in **four moves**. DFS takes **six**, yet expands two fewer states. A shorter solution and a smaller search are different measurements.

| Jug A / Jug B / target | BFS moves | DFS moves | BFS expanded | DFS expanded |
|---|---:|---:|---:|---:|
| 4 L / 3 L / 2 L | 4 | 6 | 9 | 7 |
| 5 L / 3 L / 4 L | 6 | 6 | 12 | 7 |
| 4 L / 3 L / 0 L | 0 | 0 | 0 | 0 |
| 4 L / 2 L / 3 L | Impossible | Impossible | 0 | 0 |

For the first puzzle, fill B, pour it into A, fill B again and top up A. That last pour transfers just one litre, leaving **2 L in B**.

## Run locally

Python 3 with Tkinter is sufficient. There are no third-party packages to install. Open the repository folder in PyCharm and run **main.py**, or run the commands below from the project root. On Windows, use `python` in place of `python3`.

```bash
python3 main.py
```

Select **Award Full Marks to Continue** on the credits screen. The button opens the dashboard. In **Simulator**, set A to 4, B to 3 and the target to 2. Choose **Solve** and then **Play**. In **Battle Mode**, select **Run BFS vs DFS** to print both paths and the comparison table in your terminal.

### Console only

```bash
python3 main.py --console 4 3 2
```

Run `python3 console.py` for interactive prompts. Console mode works without Tkinter.

## Inside the app

![Battle Mode on macOS comparing two six-move solutions](docs/images/battle.png)

| View | What to try |
|---|---|
| Simulator | Step through a solution, try manual moves or export a path to CSV or TXT. |
| Battle Mode | Compare moves, expanded states, visited states, peak frontier and runtime. |
| Search Explorer | Distinguish the expansion order from the final solution path. |
| Analytics | Compare counts and timings. Each chart uses its own scale. |
| History | Revisit local runs and export a CSV. History files are excluded from Git. |

## How the solvers work

Each state stores the litres in A and B. Start at (0, 0). Fill either jug, empty either jug or pour in either direction. A pour ends when the source is empty or the destination is full. The goal must fit in one jug and be divisible by the greatest common divisor of the capacities.

- **BFS** uses a FIFO queue. Unit-cost moves make the first goal a shortest solution.
- **DFS** uses a LIFO stack. Its solution depends on the order of moves. It can tie BFS, as the screenshot shows.
- Both searches mark states when discovered and record parent links. An expanded state is one whose successors were generated. The goal is checked before expansion.
- The timer includes validation, search and path reconstruction. It excludes printing and animation. See the [measured results](docs/Water-Jug-Studio.pdf) for sample timings.

## Source map

| Area | Files |
|---|---|
| Rules and validation | [problem.py](problem.py) |
| Algorithms and paths | [bfs.py](bfs.py) · [dfs.py](dfs.py) · [search_result.py](search_result.py) |
| Measurements and reports | [comparison.py](comparison.py) · [console.py](console.py) |
| Desktop interface | [main.py](main.py) · [GUI.py](GUI.py) · [visualization.py](visualization.py) · [welcome.py](welcome.py) |

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The [test suite](tests/) checks legal moves, invalid inputs, impossible goals and the single-entry welcome transition. It also checks both solvers across 1,200 input combinations, comparing BFS distances against a level-by-level reference.

## Team

**Beni Suef National University** · Faculty of Computers and Artificial Intelligence  
Introduction to Artificial Intelligence · Project 07 · Uninformed Search

| Developed by | |
|---|---|
| Abdelrahman Nagm eldin (team leader) | Hossam Hasan Gaber |
| Hasan Ahmed Yasin | Adham Ahmed Mohamed |

**Supervised by** Dr. Noha Yahia and Eng. Osama Mohamed.
