<!-- BEGIN GENERATED:road — generated from data/roads.json by scripts/render.py; edit outside these markers -->
# Microarchitecture Engineer roadmap

> Six phases, from learning digital logic fundamentals to owning a microarchitecture block.

**Category:** [Engineering & Trades](../README.md#engineering--trades) · **Phases:** 6 · **Full roadmap:** [roadmates.co/roadmaps/microarchitecture-engineer](https://roadmates.co/roadmaps/microarchitecture-engineer?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

## Phases

| # | Phase | Typical time | Done when |
|---:|---|---|---|
| 1 | [Learning Digital Logic Fundamentals](https://roadmates.co/roadmaps/microarchitecture-engineer/learning-digital-logic-fundamentals?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 6–12 months | A repo with a working single-cycle RISC-V CPU in Verilog passing basic instruction tests. |
| 2 | [Building Pipelined Processor Designs](https://roadmates.co/roadmaps/microarchitecture-engineer/building-pipelined-processor-designs?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 4–8 months | A GitHub repo of a pipelined RISC-V core with caches running benchmarks on FPGA or in simulation. |
| 3 | [Modeling Performance in Simulators](https://roadmates.co/roadmaps/microarchitecture-engineer/modeling-performance-in-simulators?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 4–6 months | A written report or repo comparing a custom predictor or prefetcher against baselines in ChampSim or gem5. |
| 4 | [Doing Research or Internships](https://roadmates.co/roadmaps/microarchitecture-engineer/doing-research-or-internships?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 1–2 years | A completed internship offer letter, or a published workshop/conference paper on microarchitecture. |
| 5 | [Interviewing for Architecture Roles](https://roadmates.co/roadmaps/microarchitecture-engineer/interviewing-for-architecture-roles?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 2–4 months | A signed offer letter for a microarchitecture or performance architect position. |
| 6 | [Owning a Microarchitecture Block](https://roadmates.co/roadmaps/microarchitecture-engineer/owning-a-microarchitecture-block?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 2–4 years | An internal design spec you authored for a block shipped in a taped-out chip. |

## Phase by phase

### 1. Learning Digital Logic Fundamentals

Working through digital design and computer organization coursework: boolean logic, sequential circuits, assembly, and a basic single-cycle CPU. By the end, the person can explain the datapath and control of a simple processor and write working Verilog or SystemVerilog modules.

**Typical time:** 6–12 months · **Done when:** A repo with a working single-cycle RISC-V CPU in Verilog passing basic instruction tests.

**Resources:**

- [Onur Mutlu Lectures (YouTube)](https://www.youtube.com/onurmutlulectures) (Video)
- [Digital Design and Computer Architecture, RISC-V Edition (Harris & Harris)](https://shop.elsevier.com/books/digital-design-and-computer-architecture-risc-v-edition/harris/978-0-12-820064-3) (Book)
- [MIT OCW 6.004 Computation Structures (Spring 2017)](https://ocw.mit.edu/courses/6-004-computation-structures-spring-2017/) (Course)

[This phase on Road Mates →](https://roadmates.co/roadmaps/microarchitecture-engineer/learning-digital-logic-fundamentals?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 2. Building Pipelined Processor Designs

Designing and debugging a 5-stage pipelined core with hazard detection, forwarding, branch prediction, and caches, while studying Hennessy & Patterson. Produces a core that boots small programs in simulation or on an FPGA.

**Typical time:** 4–8 months · **Done when:** A GitHub repo of a pipelined RISC-V core with caches running benchmarks on FPGA or in simulation.

**Resources:**

- [Verilator (open-source Verilog simulator)](https://www.veripool.org/verilator/) (Tool)
- [SAFARI Research Group (ETH Zürich) YouTube channels and course materials](https://safari.ethz.ch/youtube-channels/) (Course)
- [Onur Mutlu Lectures: Computer Architecture courses (YouTube)](https://www.youtube.com/onurmutlulectures) (Video)
- [Computer Architecture: A Quantitative Approach, 6th Edition (Hennessy & Patterson)](https://www.inspectioncopy.elsevier.com/book/details/9780128119051) (Book)

[This phase on Road Mates →](https://roadmates.co/roadmaps/microarchitecture-engineer/building-pipelined-processor-designs?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 3. Modeling Performance in Simulators

Shifting from RTL to performance modeling: using gem5, ChampSim, or similar to evaluate out-of-order cores, prefetchers, and branch predictors against SPEC-like workloads. Produces quantitative studies showing IPC and miss-rate tradeoffs from design changes.

**Typical time:** 4–6 months · **Done when:** A written report or repo comparing a custom predictor or prefetcher against baselines in ChampSim or gem5.

**Resources:**

- [gem5 Official Source Repository](https://github.com/gem5/gem5) (Tool)
- [Learning gem5 Tutorial](https://www.gem5.org/documentation/learning_gem5/introduction/) (Course)
- [gem5 Documentation](https://www.gem5.org/documentation/) (Doc)

[This phase on Road Mates →](https://roadmates.co/roadmaps/microarchitecture-engineer/modeling-performance-in-simulators?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 4. Doing Research or Internships

Working on a real architecture team or research group, typically via an industry internship or graduate program, contributing to performance models, RTL, or verification of a production or research core. Proves the ability to work within a large existing codebase and methodology.

**Typical time:** 1–2 years · **Done when:** A completed internship offer letter, or a published workshop/conference paper on microarchitecture.

**Resources:**

- [gem5 Official Source Repository (contribute to performance models)](https://github.com/gem5/gem5) (Tool)
- [ACM SIGARCH Computer Architecture Today Blog](https://www.sigarch.org/blog/) (Article)
- [Real World Technologies Forums](https://www.realworldtech.com/forum/) (Community)

[This phase on Road Mates →](https://roadmates.co/roadmaps/microarchitecture-engineer/doing-research-or-internships?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 5. Interviewing for Architecture Roles

Preparing for and passing interviews covering pipeline hazards, out-of-order execution, cache coherence, memory consistency, and RTL/C++ coding, while presenting past projects. Ends with a full-time offer on a CPU, GPU, or accelerator microarchitecture team.

**Typical time:** 2–4 months · **Done when:** A signed offer letter for a microarchitecture or performance architect position.

**Resources:**

- [Real World Technologies Forums](https://www.realworldtech.com/forum/) (Community)
- [A Primer on Memory Consistency and Cache Coherence, 2nd Edition](https://link.springer.com/book/10.1007/978-3-031-01764-3) (Book)
- [Onur Mutlu Lectures (YouTube): review of OoO, caches, and memory](https://www.youtube.com/onurmutlulectures) (Video)

[This phase on Road Mates →](https://roadmates.co/roadmaps/microarchitecture-engineer/interviewing-for-architecture-roles?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 6. Owning a Microarchitecture Block

Taking ownership of a unit such as the load-store unit, branch predictor, or L2 cache: writing specs, proposing features backed by performance data, and working with RTL, verification, and physical design to close timing and correctness. Proves independent delivery of a block into a taped-out product.

**Typical time:** 2–4 years · **Done when:** An internal design spec you authored for a block shipped in a taped-out chip.

**Resources:**

- [Chips and Cheese (microarchitecture deep dives)](https://chipsandcheese.com/about) (Article)
- [RISC-V Ratified Specifications Library](https://docs.riscv.org/reference/home/index.html) (Doc)
- [Chips and Cheese (YouTube)](https://www.youtube.com/@chipsandcheesecc) (Video)
- [Real World Technologies Forums](https://www.realworldtech.com/forum/) (Community)

[This phase on Road Mates →](https://roadmates.co/roadmaps/microarchitecture-engineer/owning-a-microarchitecture-block?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

## Go deeper on Road Mates

- **[The full Microarchitecture Engineer roadmap](https://roadmates.co/roadmaps/microarchitecture-engineer?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)**: every phase, what you do in it, and its resources. Join the road free and walk it with a coach.
- **[How to become a Microarchitecture Engineer](https://roadmates.co/roadmaps/microarchitecture-engineer/how-to-become?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)**: the full guide.

## Put this roadmap on your site

<details>
<summary>Embed (an iframe that stays up to date)</summary>

```html
<iframe src="https://roadmates.co/roadmaps/microarchitecture-engineer/embed" title="Microarchitecture Engineer roadmap — Road Mates" width="100%" height="560" style="border:0;border-radius:16px;max-width:720px" loading="lazy"></iframe>
<p><a href="https://roadmates.co/roadmaps/microarchitecture-engineer">Microarchitecture Engineer roadmap</a> by <a href="https://roadmates.co">Road Mates</a></p>
```

</details>

<details>
<summary>Link card (no iframe, for Medium, Substack and site builders that strip iframes)</summary>

```html
<a href="https://roadmates.co/roadmaps/microarchitecture-engineer" style="display:block;max-width:560px;padding:18px 20px;border:1px solid #332c26;border-radius:14px;background:#0d0b09;color:#ece7df;text-decoration:none;font:15px/1.45 system-ui,sans-serif"><span style="display:block;font:600 11px/1 ui-monospace,monospace;letter-spacing:.18em;text-transform:uppercase;color:#e8552d">Career roadmap · 6 phases</span><strong style="display:block;font-size:19px;margin:8px 0 4px">How to become a Microarchitecture Engineer</strong><span style="display:block;color:#9c9082">Learning Digital Logic Fundamentals → … → Owning a Microarchitecture Block</span><span style="display:block;margin-top:10px;color:#d9b978">See the full roadmap on Road Mates →</span></a>
```

</details>
<!-- END GENERATED:road -->

## Sticking points

<!-- Where do people get stuck on this road, and what got them past it? Add one line under this heading:
- **Phase 1, Learning Digital Logic Fundamentals:** what blocked you. What got you past it.
Keep it to your own experience, one or two sentences. See CONTRIBUTING.md. -->

_None yet. Stuck somewhere on this road, or got past a wall? [Add it](../CONTRIBUTING.md#add-a-sticking-point) or [suggest it in an issue](https://github.com/road-mates/open-career-roadmaps/issues/new?template=sticking-point.yml&road=microarchitecture-engineer)._

<!-- BEGIN GENERATED:footer — generated from data/roads.json by scripts/render.py; edit outside these markers -->
---

<sub>Phases and resources are exported weekly from [Road Mates](https://roadmates.co); fix a phase by [opening an issue](https://github.com/road-mates/open-career-roadmaps/issues/new?template=fix-phase.yml&road=microarchitecture-engineer). Content is [CC BY 4.0](../LICENSE): [credit Road Mates](../ATTRIBUTION.md) with a link to [roadmates.co/roadmaps/microarchitecture-engineer](https://roadmates.co/roadmaps/microarchitecture-engineer).</sub>
<!-- END GENERATED:footer -->
