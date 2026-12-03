<!-- BEGIN GENERATED:road — generated from data/roads.json by scripts/render.py; edit outside these markers -->
# Embedded Systems Engineer roadmap

> Six phases, from learning C and electronics to owning system-level design.

**Category:** [Engineering & Trades](../README.md#engineering--trades) · **Phases:** 6 · **Full roadmap:** [roadmates.co/roadmaps/embedded-systems-engineer](https://roadmates.co/roadmaps/embedded-systems-engineer?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

## Phases

| # | Phase | Typical time | Done when |
|---:|---|---|---|
| 1 | [Learning C and Electronics](https://roadmates.co/roadmaps/embedded-systems-engineer/learning-c-and-electronics?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 2–3 months | A GitHub repo of C exercises including bitwise operations and a hand-drawn or simulated circuit analysis. |
| 2 | [Blinking LEDs on Microcontrollers](https://roadmates.co/roadmaps/embedded-systems-engineer/blinking-leds-on-microcontrollers?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 2–4 months | A repo of bare-metal firmware examples with a video of a board reading a sensor over I2C or SPI. |
| 3 | [Building Complete Device Projects](https://roadmates.co/roadmaps/embedded-systems-engineer/building-complete-device-projects?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 3–6 months | A portfolio page showing a custom PCB device with schematics, firmware repo, and a demo video. |
| 4 | [Landing First Embedded Role](https://roadmates.co/roadmaps/embedded-systems-engineer/landing-first-embedded-role?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 1–4 months | A signed offer letter for an embedded, firmware, or hardware-software engineering role. |
| 5 | [Shipping Production Firmware](https://roadmates.co/roadmaps/embedded-systems-engineer/shipping-production-firmware?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 1–2 years | A release note or internal record crediting you as owner of a shipped firmware feature or board bring-up. |
| 6 | [Owning System-level Design](https://roadmates.co/roadmaps/embedded-systems-engineer/owning-system-level-design?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps) | 2–4 years | An architecture document or design review you authored for a product that reached production. |

## Phase by phase

### 1. Learning C and Electronics

Working through C programming (pointers, bit manipulation, memory layout) alongside basic circuit theory: voltage, current, resistors, transistors, and reading datasheets. By the end, the person can write non-trivial C programs and explain how a simple circuit behaves.

**Typical time:** 2–3 months · **Done when:** A GitHub repo of C exercises including bitwise operations and a hand-drawn or simulated circuit analysis.

**Resources:**

- [Harvard CS50: Introduction to Computer Science](https://pll.harvard.edu/course/cs50-introduction-computer-science) (Course)
- [Modern C by Jens Gustedt (free edition)](https://gustedt.gitlabpages.inria.fr/modern-c/) (Book)
- [All About Circuits Textbook](https://www.allaboutcircuits.com/textbook/) (Doc)

[This phase on Road Mates →](https://roadmates.co/roadmaps/embedded-systems-engineer/learning-c-and-electronics?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 2. Blinking LEDs on Microcontrollers

Programming a dev board (e.g. STM32, AVR, or RP2040) directly with registers and vendor HALs: GPIO, timers, interrupts, UART, I2C, and SPI to talk to real sensors. They produce small working firmware programs and learn to debug with a multimeter, logic analyzer, and debugger.

**Typical time:** 2–4 months · **Done when:** A repo of bare-metal firmware examples with a video of a board reading a sensor over I2C or SPI.

**Resources:**

- [Quantum Leaps YouTube channel](https://www.youtube.com/channel/UCMGXFEew8I6gzjg3tWen4Gw) (Video)
- [Valvano: Embedded Systems - Shape The World (free e-book)](https://users.ece.utexas.edu/~valvano/Volume1/E-Book/C1_EmbeddedSystemsShapeTheWorld.htm) (Course)
- [Modern Embedded Systems Programming Video Course (Miro Samek)](https://www.state-machine.com/video-course) (Course)

[This phase on Road Mates →](https://roadmates.co/roadmaps/embedded-systems-engineer/blinking-leds-on-microcontrollers?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 3. Building Complete Device Projects

Designing and finishing end-to-end projects that combine firmware, an RTOS such as FreeRTOS or Zephyr, power management, and a custom PCB designed in KiCad. The output is one or two polished devices with documented architecture, schematics, and code.

**Typical time:** 3–6 months · **Done when:** A portfolio page showing a custom PCB device with schematics, firmware repo, and a demo video.

**Resources:**

- [KiCad Downloads](https://downloads.kicad.org/kicad/windows/explore/stable) (Tool)
- [FreeRTOS](https://www.freertos.org/) (Doc)
- [Zephyr Project Documentation](https://docs.zephyrproject.org/latest/index.html) (Doc)
- [Phil's Lab](https://www.youtube.com/@PhilsLab) (Video)

[This phase on Road Mates →](https://roadmates.co/roadmaps/embedded-systems-engineer/building-complete-device-projects?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 4. Landing First Embedded Role

Preparing for and running a job search: studying common interview topics (volatile, interrupts, memory-mapped I/O, concurrency, communication protocols), tailoring a resume around projects, and applying to firmware, IoT, automotive, or hardware companies. Ends with a signed offer for an embedded or firmware position.

**Typical time:** 1–4 months · **Done when:** A signed offer letter for an embedded, firmware, or hardware-software engineering role.

**Resources:**

- [Embedded.fm Podcast](https://embedded.fm/) (Podcast)
- [Modern Embedded Systems Programming Video Course (Miro Samek)](https://www.state-machine.com/video-course) (Course)

[This phase on Road Mates →](https://roadmates.co/roadmaps/embedded-systems-engineer/landing-first-embedded-role?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 5. Shipping Production Firmware

Writing, testing, and debugging firmware that goes into real products under constraints like code review, coding standards (e.g. MISRA C), unit and hardware-in-the-loop testing, and bring-up of new boards. By the end, they own a firmware module or feature that has shipped to customers.

**Typical time:** 1–2 years · **Done when:** A release note or internal record crediting you as owner of a shipped firmware feature or board bring-up.

**Resources:**

- [Mastering the FreeRTOS Real Time Kernel (FreeRTOS Book)](https://www.freertos.org/Documentation/02-Kernel/07-Books-and-manual/01-RTOS_book) (Book)
- [Embedded.fm Podcast](https://embedded.fm/) (Podcast)

[This phase on Road Mates →](https://roadmates.co/roadmaps/embedded-systems-engineer/shipping-production-firmware?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

### 6. Owning System-level Design

Making architecture decisions across hardware and software: selecting MCUs and components, defining driver and RTOS structure, handling OTA updates, security, and safety or certification requirements. They lead technical direction for a product and mentor other engineers.

**Typical time:** 2–4 years · **Done when:** An architecture document or design review you authored for a product that reached production.

**Resources:**

- [Embedded.fm Podcast](https://embedded.fm/) (Podcast)
- [Zephyr Project Documentation](https://docs.zephyrproject.org/latest/index.html) (Doc)

[This phase on Road Mates →](https://roadmates.co/roadmaps/embedded-systems-engineer/owning-system-level-design?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)

## Go deeper on Road Mates

- **[The full Embedded Systems Engineer roadmap](https://roadmates.co/roadmaps/embedded-systems-engineer?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)**: every phase, what you do in it, and its resources. Join the road free and walk it with a coach.
- **[How to become an Embedded Systems Engineer](https://roadmates.co/roadmaps/embedded-systems-engineer/how-to-become?utm_source=github&utm_medium=referral&utm_campaign=open-roadmaps)**: the full guide.

## Put this roadmap on your site

<details>
<summary>Embed (an iframe that stays up to date)</summary>

```html
<iframe src="https://roadmates.co/roadmaps/embedded-systems-engineer/embed" title="Embedded Systems Engineer roadmap — Road Mates" width="100%" height="560" style="border:0;border-radius:16px;max-width:720px" loading="lazy"></iframe>
<p><a href="https://roadmates.co/roadmaps/embedded-systems-engineer">Embedded Systems Engineer roadmap</a> by <a href="https://roadmates.co">Road Mates</a></p>
```

</details>

<details>
<summary>Link card (no iframe, for Medium, Substack and site builders that strip iframes)</summary>

```html
<a href="https://roadmates.co/roadmaps/embedded-systems-engineer" style="display:block;max-width:560px;padding:18px 20px;border:1px solid #332c26;border-radius:14px;background:#0d0b09;color:#ece7df;text-decoration:none;font:15px/1.45 system-ui,sans-serif"><span style="display:block;font:600 11px/1 ui-monospace,monospace;letter-spacing:.18em;text-transform:uppercase;color:#e8552d">Career roadmap · 6 phases</span><strong style="display:block;font-size:19px;margin:8px 0 4px">How to become an Embedded Systems Engineer</strong><span style="display:block;color:#9c9082">Learning C and Electronics → … → Owning System-level Design</span><span style="display:block;margin-top:10px;color:#d9b978">See the full roadmap on Road Mates →</span></a>
```

</details>
<!-- END GENERATED:road -->

## Sticking points

<!-- Where do people get stuck on this road, and what got them past it? Add one line under this heading:
- **Phase 1, Learning C and Electronics:** what blocked you. What got you past it.
Keep it to your own experience, one or two sentences. See CONTRIBUTING.md. -->

_None yet. Stuck somewhere on this road, or got past a wall? [Add it](../CONTRIBUTING.md#add-a-sticking-point) or [suggest it in an issue](https://github.com/road-mates/open-career-roadmaps/issues/new?template=sticking-point.yml&road=embedded-systems-engineer)._

<!-- BEGIN GENERATED:footer — generated from data/roads.json by scripts/render.py; edit outside these markers -->
---

<sub>Phases and resources are exported weekly from [Road Mates](https://roadmates.co); fix a phase by [opening an issue](https://github.com/road-mates/open-career-roadmaps/issues/new?template=fix-phase.yml&road=embedded-systems-engineer). Content is [CC BY 4.0](../LICENSE): [credit Road Mates](../ATTRIBUTION.md) with a link to [roadmates.co/roadmaps/embedded-systems-engineer](https://roadmates.co/roadmaps/embedded-systems-engineer).</sub>
<!-- END GENERATED:footer -->
