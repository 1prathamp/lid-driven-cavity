"""Compare the cavity simulation with Ghia, Ghia and Shin (1982) at Re = 100.

Usage, from this folder:  python compare.py [time folder, default 10]

Reads the velocity file U that foamRun wrote, takes the velocity along the two
centre lines of the box, and compares it with the published values.
Writes two pictures to images/ and a table to results/.
"""
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
LID_SPEED = 1.0  # m/s, from 0/U

BLUE, ORANGE = "#2a55d6", "#e0620d"
INK, SOFT, RULE = "#15171f", "#555b6e", "#dfe2ea"


def read_velocity(path):
    """Return u and v as square arrays indexed [row from the bottom, column from the left]."""
    text = path.read_text()
    block = re.search(r"internalField\s+nonuniform\s+List<vector>\s*(\d+)\s*\((.*?)\n\)", text, re.S)
    if not block:
        sys.exit(f"{path} has no solved velocity field. Has foamRun finished?")
    count = int(block.group(1))
    vectors = np.array(re.findall(r"\(([^()]+)\)", block.group(2)))
    values = np.array([[float(n) for n in vector.split()] for vector in vectors])
    n = round(count ** 0.5)
    if n * n != count or len(values) != count:
        sys.exit(f"Expected a square one-block mesh, but found {len(values)} of {count} cells.")
    # blockMesh numbers the cells left to right, then row by row from the bottom.
    return values[:, 0].reshape(n, n) / LID_SPEED, values[:, 1].reshape(n, n) / LID_SPEED


def middle(field):
    """Value on the centre line x = 0.5 of an array indexed [row, column]."""
    n = field.shape[1]
    # With an even number of cells the centre line runs between two of them, so average both.
    return (field[:, (n - 1) // 2] + field[:, n // 2]) / 2


def read_reference(name):
    data = np.loadtxt(HERE / "reference" / name, delimiter=",", skiprows=1)
    return data[::-1]  # np.interp needs increasing positions


def main():
    time = sys.argv[1] if len(sys.argv) > 1 else "10"
    u, v = read_velocity(HERE / time / "U")
    n = len(u)
    centres = (np.arange(n) + 0.5) / n

    # Add the known wall values, so the profiles reach the edges of the box.
    position = np.concatenate([[0], centres, [1]])
    u_line = np.concatenate([[0], middle(u), [1]])
    v_line = np.concatenate([[0], middle(v.T), [0]])

    profiles = [
        ("u on the vertical centre line", "y", u_line, read_reference("ghia1982-re100-u.csv")),
        ("v on the horizontal centre line", "x", v_line, read_reference("ghia1982-re100-v.csv")),
    ]

    (HERE / "images").mkdir(exist_ok=True)
    (HERE / "results").mkdir(exist_ok=True)
    rows = ["profile,position,ghia,openfoam,difference"]
    print(f"Mesh {n} x {n}, time {time} s. Differences are in % of the lid speed.")
    for name, axis, line, reference in profiles:
        where, published = reference.T
        simulated = np.interp(where, position, line)
        difference = simulated - published
        inside = (where > 0) & (where < 1)  # the wall values are given, not predicted
        rms = 100 * np.sqrt(np.mean(difference[inside] ** 2))
        worst = np.argmax(np.abs(difference))
        print(f"{name}: RMS {rms:.2f}, largest {100 * abs(difference[worst]):.2f} at {axis} = {where[worst]:.4f}")
        rows += [f"{name[0]},{p:.4f},{a:.5f},{b:.5f},{c:.5f}"
                 for p, a, b, c in zip(where, published, simulated, difference)]
    (HERE / "results" / "comparison.csv").write_text("\n".join(rows) + "\n")

    plt.rcParams.update({
        "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": SOFT,
        "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False,
        "axes.spines.right": False, "axes.grid": True, "grid.color": RULE, "axes.axisbelow": True,
    })

    figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.8), layout="constrained")
    _, _, line, reference = profiles[0]
    left.plot(line, position, color=BLUE, lw=2, label=f"OpenFOAM, {n} × {n} cells")
    left.plot(reference[:, 1], reference[:, 0], "o", color=ORANGE, ms=8, mec="white", mew=1.5,
              label="Ghia et al. (1982)", clip_on=False, zorder=3)
    left.set(title="Sideways velocity, bottom to top", xlabel="u / lid speed", ylabel="Height y / L", ylim=(0, 1))
    left.legend(frameon=False, loc="lower right")
    _, _, line, reference = profiles[1]
    right.plot(position, line, color=BLUE, lw=2)
    right.plot(reference[:, 0], reference[:, 1], "o", color=ORANGE, ms=8, mec="white", mew=1.5,
               clip_on=False, zorder=3)
    right.set(title="Up and down velocity, left to right", xlabel="Distance x / L", ylabel="v / lid speed", xlim=(0, 1))
    figure.savefig(HERE / "images" / "centreline-comparison.png", dpi=160)

    figure, axes = plt.subplots(figsize=(6.4, 5.4), layout="constrained")
    edges = np.linspace(0, 1, n + 1)
    picture = axes.pcolormesh(edges, edges, np.hypot(u, v), cmap="Blues", vmin=0, vmax=1)
    axes.streamplot(centres, centres, u, v, color=INK, linewidth=0.8, density=1.1, arrowsize=0.9)
    axes.set(aspect="equal", xlim=(0, 1), ylim=(0, 1), xlabel="x / L", ylabel="y / L",
             title="Speed and flow direction (lid moves right)")
    axes.grid(False)
    figure.colorbar(picture, label="Speed / lid speed", shrink=0.9)
    figure.savefig(HERE / "images" / "flow.png", dpi=160)


if __name__ == "__main__":
    main()
