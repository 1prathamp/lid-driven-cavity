"""Draws the two velocity profiles against Ghia et al., saved as images/centreline-comparison.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt

from compare import HERE, centre_lines, read_ghia

BLUE, ORANGE = "#2a55d6", "#e0620d"
INK, SOFT, RULE = "#15171f", "#555b6e", "#dfe2ea"
DOTS = dict(color=ORANGE, ms=8, mec="white", mew=1.5, clip_on=False, zorder=3)

plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": RULE, "axes.axisbelow": True,
})

position, u_line, v_line = centre_lines()
n = len(position) - 2  # minus the two walls
figure, (left, right) = plt.subplots(1, 2, figsize=(10, 4.8), layout="constrained")

# sideways velocity, going up the middle
where, ghia = read_ghia("u")
left.plot(u_line, position, color=BLUE, lw=2, label=f"OpenFOAM, {n} × {n} cells")
left.plot(ghia, where, "o", label="Ghia et al. (1982)", **DOTS)
left.set(title="Sideways velocity, bottom to top", xlabel="u / lid speed", ylabel="Height y / L", ylim=(0, 1))
left.legend(frameon=False, loc="lower right")

# up and down velocity, going across the middle
where, ghia = read_ghia("v")
right.plot(position, v_line, color=BLUE, lw=2)
right.plot(where, ghia, "o", **DOTS)
right.set(title="Up and down velocity, left to right", xlabel="Distance x / L", ylabel="v / lid speed", xlim=(0, 1))

(HERE / "images").mkdir(exist_ok=True)
figure.savefig(HERE / "images" / "centreline-comparison.png", dpi=160)
