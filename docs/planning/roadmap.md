# Roadmap

## The first four pull requests

The guide plans four first pull requests. The second one needs the numerical core, so CTRL-01-02 to CTRL-01-05 come in between.

| Pull request | Scope in the guide | Checked result in the guide | Features |
|---|---|---|---|
| 1 | CPU example and artificial boundary cases as pytest tests | Reproducible from a fresh checkout without network | CTRL-01-01 |
| 2 | First loader, data manifest and reference strategy `pi_antiwindup` | Groups and time availability checked, no access to reference labels | CTRL-02-01 |
| 3 | Strategy `constrained_mpc` and paired evaluation | Result with `integral_absolute_error`, failures, run time and limits | CTRL-02-04, CTRL-02-05 |
| 4 | E01 import or export and external contract tests | Other repositories consume the example without knowing the working directory | CTRL-06-01 |

## Order of work

1. **Foundation.** CTRL-01-01, CTRL-07-01, then CTRL-01-02, CTRL-01-04, CTRL-01-05 and CTRL-01-06.
2. **First comparison.** CTRL-02-01, CTRL-02-04 and CTRL-02-05.
3. **Exchange.** CTRL-06-01, then CTRL-06-02.
4. **Depth.** The features with priority p1 in CTRL-02 to CTRL-05 and CTRL-07.
5. **Extension.** The features with priority p2. Ideas with priority p3 need a separate decision first.

The priorities were assigned when the backlog was derived from the guide. The guide itself sets no priorities.
