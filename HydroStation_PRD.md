# HydroStation — Product Requirements Document

Smart hydration tracking | Embedded IoT | Local-first design

**Version 1.0 • November 29, 2026 • PROPOSED**

A practical specification for building a trustworthy, touchscreen-based hydration tracker from the delivered ESP32-S3 and load-cell hardware.

> **Product promise:** Place a bottle on a smart coaster, drink normally, and see a useful estimate of daily water intake — without requiring a phone or an internet connection.

> **Note on this file:** reconstructed from the original `.docx` source on 2026-11-30 after the working-tree copy was lost before it was ever committed. Content is faithful to version 1.0; Word-specific formatting is not preserved. `docs/HydroStation_PRD.pdf` is the original export.

---

## 1. Executive summary

HydroStation is a desktop hydration tracker combining a Hosyond 3.5-inch ESP32-S3 touchscreen, a load-cell weighing platform, and a digital load-cell amplifier (likely HX711, pending inspection). It estimates water removed from a bottle when a user lifts it, drinks, and returns it; stores an event history; and displays progress toward a configurable daily goal.

The initial release is local-first: the physical device should work offline, including tracking, touchscreen controls, calibration, reminders, and local history. Cloud sync and a companion mobile web app are later enhancements, not dependencies of the core product. Because a scale cannot verify that removed water was swallowed, the UI and documentation must use **estimated intake** rather than asserting physiological measurement.

**MVP outcome:** A reproducible hardware-and-software prototype that can be assembled, calibrated, operated for a day, and demonstrated reliably. The first implementation milestone is verified display + touch + calibrated weight readings, not an entire cloud application.

---

## 2. Problem, audience, and value

### 2.1 Problem

Manual water tracking is easily forgotten. A simple bottle-scale reading alone cannot distinguish drinking, refill, bottle removal, or a bump. Most hobby prototypes also fail when Wi-Fi is unavailable or the device restarts. HydroStation should reduce logging friction while remaining understandable and correctable.

### 2.2 Target users

| User | Primary need | Context |
| --- | --- | --- |
| Primary: desk-based individual | Track a configurable daily water goal with minimal manual work | Reuses one bottle and one dedicated desk location |
| Secondary: maker/developer | Build, debug, modify, and contribute to an open-source IoT device | Has basic electronics tools and uses Git |
| Future: multi-device user | View progress on a phone while away from the station | Opts into network/cloud features |

### 2.3 Value proposition

- Automatically propose consumption events after bottle lift-and-return cycles.
- Explain uncertain readings instead of silently corrupting daily totals.
- Give an immediate, legible touchscreen view of goal progress and current sensor state.
- Preserve data during Wi-Fi outages and controlled restarts.
- Remain extensible for a later mobile dashboard, multiple bottle profiles, and other desktop modules.

---

## 3. Product goals and measurable success

| ID | Goal | Proposed MVP acceptance target |
| --- | --- | --- |
| G-01 | Accurate enough for everyday indicative tracking | After calibration, test 30 controlled pour/return events of 100–400 mL; report median absolute error and target ≤15 mL under stable bench conditions. This is a validation target, not a hardware guarantee. |
| G-02 | Reliable event detection | On a labeled 30-event scenario set (drinks, refills, absent bottle, bumps), target ≥90% correct event classification; ambiguous cases must be marked rather than auto-counted. |
| G-03 | Durable totals | No duplicated counted events after 10 deliberate reboot/recovery tests; totals reconstruct correctly from stored events. |
| G-04 | Usable without internet | Boot, weigh, log, view today's total, edit goal, and access calibration without Wi-Fi or any account. |
| G-05 | Comfortable touchscreen experience | Main status and total legible at arm's length; core actions reachable in no more than 3 taps from Home. |
| G-06 | Maintainable/open-source | Document exact hardware, versioned firmware, setup procedure, test cases, known limitations, and reproducible build steps. |

**Measurement policy:** Capture real test results and report failures; do not mark a metric achieved because firmware compiled or a simulator passed.

---

## 4. Scope and release boundaries

### 4.1 In scope for MVP (P0)

- Verified ESP32-S3 firmware build, serial debug output, display driver, and touch input.
- Safe wiring and calibration for an installed load cell and its amplifier.
- Single physical bottle profile with tare/empty weight and nominal capacity settings.
- Stable weight acquisition, bottle presence detection, lift/return tracking, refill identification, and confidence-based event handling.
- Local touchscreen home screen, history, manual correction, goal setting, calibration, and sensor diagnostics.
- Local persistence of settings, event history, and daily rollovers.
- User-configurable visual reminders during a selected waking window.
- Hardware setup documentation, test plan, and a reproducible public-ready repository.

### 4.2 Later scope (P1/P2)

**P1:** Wi-Fi setup, time synchronization, richer reminder pacing, optional audio when supported, optional Supabase sync, a responsive mobile PWA, and export of history.

**P2:** Multiple bottle profiles, battery operation, OTA updates with rollback, device pairing, advanced analytics, multi-user support, and optional broader productivity modules.

### 4.3 Out of scope for MVP

- Medical diagnosis, hydration prescriptions, or claims of measuring actual fluid absorption.
- Recognizing every bottle automatically without calibration.
- Fitness/health-platform integrations, wearable integrations, native mobile applications, subscriptions, or payment systems.
- Camera, microphone, generative AI, or Jetson Nano processing for the core hydration use case.
- Guaranteed sip-level precision under all table, motion, and bottle conditions.

---

## 5. Available hardware and engineering assumptions

The user's order screenshots show the core items as delivered. Precise model suffixes and electrical characteristics still require physical inspection.

| Component | Available / inferred | Validation required |
| --- | --- | --- |
| Hosyond ESP32-S3 3.5-inch touchscreen, accessories | Delivered | Check silkscreen/model, display controller, touch behavior, free pins, memory, audio, connector labels |
| Two digital load-cell weight-sensor kits | Delivered | Confirm full-bridge/half-bridge configuration, maximum load, wire colors, actual amplifier chip; likely HX711 |
| ELEGOO 400-point solderless breadboards | Delivered | None beyond physical condition |
| Jumper wires | Delivered | Confirm suitable connectors and secure connections |
| USB wall charger, USB-C cable | Delivered | Confirm stable 5 V supply and data-capable cable for programming |
| Soldering kit and cordless drill | Delivered | Use only after safe breadboard proof of concept |
| Rigid weighing platform, mounting hardware, bottle | Not fully confirmed | Verify suitable platform, single fixed bottle, mounting spacers, clear load path |
| Spare ESP32-S3 board(s), Jetson Nano | Previously mentioned | Spare ESP32-S3 can isolate sensor testing; Jetson is unnecessary for MVP |

**Reference board warning:** The Hosyond product may correspond to the LCDwiki ES3C35P board family. LCDwiki documents an ESP32-S3 board with a 320×480 ST77922 touchscreen. This is a likely match, not a confirmed identification of the purchased unit. The board's touch/audio I²C lines are not interchangeable with the HX711's DOUT and PD_SCK two-wire interface. **Never assign pins until the exact board and physically exposed GPIOs are confirmed.**

**Power policy:** Use USB power for MVP. Any battery/charger integration requires a separate electrical and thermal safety review.

---

## 6. Core user journeys

### UJ-01 — First-run setup and calibration

1. Power the device; show boot and sensor-check status.
2. Guide user to place the weighing platform on a stable surface.
3. Zero the sensor without the bottle; apply a known calibration reference mass.
4. Enter the bottle's empty weight and approximate capacity (or create an initial baseline).
5. Select goal (default 3,000 mL/day, configurable), local date/time behavior, and reminder window.
6. Confirm calibration and enter Home.

*Exception:* Missing sensor, unstable readings, or failed calibration produces a clear error and retry path; the UI must not show misleading intake.

### UJ-02 — Drink and return

1. Bottle is present with a stable baseline weight.
2. User removes bottle; device marks it as temporarily absent.
3. User returns bottle; device waits for stable readings.
4. A plausible negative delta is proposed as an estimated drinking event.
5. High-confidence events are counted once; questionable events require confirmation or correction.
6. Home total, last event, and history update.

### UJ-03 — Refill

A positive weight delta after bottle return is treated as a possible refill, not as negative consumption. The station records the event and updates the current-bottle baseline. Unexpected or mixed changes remain reviewable.

### UJ-04 — Correct or manually log

User can add a manual intake event, edit or reverse a mistaken event, and review previous changes. Corrections must be auditable through event records rather than silently rewriting an aggregate.

### UJ-05 — Offline use and recovery

The station can lose Wi-Fi, restart, or lose power. On reboot, it reconstructs today's total from persisted events; it does not infer a drinking event from a missing prior bottle state. Unresolved measurements are labeled for review.

---

## 7. Functional requirements

Priorities: P0 = MVP required; P1 = next iteration; P2 = optional future. Status: Proposed unless a requirement is later verified in the repository.

| ID | Priority | Requirement | Acceptance / observable behavior |
| --- | --- | --- | --- |
| FR-01 | P0 | Boot, display, touch and serial diagnostics | Display renders known UI, touch reports coordinates, firmware logs meaningful startup status. |
| FR-02 | P0 | Sensor input and calibration | Read raw values, tare, calibrate against known mass; calibration survives reboot. |
| FR-03 | P0 | Stable weight estimates | Filter noise; expose weight quality/stability and sensor disconnect states. |
| FR-04 | P0 | Single bottle profile | Store bottle label, empty/tare mass and optional nominal capacity. |
| FR-05 | P0 | Bottle lifecycle | Detect absent, return, stabilize, propose drinking/refill/unknown events. |
| FR-06 | P0 | Automatic consumption | Count only plausible, non-duplicate negative weight changes with state/confidence checks. |
| FR-07 | P0 | Refill handling | Positive delta never subtracts from intake; update reference baseline. |
| FR-08 | P0 | Manual edits | Add, confirm, dismiss or reverse a recorded event; show resulting total. |
| FR-09 | P0 | Daily goal | Goal is editable; default 3,000 mL; show percentage and remaining amount. |
| FR-10 | P0 | Local history | Show today's events and a short historical summary from persisted data. |
| FR-11 | P0 | Local storage | Event records, calibration and settings recover after restart without duplicates. |
| FR-12 | P0 | UI status/diagnostics | Show bottle-present/absent, sensor health, calibration state and last event. |
| FR-13 | P0 | Visual reminder | User can enable/disable reminders and choose a waking-time window. |
| FR-14 | P0 | Date rollover | Correctly group records by local calendar day; handle time-not-yet-synced state safely. |
| FR-15 | P0 | Safe recovery | Never auto-count a partial event after boot, disconnect, or sensor error. |
| FR-16 | P1 | Wi-Fi settings | Configure and reconnect to a 2.4 GHz network without exposing password in UI/logs. |
| FR-17 | P1 | Cloud sync | Optional event sync; idempotent uploads; no dependency on connection for local operation. |
| FR-18 | P1 | Mobile PWA | Read history and set preferences via authenticated user experience. |
| FR-19 | P1 | Adaptive reminders | Alert when behind a configured hydration pace, not on every arbitrary interval. |
| FR-20 | P2 | Additional profiles/modules | Support bottle switching or modular home-screen applications. |

---

## 8. Event recognition and measurement logic

### 8.1 Proposed state machine

```
NO_BOTTLE → STABILIZING → BOTTLE_PRESENT → BOTTLE_LIFTED → MEASURING_RETURN
          → {DRINK, REFILL, UNKNOWN} → BOTTLE_PRESENT
```

`ERROR` is entered when sensor input or calibration is invalid. A boot/restart from a lifted or ambiguous state resolves to `UNKNOWN` rather than counting intake automatically.

### 8.2 Processing rules

- Convert load-cell measurements to grams after calibration; maintain the raw sensor reading for troubleshooting.
- Detect stable weight only after a configurable window and noise threshold.
- Compare pre-lift and post-return stable weights for the same bottle profile.
- For water at typical room conditions, approximately 1 g ≈ 1 mL; label values as estimates.
- Small changes below a tunable threshold are ignored or shown as noise.
- Large negative changes, abrupt changes without a valid lift/return, implausible amounts, or inconsistent sequences are unknown/review-required, not silently counted.
- A positive change is a likely refill, but may also indicate a changed bottle or other object; confidence rules must reflect that.
- Keep event IDs unique and count an event exactly once. Reversal/correction creates a linked event, preserving history.
- Record uncertainty and calibration limitations in UI diagnostics and the README.

**Starting thresholds** (engineering hypotheses, not final specifications): stability window ~1–3 s; consumption detection floor ~20–30 mL; event timeout ~2 min. Calibrate these values from physical tests rather than hardcoding them as universal truths.

### 8.3 Example events

| Situation | Before → after | Expected handling |
| --- | --- | --- |
| Regular drink | 1,250 g → 1,000 g | Propose +250 mL intake |
| Refill | 600 g → 1,400 g | Log refill, add 0 mL intake |
| Bottle lifted, unchanged | 1,100 g → 1,100 g | No intake event |
| Table bumped | transient oscillations | Do not count; wait for stability |
| Bottle changed unexpectedly | 1,100 g → 400 g | Flag unknown/confirm, not silent auto-count |
| Device restarted while bottle absent | no trustworthy paired baseline | Do not infer intake; restore safe state |

---

## 9. UX and interface specifications

**Form factor:** 3.5-inch portrait touchscreen; target layout sized for a likely 320×480 display, subject to board verification. Use large controls, high-contrast numbers, and minimal nested menus.

| Screen | Required visible information and actions |
| --- | --- |
| Home | Estimated intake (mL/L), goal progress, remaining goal, bottle/sensor state, latest event, quick manual log |
| History | Today's event list; daily summary and recent days where storage allows |
| Calibration | Raw/stable grams, tare, known-weight calibration, success/failure explanation |
| Reminders | On/off, start/end times, user-selected frequency/pace behavior |
| Settings | Goal, bottle profile, time/timezone behavior, display, system diagnostics |
| Event review | Proposed amount, reason for uncertainty, confirm/correct/dismiss |

**Design constraints:** Avoid blocking dialogs for routine actions; keep calibration deliberate and clearly labeled; display an offline icon but do not penalize offline use. If the speaker shipped with this exact kit is usable, audio can be considered in P1 after safe driver verification.

---

## 10. Data and persistence

### 10.1 Local event record — conceptual schema

```json
{
  "event_id": "uuid-or-monotonic-id",
  "device_id": "local-device-id",
  "event_type": "drink|refill|manual_add|correction|unknown|calibration",
  "timestamp_utc": "optional-known-utc-time",
  "local_day": "YYYY-MM-DD",
  "time_quality": "synced|user_set|unknown",
  "bottle_profile_id": "default",
  "before_g": 1250,
  "after_g": 1000,
  "estimated_ml": 250,
  "confidence": "high|review",
  "source": "sensor|touchscreen|sync",
  "correction_of": null,
  "sync_state": "local|pending|synced"
}
```

Fields and representation may evolve; the invariants are event identity, recoverable totals, provenance, calibration metadata, and idempotence.

### 10.2 Persistence behavior

- Persist settings and calibration separately from history.
- Prefer append-only event storage with a bounded history and periodic safe compaction, accounting for limited flash endurance.
- Today's total is derivable from immutable/countable events; corrected events apply a deterministic adjustment.
- Use clear recovery behavior for incomplete writes, invalid storage, timezone changes and unsynchronized clocks.
- Cloud synchronization, if added, transmits only necessary data with user consent and does not block local recording.

---

## 11. Nonfunctional requirements

| Domain | Requirement |
| --- | --- |
| Electrical safety | Confirm board power domain, sensor logic level, GPIO direction and shared bus assignments before connection. No battery work in MVP. |
| Mechanical reliability | Stable flat base, proper load-cell cantilever mounting, no side-load, strain relief, splash separation from electronics. |
| Performance | Keep touch controls responsive during sampling and storage; avoid long blocking loops. |
| Stability | Device should run for a continuous 24-hour bench test; reset cause and sensor errors visible in logs. |
| Privacy/security | Offline by default; no cloud account needed; never commit Wi-Fi credentials or privileged API keys. |
| Accessibility | Large touch targets, readable contrast, numeric units, clear wording for uncertain measurements. |
| Maintainability | Pin mappings and board variants documented; modular firmware; version-pinned dependencies; deterministic logic tests. |
| Testability | Pure event-processing logic driven by recorded or simulated sensor traces; smoke tests require physical sign-off. |
| Transparency | Clearly distinguish demonstrated hardware results, simulated results, and planned features. |

---

## 12. Dependencies, risks, and mitigations

| Risk / dependency | Severity | Mitigation / decision gate |
| --- | --- | --- |
| Screen board differs from references | High | Photograph both sides, record silkscreen, inspect official schematic, verify driver with minimal test. |
| No safe free GPIO for HX711 | High | Map onboard peripherals and exposed pins; first test HX711 on spare ESP32-S3; evaluate separate sensor MCU only if needed. |
| Load-cell kit is not a typical 4-wire bridge | High | Identify sensor type and amplifier board; validate wiring before powering. |
| Improper mechanical mounting biases readings | High | Build rigid supported platform; use reference weights and multiple-position tests. |
| Spills/objects falsely counted as water intake | Medium | State machine, confidence rules, event review and correction. |
| Power cut or unsynced time causes bad history | High | Append-only log, recovery tests, time-quality states and conservative rollover handling. |
| Unexpected LVGL/display-driver incompatibility | Medium | Use known-working ES3C35P examples only after exact board verification; freeze versions. |
| Cloud scope delays first demonstration | Medium | Strict local-first MVP; postpone Supabase and PWA until hardware gates pass. |

---

## 13. Verification plan and release acceptance

### Stage A — Hardware bring-up

- [ ] Confirm hardware model, physical connectors, pin mapping and safe supply voltages.
- [ ] Build/flash a minimal known-good firmware; serial logs and display output are demonstrated.
- [ ] Verify touch coordinates and calibration; render a simple diagnostic screen.
- [ ] Connect amplifier on verified pins; show raw HX711 readings and grams after calibration.

### Stage B — Sensor and event correctness

- [ ] Repeat empty-scale and reference-mass readings; document drift and noise.
- [ ] Execute at least 30 labeled scenarios including drinks, refills, bumps and bottle removal.
- [ ] Report MAE/median absolute error and event-classification results against Section 3 goals.
- [ ] Test correction, undo, ambiguous event review and no-double-count behavior.

### Stage C — Persistence and offline experience

- [ ] Test 10 restarts across representative sensor/event states; no duplicate counted events.
- [ ] Demonstrate normal operation without Wi-Fi.
- [ ] Test daily rollover and unknown-time behavior.
- [ ] Verify all P0 screens, wake-window reminders and diagnostics.
- [ ] Run a 24-hour powered stability test with logged results.

**Release rule:** P0 is complete when its acceptance tests have evidence in the repository. Any missed target becomes a documented limitation or blocker; it is not presented as a pass.

---

## 14. Phased execution and deliverables

| Phase | Work | Exit gate / artifact |
| --- | --- | --- |
| 0. Discovery | Repo inspection, board identification, pinout review, tooling and documentation | `docs/hardware-compatibility.md`, risk log, verified wiring proposal |
| 1. Bring-up | Firmware project, serial, display, touch, HX711 sensor and calibration | Video/log evidence of screen + touch + grams |
| 2. Detection | Signal filtering, state machine, simulated traces and physical test scenarios | Test report with event outcomes and measurement error |
| 3. Local product | LVGL screens, manual edits, event storage, rollover, reminders | Offline usable prototype with completed P0 requirements |
| 4. Connectivity (P1) | Wi-Fi, time sync, optional cloud/event queue | Network failure/retry and idempotence tests |
| 5. Companion (P1) | Next.js mobile PWA, dashboards and user preferences | End-to-end sync demo and access-control review |
| 6. Polish (P2) | Enclosure, extras, documentation and open-source release | Reproducible build, BOM, photos and demo video |

**Sequencing:** Gates depend on evidence, not calendar promises. Do not build phase 4 or 5 before phase 1–3 functionality is trustworthy.

---

## 15. Repository and Claude Code handoff

Recommended repository layout:

```
hydrostation/
├── firmware/             # ESP32-S3 PlatformIO project
│   ├── platformio.ini
│   ├── include/
│   ├── src/              # drivers, sensors, hydration, ui, storage
│   └── test/
├── hardware/             # wiring, photos, mechanical design, BOM
├── docs/                 # compatibility, setup, decisions, testing
├── web/                  # P1 companion PWA; can remain empty in MVP
├── CLAUDE.md             # agent instructions and verified facts
├── README.md
└── LICENSE
```

Claude should inspect the repository before making changes, keep `CLAUDE.md` updated, and label assumptions and hardware observations as **unverified**, **vendor-documented**, or **physically tested**. It may create starter code and tests, but should not claim flash, calibration or sensor success without actual device output. Require approval before flashing over factory firmware or pushing to remote Git.

**First Claude Code task:** Identify the exact board revision and the load-cell amplifier; establish safe pins; create a minimal PlatformIO build; obtain serial output, a test touchscreen UI, and calibrated live mass readings. Then stop for physical acceptance testing before implementing auto-consumption logic.

---

## 16. Open questions and decision log

| Question | Current working assumption | Owner / when |
| --- | --- | --- |
| Exact touchscreen SKU and exposed safe GPIOs? | Likely LCDwiki ES3C35P family, unverified physical unit | Verify in Phase 0 |
| Exact load-cell/amplifier wiring and capacity? | Likely HX711 kit; unverified exact sensor | Verify before wiring |
| Is the enclosure/platform hardware already available? | May need mounting components | Confirm during mechanical build |
| What bottle will be used? | One fixed bottle; ~1 L suggested | Choose at first calibration |
| Are audio reminders essential? | No; visual reminders sufficient for MVP | Decide P1 |
| Preferred local timezone handling? | Configurable; use time-quality indicator | Design before persistence rollout |
| Will cloud sync be public or private? | Private single-user P1; explicit opt-in | Decide before backend work |

### Decision record

- **D-001:** Local-first MVP; Supabase and phone PWA are not launch blockers.
- **D-002:** Use existing delivered amplifier (likely HX711), subject to inspection; do not purchase NAU7802 as a prerequisite.
- **D-003:** USB power for MVP; battery electronics deferred.
- **D-004:** One fixed bottle and one daily user for MVP.
- **D-005:** 3,000 mL/day is an editable initial setting, not health advice.
- **D-006:** Estimated intake and uncertain-event review are mandatory product language/behavior.

---

## 17. Technical references

- LCDwiki, 3.5-inch ESP32-S3 Display (ES3C35P family): https://www.lcdwiki.com/3.5inch_ESP32-S3_Display
- Community Hosyond board notes: https://github.com/AndyGJorgensen/hosyond-esp32-s3-3.5-touchscreen-starter
- ES3C35P hardware reference: https://github.com/jlmeredith/ES3C35P
- Hosyond board firmware example: https://github.com/phirzcol/esp-s35

**Reference interpretation:** These links support investigation, not an assertion that this exact purchased board has been inspected. The PRD reflects the equipment and product decisions discussed in the project conversation; detailed electrical and performance properties remain subject to verification.
