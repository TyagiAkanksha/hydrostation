# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository state

Scaffold and specification only. **No firmware exists yet** — `firmware/` is empty, no board has been inspected, and no sensor reading has been taken. The only working code is host-side Python tooling in `tools/`.

## Commands

Host-side tooling uses [uv](https://docs.astral.sh/uv/); Python is pinned in `.python-version`.

```bash
uv sync --extra dev                              # create .venv, install dev deps
uv run pytest                                    # all tests
uv run pytest tools/tests/test_units.py::test_version_is_exposed   # single test
uv run ruff check .                              # lint
uv run ruff format .                             # format
```

CI (`.github/workflows/ci.yml`) runs lint, format check, and pytest on pull requests to `main`. It deliberately does **not** build firmware or assert anything about hardware — those need a physical device and manual sign-off.

There are no firmware build commands yet. Do not invent them; document the real ones here when the PlatformIO project lands.

## Reading the PRD

`HydroStation_PRD.md` is the authoritative specification — version 1.0, dated 2026-11-29, status **Proposed**. It is the source for requirements (FR-01…FR-20), goals (G-01…G-06), the verification plan, and the decision log (D-001…D-006).

It was reconstructed into real Markdown on 2026-11-30 from the original Word file, which had a `.md` extension and was unreadable to text tooling. `docs/HydroStation_PRD.pdf` is the original export and the fidelity reference; its embedded fonts are subset-encoded, so text extraction from it is garbled — read the Markdown instead.

## What HydroStation is

A local-first desktop hydration tracker: a Hosyond 3.5-inch ESP32-S3 touchscreen plus a load cell and amplifier (likely HX711, unconfirmed) under a bottle coaster. It infers water consumed from weight deltas across lift-and-return cycles, stores an event log, and shows progress toward a daily goal (default 3,000 mL, editable).

The product is **offline-capable by design**. Wi-Fi, Supabase sync, and a companion PWA are P1 — explicitly not launch blockers (D-001).

## Core domain model

The measurement logic is the heart of the product. Event recognition runs as a state machine (PRD §8.1):

```
NO_BOTTLE → STABILIZING → BOTTLE_PRESENT → BOTTLE_LIFTED → MEASURING_RETURN
          → {DRINK, REFILL, UNKNOWN} → BOTTLE_PRESENT
```

`ERROR` is entered on invalid sensor input or calibration. Rules that must hold anywhere this logic is implemented or refactored:

- A **negative** stable delta across a valid lift/return proposes a drink event (~1 g ≈ 1 mL, always labeled an estimate).
- A **positive** delta is a refill. It logs 0 mL intake and re-baselines — it never subtracts from the daily total.
- Boot or restart from a lifted/ambiguous state resolves to `UNKNOWN`. Never infer intake from a missing prior baseline.
- Events carry a unique ID and are counted exactly once. Corrections create a **linked** event; they never rewrite an aggregate in place.
- Implausible, abrupt, or unpaired changes are flagged `review`, not silently counted.
- Today's total is always **derived** from the persisted event log, so it reconstructs after a reboot.

Starting thresholds are engineering hypotheses to be calibrated from physical tests, not constants to harden: stability window ~1–3 s, consumption floor ~20–30 mL, event timeout ~2 min.

The event record schema is in PRD §10.1. Its invariants (event identity, recoverable totals, provenance, calibration metadata, idempotence) matter more than the exact field names.

## Hard constraints

**Never assign GPIO pins until the physical board is identified.** The Hosyond unit *may* be an LCDwiki ES3C35P-family board (320×480, ST77922) — this is a vendor-documentation guess, not an inspection. The board's touch/audio I²C lines are not interchangeable with the HX711's DOUT/PD_SCK two-wire interface. Pin maps must come from the silkscreen and exposed GPIOs of the actual unit.

**Never claim hardware success without device output.** A clean compile, a passing simulation, or a plausible wiring diagram is not evidence of flash, calibration, or sensor success. Label every hardware statement as one of: *unverified*, *vendor-documented*, or *physically tested*. Report failures rather than marking a metric achieved (PRD §3 measurement policy, §13 release rule).

**Require explicit approval before** flashing over factory firmware, or pushing to the `origin` remote.

**Product language:** always "estimated intake." The device cannot verify that removed water was swallowed, and must not assert physiological measurement or offer hydration advice.

**Respect phase gating.** Do not build phase 4 (connectivity) or 5 (companion PWA) before phases 1–3 are trustworthy. The first milestone is verified display + touch + calibrated weight readings — then stop for physical acceptance testing before implementing auto-consumption logic.

USB power only for MVP (D-003); any battery work needs a separate electrical and thermal review. Never commit Wi-Fi credentials or API keys.

## Layout

Per PRD §15, plus `tools/` for host-side Python. `firmware/`, `hardware/`, and `web/` are scaffolded but empty.

```
firmware/   # ESP32-S3 PlatformIO project: platformio.ini, include/, src/ (drivers, sensors, hydration, ui, storage), test/
hardware/   # wiring, photos, mechanical design, BOM
docs/       # compatibility, setup, decisions, testing
tools/      # host-side Python: hydrostation_tools/ package, tests/
web/        # P1 companion PWA
```

## Language choice

The user prefers Python where appropriate. The PRD specifies a PlatformIO project for the ESP32-S3, which is C++/LVGL territory — so Python's place here is the host side: the simulated-trace test harness, calibration analysis, and trace tooling, all in `tools/`.

Keep the event-processing logic **pure** and free of hardware dependencies, so it can be exercised without a device (PRD §11, testability). Hardware access belongs behind a thin boundary in `firmware/`.

`tools/hydrostation_tools/` currently holds only the documented g→mL conversion and its estimate caveat. The event state machine is **not** implemented — that is Phase 2, gated behind physical acceptance testing of display, touch, and calibrated weight.

## Working agreement

Inspect before changing. Keep this file current as facts get verified — especially replacing hardware guesses with physically tested findings, and adding real build/test commands once they exist.
