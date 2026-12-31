---
id: CTRL-07-13
title: "Single GPU profile"
epic: CTRL-07
status: planned
priority: p2
owner: unassigned
depends_on: [CTRL-02-05, RK-02-05]
created_at: 2026-12-31
updated_at: 2026-12-31
---

# CTRL-07-13 Single GPU profile

Epic [CTRL-07](../epics/CTRL-07-platform-and-delivery.md) Interfaces, delivery and operations

## Goal

Run research with neural models on one 8 GB card and report its limits.

## Scope

- PyTorch and a model cache, with llama.cpp or Ollama only when a study needs a language model
- Quadro RTX 4000 and RTX 3050 profiled one by one without planning shared memory
- Small batches, frozen encoders, LoRA or QLoRA and gradient accumulation first
- Cold start reported separately, fixed warm-up and GPU synchronisation before timing
- p50 and p95, throughput, peak RAM and VRAM, tokens, model size and cost per successful case

## Not in scope

A promise that a certain model variant runs on 8 GB.

## Acceptance

- [ ] An out-of-memory error appears in the result as a resource failure
- [ ] Performance is compared within one machine class only
- [ ] The CPU demo still runs without a GPU
- [ ] Compared runs use the same warm-up, parallelism and batch size

The [definition of done](../definition-of-done.md) applies as well.

## Tests

- `out_of_memory_recorded_as_failure`
- `comparison_uses_equal_settings`

## Expected artifacts

- `docs/architecture/security-and-operations.md`, `reports/`

## Depends on

- [CTRL-02-05](CTRL-02-05-paired-comparison-pilot.md) Paired pilot study of PI and MPC
- [RK-02-05](https://github.com/BenBotsch/ResearchKit/blob/develop/docs/planning/features/RK-02-05-resource-protocol.md) Resource and latency protocol (ResearchKit)

## Source

Chapter 6 profiles and hardware. See the [guide](../../source/ControlSystemsLab.md).

## History

- 2026-12-31: Added after a comparison of the guide with the backlog. No implementation and no measurement yet.
- 2026-12-31: Completed after a second comparison with the guide.
