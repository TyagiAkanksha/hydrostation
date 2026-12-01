# HydroStation

Smart hydration tracking | Embedded IoT | Local-first design

Place a bottle on a smart coaster, drink normally, and see a useful estimate of daily water intake — without requiring a phone or an internet connection.

> **Status: pre-hardware.** This repository currently contains the specification, the project scaffold, and host-side Python tooling. No firmware has been built, no board has been inspected, and no sensor reading has been taken. Nothing here has been verified on a device.

> **Estimated intake, not measurement.** HydroStation infers consumption from the change in a bottle's weight. A scale cannot verify that removed water was swallowed, so every figure the device reports is an *estimate*. HydroStation is not a medical device and does not give hydration advice.

## What it is

A desktop hydration tracker built from a Hosyond 3.5-inch ESP32-S3 touchscreen, a load cell, and a load-cell amplifier (likely HX711 — **unverified**, pending physical inspection). When you lift the bottle, drink, and put it back, the station compares the stable weight before and after, proposes a drinking event, logs it, and shows progress toward a configurable daily goal (default 3,000 mL).

The device is **local-first**: tracking, touch controls, calibration, reminders, and history all work offline. Wi-Fi, cloud sync, and a companion mobile PWA are later additions and explicitly not launch blockers.

Full requirements are in [`HydroStation_PRD.md`](HydroStation_PRD.md) (version 1.0, status *Proposed*). The original Word export is at [`docs/HydroStation_PRD.pdf`](docs/HydroStation_PRD.pdf).

## Repository layout

```
firmware/   ESP32-S3 PlatformIO project (empty — Phase 1)
hardware/   wiring, photos, mechanical design, BOM (empty — Phase 0)
docs/       compatibility notes, setup, decisions, test reports
tools/      host-side Python: trace simulation, calibration analysis, event-logic tests
web/        companion PWA (empty — P1, not an MVP dependency)
```

`tools/` is a host-side addition to the layout in PRD section 15. It exists because the event-processing logic must be testable from recorded or simulated sensor traces, with no device attached (PRD section 11).

## Host-side tooling: quickstart

Requires [uv](https://docs.astral.sh/uv/). The pinned Python version is in `.python-version`.

```bash
uv sync --extra dev     # create .venv and install dev dependencies
uv run pytest           # run the test suite
uv run ruff check .     # lint
uv run ruff format .    # format
```

CI runs lint, format check, and tests on every pull request to `main`. It does **not** build firmware or validate hardware — those require a physical device and manual sign-off.

## Hardware

The components have been delivered, but model suffixes and electrical characteristics have **not** been confirmed by inspection. See PRD section 5 for the full list and what still needs validating.

**Do not assign GPIO pins yet.** The touchscreen may belong to the LCDwiki ES3C35P family — that is a guess from vendor documentation, not an identification of the purchased unit. The board's touch/audio I²C lines are not interchangeable with the HX711's two-wire DOUT/PD_SCK interface. Pin maps must come from the silkscreen and exposed GPIOs of the actual board.

USB power only. Battery work is deferred and would need a separate electrical and thermal safety review.

## Roadmap

| Phase | Work | Exit gate |
| --- | --- | --- |
| 0. Discovery | Board identification, pinout review, tooling, docs | `docs/hardware-compatibility.md`, risk log, wiring proposal |
| 1. Bring-up | Serial, display, touch, HX711, calibration | Evidence of screen + touch + grams |
| 2. Detection | Filtering, state machine, simulated and physical traces | Test report with error and classification results |
| 3. Local product | Screens, manual edits, storage, rollover, reminders | Offline prototype meeting all P0 requirements |
| 4–5. Connectivity & companion (P1) | Wi-Fi, time sync, optional sync, PWA | Failure/retry and access-control tests |
| 6. Polish (P2) | Enclosure, docs, open-source release | Reproducible build, BOM, demo |

Gates depend on evidence, not dates. Phases 4 and 5 do not start before phases 1–3 are trustworthy.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). The short version: claims about hardware need evidence from a real device, and assumptions must be labeled *unverified*, *vendor-documented*, or *physically tested*.

Agent-specific instructions are in [`CLAUDE.md`](CLAUDE.md).

## License

Not yet chosen. PRD section 15 anticipates a `LICENSE` file for the eventual open-source release; until one is added, no license is granted.
