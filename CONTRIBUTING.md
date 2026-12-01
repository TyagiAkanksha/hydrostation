# Contributing to HydroStation

HydroStation is a hardware project with a software surface. The unusual rules here are about **evidence** — most of what we would like to say about the hardware has not been verified yet, and the project's credibility depends on not blurring that line.

## The evidence standard

Every statement about hardware must carry one of three labels:

- **unverified** — an inference, a guess, or a plan. Most hardware claims in this repo are currently here.
- **vendor-documented** — stated in a datasheet, wiki, or product page, but not confirmed on our unit.
- **physically tested** — observed on the actual device, with serial output, a photograph, or a logged measurement to back it up.

Do not promote a claim to *physically tested* without an artifact in the repository. A clean compile is not evidence of flashing. A passing simulation is not evidence of calibration. A plausible wiring diagram is not evidence of a working sensor.

When a target is missed, record it as a documented limitation or a blocker. Do not present it as a pass (PRD sections 3 and 13).

## Hard rules

- **No GPIO pin assignments until the board is identified** from its silkscreen and physically exposed pins. The ES3C35P family resemblance is a vendor-documentation guess. The board's touch/audio I²C lines are not interchangeable with the HX711's DOUT/PD_SCK interface.
- **No flashing over factory firmware without explicit approval** from the project owner.
- **No credentials in the repository.** Wi-Fi passwords and API keys stay out of code, logs, and UI. `.gitignore` covers `secrets.h`, `secrets.ini`, and `.env*`.
- **USB power only.** Battery or charger work requires a separate electrical and thermal safety review.
- **Respect the phase gates.** Connectivity (phase 4) and the companion PWA (phase 5) do not begin before phases 1–3 are trustworthy.

## Product language

The device reports **estimated intake**. Never assert that it measures fluid actually consumed or absorbed, and never present output as health advice. The 3,000 mL default goal is an editable setting, not a recommendation.

## Development setup

Host-side tooling uses [uv](https://docs.astral.sh/uv/); the Python version is pinned in `.python-version`.

```bash
uv sync --extra dev
```

Before opening a pull request:

```bash
uv run ruff format .     # format
uv run ruff check .      # lint
uv run pytest            # test
```

CI runs lint, format check, and tests against `main`. It deliberately does not build firmware or assert anything about hardware.

To run a single test:

```bash
uv run pytest tools/tests/test_units.py::test_version_is_exposed
```

## Code organization

Keep the event-processing logic **pure** and free of hardware dependencies, so it can be exercised from recorded or simulated sensor traces without a device (PRD section 11). Hardware access belongs behind a thin boundary in `firmware/`; the decision logic should be portable and testable on a host.

## Branches, commits, and pull requests

- Branch from `main` as `feat/<slug>`, `fix/<slug>`, or `docs/<slug>`.
- Write commit subjects in the imperative mood, under ~72 characters, with a body explaining *why* when it is not obvious.
- Open a pull request into `main`. Describe what was verified and how — and say plainly what was not verified.
- CI must pass before merge.

## Documentation expectations

- Record hardware findings in `hardware/` and compatibility conclusions in `docs/`.
- Log significant technical decisions, so the reasoning survives.
- Keep `CLAUDE.md` current, especially replacing hardware guesses with tested findings and adding real commands as they come into existence.
- Changes to requirements belong in `HydroStation_PRD.md`, which is the authoritative specification.
