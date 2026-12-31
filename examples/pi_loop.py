from math import exp, isfinite, isclose

def test_loop(kp=1.5, ki=0.8, dt=0.1, tau=2.0, steps=200):
    if not all(map(isfinite, (kp, ki, dt, tau))) or min(dt, tau) <= 0 or steps < 1:
        raise ValueError("config")
    x = integ = iae = effort = 0.0
    a = exp(-dt / tau)
    for k in range(steps):
        e = 1.0 - x
        raw = kp * e + integ
        u = max(0.0, min(1.2, raw))
        if raw == u or (raw - u) * ki * e < 0:
            integ += dt * ki * e
        iae += abs(e) * dt
        effort += u * u * dt
        x = a * x + (1 - a) * u
    return x, iae, effort

assert isclose(test_loop(kp=0, ki=0)[1], 20)
assert isclose(test_loop(steps=1)[0], 1.2 * (1 - exp(-0.05)))
assert abs(test_loop()[0] - 1) < 0.01
assert test_loop()[1] < test_loop(kp=0, ki=0)[1]
