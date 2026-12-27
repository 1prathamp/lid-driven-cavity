# Lid-driven cavity

Laminar flow in a square box with a sliding lid, simulated in OpenFOAM at Reynolds number 100. On a 20 × 20 mesh, the centre line velocities stay within 1.4% of the lid speed of the published values from Ghia, Ghia and Shin (1982).

**[Read the write-up on my portfolio](https://1prathamp.github.io/engineering-portfolio/projects/lid-driven-cavity.html)**

![OpenFOAM velocity profiles plotted against the Ghia et al. points](images/centreline-comparison.png)

## Question

Does a basic OpenFOAM setup reproduce a well-known benchmark? The lid-driven cavity has simple geometry and published velocities to check against, so it is a good first test of the mesh, the settings and the way results are read out.

## Setup

| Setting | Value | Why |
| --- | --- | --- |
| Box | 0.1 × 0.1 m, one cell deep | Size from the OpenFOAM tutorial. One cell makes the case 2D |
| Lid speed, U | 1 m/s to the right | Drives the flow |
| Other walls | No slip | Fluid touching a wall does not move |
| Kinematic viscosity, ν | 0.001 m²/s | Gives Re = U L / ν = 1 × 0.1 / 0.001 = 100 |
| Flow model | Laminar | The benchmark flow at Re = 100 is laminar |
| Mesh | 20 × 20 equal cells | Tutorial default, and coarse |
| Time | 0 to 10 s, in steps of 0.005 s | The lid travels 100 box widths. The Courant number is about 1 (1 × 0.005 / 0.005) |

The case starts from the `incompressibleFluid/cavity` tutorial in OpenFOAM 14. Two things were changed: `nu` in `constant/physicalProperties` (from 1e-05), and `simulationType` in `constant/momentumTransport` (to `laminar`). The tutorial's turbulence files in `0/` are still there, but a laminar run does not use them.

## Results

OpenFOAM calculated the velocities. Three short Python scripts then read its output:

- [compare.py](compare.py) works out the differences from Ghia et al.
- [plot_profiles.py](plot_profiles.py) draws the two velocity profiles.
- [plot_flow.py](plot_flow.py) draws the speed and flow direction.

![Speed in the box with streamlines](images/flow.png)

The lid drags the top layer to the right. That fluid turns down the right wall and circulates around a centre in the upper right part of the box. The lower part barely moves.

## Check

`compare.py` takes u along the vertical centre line and v along the horizontal one, and compares them with the Ghia et al. tables at the 15 points inside the box on each line.

| Profile | RMS difference | Largest difference |
| --- | --- | --- |
| u, vertical centre line | 0.77% of lid speed | 1.35%, at y/L = 0.4531 |
| v, horizontal centre line | 0.66% of lid speed | 0.90%, at x/L = 0.9453 |

The simulated swirl is slightly too weak. At y/L = 0.4531 the return flow is -0.197 instead of -0.211, which is 6% below the benchmark value itself. A coarse mesh is the likely reason, since Ghia et al. used 129 × 129 grid points, but this has not been tested with a finer mesh yet. All the numbers are in [results/comparison.csv](results/comparison.csv).

## What I learned

The unmodified tutorial is not the classic benchmark. Its viscosity gives Re = 10,000 with a turbulence model, and its picture looked wrong for a laminar cavity. Working out the Reynolds number from the box size, lid speed and viscosity explained why.

## Reference

U. Ghia, K. N. Ghia and C. T. Shin, "High-Re solutions for incompressible flow using the Navier-Stokes equations and a multigrid method", *Journal of Computational Physics* 48, 387–411 (1982). The values in `reference/` are the Re = 100 columns of its centre line velocity tables, taken from online transcriptions ([u](https://gist.github.com/ivan-pi/3e9326d18a366ffe6a8e5bfda6353219), [v](https://gist.github.com/ivan-pi/caa6c6737d36a9140fbcf2ea59c78b3c)).

## License

The code is under the [MIT License](LICENSE).
