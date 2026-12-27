"""Checks the cavity run against Ghia et al. (1982) and saves results/comparison.csv."""
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TIME = sys.argv[1] if len(sys.argv) > 1 else "10"  # which time folder to read
LID_SPEED = 1.0  # m/s


def read_velocity():
    """Grab u and v from OpenFOAM's U file as square grids, bottom row first."""
    path = HERE / TIME / "U"
    text = path.read_text()
    block = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\((.*?)\n\)", text, re.S)
    if not block:
        sys.exit(f"No velocities in {path}. Did foamRun finish?")
    count = int(block.group(1))
    vectors = re.findall(r"\(([^()]+)\)", block.group(2))
    values = np.array([[float(n) for n in vector.split()] for vector in vectors])
    n = round(count ** 0.5)
    if n * n != count or len(values) != count:
        sys.exit(f"Expected a square mesh, got {len(values)} of {count} cells.")
    return values[:, 0].reshape(n, n) / LID_SPEED, values[:, 1].reshape(n, n) / LID_SPEED


def middle(field):
    """Values down the middle. An even mesh has no middle column, so average the two next to it."""
    n = field.shape[1]
    return (field[:, (n - 1) // 2] + field[:, n // 2]) / 2


def centre_lines():
    """Positions, plus u going up the middle and v going across it."""
    u, v = read_velocity()
    n = len(u)
    # tack on the walls, since we already know the speed there
    position = np.concatenate([[0], (np.arange(n) + 0.5) / n, [1]])
    u_line = np.concatenate([[0], middle(u), [1]])
    v_line = np.concatenate([[0], middle(v.T), [0]])
    return position, u_line, v_line


def read_ghia(name):
    """Published points for "u" or "v"."""
    data = np.loadtxt(HERE / "reference" / f"ghia1982-re100-{name}.csv", delimiter=",", skiprows=1)
    return data[::-1].T  # flipped so positions go up


def main():
    position, u_line, v_line = centre_lines()
    rows = ["profile,position,ghia,openfoam,difference"]
    for name, line in (("u", u_line), ("v", v_line)):
        where, ghia = read_ghia(name)
        ours = np.interp(where, position, line)
        difference = ours - ghia
        inside = (where > 0) & (where < 1)  # skip the walls, they're a free win
        rms = 100 * np.sqrt(np.mean(difference[inside] ** 2))
        worst = np.argmax(np.abs(difference))
        print(f"{name}: RMS {rms:.2f}% of lid speed, worst {100 * abs(difference[worst]):.2f}% at {where[worst]:.4f}")
        rows += [f"{name},{p:.4f},{a:.5f},{b:.5f},{c:.5f}"
                 for p, a, b, c in zip(where, ghia, ours, difference)]
    (HERE / "results").mkdir(exist_ok=True)
    (HERE / "results" / "comparison.csv").write_text("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
