# Experiments

## Leading question

When does a more complex controller pay off against a well tuned PI controller? More precisely, which controller keeps a technical system stable and economical under noisy measurement, actuator limits and model error? Every control decision stays reproducible with the values available at that time, from the analytic plant to the real-time measurement.

The first demo is a PT1 process with a limited actuator, followed by a nonlinear two-tank process. The storage of DigitalTwinRL is a further consumer of the generic algorithms. DigitalTwinRL stays responsible for the energy case, the tariff, the training of reinforcement learning and the cost evaluation.

## Model and discretisation

For a linear time-invariant system with process and measurement noise

$$
\dot x=Ax+Bu+w,\qquad y=Cx+Du+v.
$$

With an input held constant over the sample time $T_s$ one gets $A_d=e^{AT_s}$ and $B_d=\int_0^{T_s}e^{A\tau}B\,d\tau$. $A$ is not assumed to be invertible. For PT1 with time constant $T>0$ and gain $K$ exactly

$$
x_{k+1}=a x_k+(1-a)K u_k,\qquad a=e^{-T_s/T}.
$$

Euler, RK4 and the exact step are compared on the same time grid. Controller sample time and integrator step are set separately. Halving the step reports convergence and compute time. Ideal reference states are never used silently as measurements.

## Plants

| Stage | Model | Property to check |
|---|---|---|
| A | PT1, PT2, dead time, spring-mass-damper | Analytic solution, overshoot, phase lag |
| B | [Cascaded Tanks](https://www.nonlinearbenchmark.org/benchmarks/cascaded-tanks), four-tank simulation | Coupled dynamics, overflow, MIMO |
| C | DC motor or [TCLab](https://github.com/jckantor/TCLab), first emulated | Sensor signal, power limit, sampling |
| D | Inverted pendulum, [DFKI double pendulum](https://github.com/dfki-ric-underactuated-lab/double_pendulum), simulated magnetic levitation | Local stabilisation and model uncertainty |
| E | Battery of DigitalTwinRL, [PC-Gym](https://arxiv.org/abs/2410.22093), [CityLearn](https://www.citylearn.net/dev/kpis.html) | Intervention rate, operating cost, multivariable control |

For the real Cascaded Tanks data a model is first estimated from recorded inputs and outputs. An alternative controller cannot be judged causally on the same fixed recording. That needs a validated simulation with model deviations reported separately.

## Controller families

| Method | Model assumption and concept | Controlled comparison |
|---|---|---|
| P, PI, PD, PID | Actuator limits, anti-windup, filtered derivative on the measurement | Direction of action, set point step, load step, saturation |
| On-off, cascade, feedforward, Smith predictor | Hysteresis, separate time scales, known disturbance or dead time model | Lower switching frequency and dead time error |
| State feedback, LQR, LQG | Linear model, estimation with incomplete measurement | Ideal and estimated states labelled separately |
| MPC, NMPC, economic and distributed MPC | Explicit constraints, forecasts and solver budget | Same preview, deadline overrun, fallback action |
| RobustControlLab | H2, H-infinity, tube MPC, robust MPC, disturbance observer, ADRC | Defined uncertainty sets, worst case and conservative cost |
| AdaptiveControlLab | Gain scheduling, MRAC, self-tuning, adaptive MPC | Time-varying parameters with and without tracking |
| Nonlinear | Feedback linearisation, backstepping, sliding mode, DDP | Region of validity, chattering, control effort |
| Learned | Fuzzy, neuro-fuzzy, GP-MPC, differentiable MPC, PPO, SAC, residual RL | Data and training budget separate from online cost |

For PID with $e=r-y$ in the continuous ideal form

$$
u^*(t)=K_p e(t)+K_i\int_0^t e(\tau)d\tau+K_d\frac{de}{dt}.
$$

The integrator stops on errors that push further into saturation or is corrected by back-calculation. The executed actuator value is fed back. A mode change initialises the internal state so that a jump is avoided where possible. Reset, hold and return are tested explicitly.

**LQR.** The discrete cost is $J=\sum_{k=0}^{\infty}(x_k^TQx_k+u_k^TRu_k)$ with $Q\succeq0$ and $R\succ0$. Under suitable stabilisability and detectability the Riccati equation is solved, $u=-Kx$ is applied and the eigenvalues of $A_d-B_dK$ are checked. [python-control](https://python-control.readthedocs.io/en/0.10.2/generated/control.lqr.html) is the reference, with the discrete variant for discrete matrices. Nominal linear stability gives no global guarantee under saturation.

**MPC.** Over a horizon $N$ only the first admissible action is applied.

$$
\min_{u_{0:N-1}}\sum_{k=0}^{N-1}\bigl(e_k^TQe_k+\Delta u_k^TR\Delta u_k\bigr)+V_f(x_N)
$$

subject to $x_{k+1}=f(x_k,u_k)$ and limits on state, input and rate. All controllers get the same forecast information. [do-mpc](https://github.com/do-mpc/do-mpc) and CasADi serve prototypes and [acados](https://docs.acados.org/python_interface/) generated solvers. Status, residuals and solution time are stored. On infeasibility or overrun a defined and checked fallback of the simulation takes over.

**Tuning.** Grid and random search against Bayesian optimisation with Optuna, CMA-ES, differential evolution, particle swarm and NSGA-II, with the same number of simulation evaluations and additionally the same wall time. A [preprint of 2026](https://arxiv.org/abs/2607.21292) on automated controller development motivates a separate study with generated configurations. Only declarative and type-checked proposals run in the simulator, and nothing is transferred to hardware automatically.

## Identification

1. Analyse units, dead time, excitation, saturation and known measurement errors. Split time windows by trial series. Test data serves neither scaling nor parameter search.
2. Least squares, recursive least squares, ARX, ARMAX, Box-Jenkins and N4SID are references. Nonlinear cases add NARX, Hammerstein-Wiener and Gaussian processes.
3. [PySINDy](https://github.com/dynamicslab/pysindy) and [PySR](https://github.com/MilesCranmer/PySR) give interpretable models. Neural ODE, neural state space models, Koopman approaches, PINNs and operator learning are tested under comparable training budgets.
4. For $\dot X\approx\Theta(X,U)\Xi$ one option minimises $\|\dot X-\Theta\Xi\|_F^2+\lambda\|\Xi\|_1$. Derivatives of noisy data are unstable. Smoothing is fitted per training window and the sensitivity to the derivative choice is reported.
5. One-step error, free rollout, extrapolation and closed loop are scored separately. A model may diverge in free run despite a small one-step error. [Nonlinear Benchmark](https://www.nonlinearbenchmark.org/) with Silverbox, Wiener-Hammerstein and Bouc-Wen gives external tests.

## Sensor fusion and faults

Measurements carry timestamp, unit, reference frame and covariance. Complementary and linear Kalman filter come first, then EKF, UKF, particle filter, information filter, factor graphs with [GTSAM](https://gtsam.org/), covariance intersection for unknown correlation and neural filters. Civil laboratory robotics may use [KITTI](https://www.cvlibs.net/datasets/kitti/), [EuRoC](https://projects.asl.ethz.ch/datasets/doku.php?id=kmavvisualinertialdatasets) and TUM RGB-D. Camera, IMU, encoder, LiDAR, GNSS and ultrasound are fused only with documented temporal and spatial calibration.

$$
\hat x^-_k=A_d\hat x_{k-1}+B_du_{k-1},\quad P^-_k=A_dP_{k-1}A_d^T+Q_w
$$

$$
\nu_k=y_k-C\hat x^-_k-Du_k,\quad S_k=CP^-_kC^T+R_v,\quad K_k=P^-_k C^T S_k^{-1}
$$

$$
\hat x_k=\hat x^-_k+K_k\nu_k,\quad NIS_k=\nu_k^T S_k^{-1}\nu_k.
$$

Here $u_k$ is the feedthrough known at measurement time. In practice a linear system is solved, and symmetry and positive semidefiniteness of the covariance are checked. NEES needs a reference state. With a stuck, drifting or delayed sensor the innovations are assigned to the time of their data.

The fault model is $\dot x=Ax+Bu+Ef+w$ and $y=Cx+Du+Ff+v$. The Luenberger observer uses $\dot{\hat x}=A\hat x+Bu+L(y-C\hat x-Du)$. Residuals serve detection, and isolation needs distinguishable signatures. Faults that cannot be identified are reported as a set of possible causes. Parity space, unknown input observer, PCA, ICA, change points, Bayesian networks and autoencoders are tested on simulated sensor and actuator faults. [NASA ADAPT](https://data.nasa.gov/dataset/adapt-dataset) is a separate diagnosis track.

```mermaid
stateDiagram-v2
    [*] --> Nominal
    Nominal --> Suspicious
    Suspicious --> Nominal
    Suspicious --> Degraded
    Degraded --> SafeStop
    Degraded --> RecoveryTest
    RecoveryTest --> Nominal
    RecoveryTest --> SafeStop
    SafeStop --> [*]
```

Passively robust and actively reconfigured control are compared. Fallback controller and safe state belong to the concrete plant, and a universal zero command is not automatically safe.

## Safety

A Simplex architecture combines an experimental controller, an independent monitor and a conservative fallback. For a simulated plant with temperature $T$ one rule is $\mathbf G(T\leq T_{max})$. [RTAMT](https://github.com/cps-atlas/RTAMT) checks temporal requirements offline and during the run. Lyapunov functions, control barrier functions, reachability analysis, UPPAAL, PRISM or Z3 follow depending on the model. [Safe-Control-Gym](https://arxiv.org/abs/2109.06325) offers ideas for comparison. A finite test without failures does not replace a proof for all reachable states.

## Metrics

For constant $\Delta t$ one has $IAE=\sum |e_k|\Delta t$, $ISE=\sum e_k^2\Delta t$, $ITAE=\sum t_k|e_k|\Delta t$ and $J_u=\sum u_k^2\Delta t$. $J_u$ is control effort and no physical energy without a power model. Reports also give rise time from 10 to 90 percent, overshoot, steady-state error and lasting settling within a band fixed in advance. A run that never reaches the band is marked as not settled. A Pareto diagram of control quality, compute time and effort follows only after limit violations are listed separately. Python and C++ use the same reference vectors with tolerances chosen by scale. p99, maximum and deadline miss rate are measured, and the observed maximum is no proven worst-case execution time.

The CPU reference is [pi_loop.py](../../examples/pi_loop.py).
