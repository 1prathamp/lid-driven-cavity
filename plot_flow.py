"""Draws the speed and streamlines in the box, saved as images/flow.png."""
import matplotlib
matplotlib.use("Agg")  # no window, just save the file
import matplotlib.pyplot as plt
import numpy as np

from compare import HERE, read_velocity

INK, SOFT = "#15171f", "#555b6e"

plt.rcParams.update({
    "font.size": 11, "text.color": INK, "axes.labelcolor": INK, "axes.edgecolor": SOFT,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False,
})

u, v = read_velocity()
n = len(u)
edges = np.linspace(0, 1, n + 1)
centres = (np.arange(n) + 0.5) / n

figure, axes = plt.subplots(figsize=(6.4, 5.4), layout="constrained")
# colour = speed, one square per cell
picture = axes.pcolormesh(edges, edges, np.hypot(u, v), cmap="Blues", vmin=0, vmax=1)
# lines = where the fluid is heading
axes.streamplot(centres, centres, u, v, color=INK, linewidth=0.8, density=1.1, arrowsize=0.9)
axes.set(aspect="equal", xlim=(0, 1), ylim=(0, 1), xlabel="x / L", ylabel="y / L",
         title="Speed and flow direction (lid moves right)")
figure.colorbar(picture, label="Speed / lid speed", shrink=0.9)

(HERE / "images").mkdir(exist_ok=True)
figure.savefig(HERE / "images" / "flow.png", dpi=160)
