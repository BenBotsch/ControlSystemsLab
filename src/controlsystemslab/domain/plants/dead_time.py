"""Dead time at the input of a linear plant."""

from math import floor, inf

import numpy as np

from controlsystemslab.domain.arrays import checked_array, checked_covariance
from controlsystemslab.domain.plants.linear import DiscreteLinearSystem, LinearSystem, discretise

# A dead time this close to a whole number of samples, as a share of one sample,
# counts as whole. Otherwise 0.3 / 0.1 would leave a remainder from rounding.
_WHOLE_SAMPLE = 1e-9


def with_dead_time(
    system: LinearSystem, *, dead_time: float, sample_time: float
) -> DiscreteLinearSystem:
    """Discretise a plant exactly whose action arrives after a dead time.

    The dead time may lie between two samples. The state is the state of the
    plant followed by the past actions, the latest first, so an initial state of
    zeros means that no action was on its way. The number of states grows with
    the dead time divided by the sample time.

    The feedthrough shows the delayed action just before the sample, as the
    simulation loop measures it. The action passed to `output` has no effect.

    Args:
        system: Plant without dead time.
        dead_time: Time between an action and its arrival. Zero gives the same
            result as `discretise`.
        sample_time: Time that one step covers.

    Raises:
        ValueError: If the dead time is negative or not finite or the sample time
            is not positive and finite.
    """
    if not 0 <= dead_time < inf:
        raise ValueError(f"dead_time must be finite and not negative, got {dead_time}")
    whole = discretise(system, sample_time)
    if dead_time == 0:
        return whole

    ratio = dead_time / sample_time
    samples = floor(ratio + _WHOLE_SAMPLE)
    remainder = ratio - samples
    if remainder > _WHOLE_SAMPLE:
        # The older action still acts for the first part of the sample.
        first = discretise(system, remainder * sample_time)
        second = discretise(system, (1 - remainder) * sample_time)
        older, newer = second.a @ first.b, second.b
    else:
        older, newer = np.zeros_like(whole.b), whole.b

    # Column block j of `drive` belongs to the action j samples ago.
    states, inputs = system.state_size, system.input_size
    buffer = (samples + 1) * inputs
    size = states + buffer
    drive = np.zeros((size, inputs + buffer))
    drive[:states, samples * inputs : (samples + 1) * inputs] = newer
    drive[:states, (samples + 1) * inputs :] = older
    drive[states:, :buffer] = np.eye(buffer)

    a = np.zeros((size, size))
    a[:states, :states] = whole.a
    a[:, states:] = drive[:, inputs:]
    outputs = len(system.c)
    c = np.zeros((outputs, size))
    c[:, :states] = system.c
    c[:, size - inputs :] = system.d
    process_noise = np.zeros((size, size))
    process_noise[:states, :states] = whole.process_noise
    return DiscreteLinearSystem(
        a=checked_array("a", a, (size, size)),
        b=checked_array("b", drive[:, :inputs], (size, inputs)),
        c=checked_array("c", c, (outputs, size)),
        d=checked_array("d", np.zeros((outputs, inputs)), (outputs, inputs)),
        process_noise=checked_covariance("process_noise", process_noise, size),
        measurement_noise=system.measurement_noise,
        sample_time=sample_time,
    )
