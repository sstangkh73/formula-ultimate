# Formula Ultimate

[ฉบับภาษาไทย](README.th.md)

Formula Ultimate is a research platform for open-ended autonomous engineering
discovery. Its long-term mission is to let agents design a complete 3D racing
vehicle—from whole-vehicle architecture down to internal component geometry—
without prescribing the conventional layout, dimensions, powertrain, wheel
arrangement, body form, or known component shapes that human racing regulations
historically assume.

> No prescribed conventional vehicle architecture beyond declared physics,
> race, energy, resource, safety, and evidence constraints.

The goal is not merely to generate unusual-looking cars. The research asks
whether agents can discover functionally distinct vehicle architectures or
component technologies that minimize total race time for each race environment,
beat fairly optimized conventional baselines, and retain their advantage when
evaluated at progressively stronger levels of physics fidelity.

## Formula Ultimate Workbench (STEM2Connect AI Hackathon)

The Workbench is a local, CAD-style app for learning and experimenting with
vehicle physics. Load a car, change one thing such as downforce or fuel, run
it, and compare the results. It includes four Level-0 studies, setups,
parameter sweeps, an optimizer, 3D views, and an AI agent that can call the
workbench's own tools. Track: Education.

### Run it

Requirements: Python 3.11 or newer, Node.js with `npm`, Git and PowerShell 7.
Built and tested on Windows 11.

```powershell
git clone https://github.com/sstangkh73/formula-ultimate.git
cd formula-ultimate
python -m pip install -e ".[workbench]"
$env:FU_ASSISTANT_PROVIDER='fake'
pwsh -NoProfile -File scripts/run_workbench.ps1
```

Open `http://127.0.0.1:8765/`. In **Setup**, choose **Demo Level-0 car**; in
**Simulate**, press **Run**. Set **Downforce area** to `0`, run again, and
compare the two runs in **Results**. The `fake` provider needs no API key: it
is a rule-based test provider, not a live language model. See the
[user guide](docs/workbench/USER_GUIDE.md).

### AI tools and attribution

- **OpenAI Codex** wrote most of the Workbench code in an automated loop.
- **Anthropic Claude (Claude Code)** wrote specifications and acceptance
  tests, reviewed and fixed code, wrote documentation, made commits, scripted
  the demo video and helped draft the submission.
- **ElevenLabs** generated the English voice-over of the demo video.
- **Integrated agent:** supports Anthropic, OpenAI, Gemini and
  OpenAI-compatible providers. The owner's OpenAI account had no API credits,
  so the demo uses the `fake` provider; its tool calls and runs are real. API
  keys are stored locally and sent to the provider you choose.
- The project owner set the goal and product direction, made the key
  decisions, tried the app and reported problems.

### Credits

Python, FastAPI, Uvicorn, NumPy, HTTPX, the Anthropic and OpenAI Python SDKs,
React, three.js, lucide-react, TypeScript, Vite, Vitest, Testing Library,
jsdom and Playwright. FFmpeg was used for the video. The demo car and its 3D
model are original and synthetic.

### Prior work

The repository started on 23 August 2026, before the hackathon began on
11 October 2026. It already held the research code, including the race,
digital race and corridor physics the Workbench uses, and research on vehicle
generation continued in October. The Workbench was built from 28 to 30
November 2026, including its API, interface, agent, vehicle files and the new
downforce-and-fuel lap model.

### Limits

All results are Level-0: reduced-order or synthetic, useful for comparing
ideas and not validated against a real car.

## Primary Research Question

Under a versioned Formula One-derived race and energy protocol, where all
primary propulsion energy must be carried before the race and no primary energy
may be replenished during the race, can autonomous agents discover complete 3D
racing-vehicle architectures and component technologies—without prescribing a
conventional vehicle layout—that outperform optimized conventional baselines in
total race time while surviving multi-fidelity physics validation?

For race environment `r`, the primary objective is:

```text
d*_r = arg min_d T_race(d, r)
```

subject to at least:

```text
RaceCompleted(d, r) = true
initial primary energy <= declared race energy budget
external primary-energy addition during the race = 0
conservation residuals <= declared tolerances
complete 3D CAD is valid and physically accounted
structural, thermal, aerodynamic, tyre, material, and numerical gates pass
```

“Fastest” therefore means the lowest total time among candidates that complete
the declared race and pass the required evidence gates. It does not mean peak
speed, a short-lived run before failure, or a numerical exploit.

## Formula One-Derived Race and Energy Contract

Formula Ultimate removes legacy architecture prescriptions, not race discipline
or energy accounting. The current reference is the published 2026 FIA Formula
One rule set:

- Sporting Regulation B5.1.4 prohibits adding or removing fuel after a car has
  left the Pit Lane for its reconnaissance laps until the end-of-session signal.
- Technical Regulation C6.4.4 states that fuel may not be added to or removed
  from a car during a Race.

Official sources: [2026 FIA Section B, Sporting Regulations, Issue
08](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_b_sporting_-_iss_08_-_2026-08-05_7.pdf)
and [2026 FIA Section C, Technical Regulations, Issue
20](https://www.fia.com/system/files/documents/fia_2026_f1_regulations_-_section_c_technical_-_iss_20_-_2026-08-05.pdf),
both published 5 August 2026.

Each experiment must pin its regulatory profile. The inherited core rule is:

```text
all declared primary propulsion energy is onboard before the race
no undeclared external primary-energy inflow is permitted during the race
```

Internal energy recovery may be designed freely when the experiment permits it,
but every recovered joule must trace to braking, exhaust, heat, suspension, or
another declared physical flow. Conservation losses remain observable; energy
cannot be counted twice or created by a control edge.

The project does **not** automatically impose every current FIA ICE/ERS geometry
or architecture-specific limit. Comparisons involving batteries, chemical fuel,
flywheels, compressed media, thermal stores, or an agent-proposed energy system
need a versioned, technology-neutral energy-equivalent profile. Every treatment
must receive the same declared initial primary-energy opportunity, unless the
energy budget itself is the predeclared independent variable.

## Open 3D Design Domain

Agents may eventually change or create:

- complete vehicle topology and packaging;
- body dimensions, external surfaces, and aerodynamic devices;
- the number, placement, and assignment of permitted ground-contact endpoints;
- energy stores, converters, propulsion paths, cooling paths, and controllers;
- structures, housings, ducts, rotors, joints, couplings, fasteners, and other
  components not present in a conventional catalog;
- internal material distribution and component geometry, within the declared
  material and manufacturing language.

A previously unseen bolt or fastener is allowed as a candidate. It does not
become a discovery merely because its shape is new. Its interfaces, material,
manufacturing assumptions, loads, contact behavior, failure modes, and effect on
the complete race vehicle must survive the same evidence gates as known parts.

Complete 3D design is a causal simulation input, not a decorative render:

```text
functional requirements and typed interfaces
  -> agent-generated complete 3D CAD / B-rep / implicit geometry
  -> independent geometry validity and interface checks
  -> geometry-derived volume, mass, centre of mass, and inertia
  -> packaging, collision, clearance, and manufacturing gates
  -> structural, thermal, flow, electromagnetic, and aerodynamic evaluation
  -> uncertainty-aware component models
  -> vehicle and race simulation
  -> failures and evidence returned to the next design generation
```

No generated component may self-report that it is light, strong, cool,
efficient, safe, or manufacturable. Those properties must come from declared
materials, geometry, boundary conditions, and independent evaluators.

## What Counts as a Discovery

A design is only a **technology-discovery candidate** when:

1. its functional architecture or operating principle differs from the declared
   baselines, rather than only its appearance;
2. it improves total race time or another predeclared metric under matched
   constraints, evaluation budget, component opportunity, and random seeds;
3. the advantage is not explained by a solver bug, hidden energy, invalid
   material, objective loophole, or unequal compute;
4. the candidate remains valid when promoted to the next fidelity level and is
   checked by an independent model where practical;
5. source, geometry, configuration, regulatory profile, solver settings,
   artifacts, hashes, and replay metadata are preserved.

“Generated,” “simulation-valid,” “promoted,” “physically validated,” and
“discovered” are different evidence claims and must not be used interchangeably.

## Current Implementation Status

The ultimate mission is intentionally broader than the current implementation.
As of Work 136 (20 September 2026) the repository contains:

- governance, validation and bilingual work-log records for every work item;
- a deterministic Level-0 vehicle and race kernel with explicit energy
  accounting, covering longitudinal, lateral, tyre, suspension, powertrain and
  aerodynamic models;
- a `CadQuery -> STEP -> FreeCAD -> Level 0` evidence loop and bounded 3D
  grammars;
- bounded whole-vehicle campaign v3 (`docs/research/BOUNDED_MAIN_CAMPAIGN_V3_RESULT.md`):
  2,880 evaluations inside a frozen five-variable geometry grammar. EVOLUTION
  led RANDOM descriptively, but the preregistered exact test was not
  significant (`p = 0.5`);
- the Works 108–133 part-to-vehicle package. It adds reduced domain models and
  evidence gates for detailed parts, contact, thermal coupling, actuation,
  energy, flow and controls. Its comparison gates (Works 125, 127–129) run on
  config-declared synthetic outcomes, and all of them returned negative or
  downgraded results. Physical programmes (Works 131–133) stopped at entry;
- Work 135: a native OCCT B-rep three-contact candidate with 48 part
  definitions and 83 occurrences. Its geometry-derived mass is `1023.65 kg`,
  and its mass and inertia were cross-checked in FreeCAD. This passed only a
  geometry and assembly gate. Physics on these exact solids has not been rerun.

No design is promoted, physically validated or shown to beat an optimized
baseline. [`EVIDENCE.md`](EVIDENCE.md) states which results are simulated and
which are synthetic fixtures. The fidelity ladder is a promotion path, not
permission to claim later-stage capability early.

## Repository Map

```text
config/                         Versioned simulation and experiment settings
docs/
  3d/                           CAD environments and constrained 3D grammars
  DESIGN_LANGUAGE_BOUNDARY.md  What the search can and cannot discover
  MATERIAL_DATA_POLICY.md       Source-rights boundary for material records
  PHYSICS_SYSTEM_PLAN.md       Physics domains, contracts, solvers, and roadmap
  RESEARCH_CHARTER.md           Research question, hypotheses, and scope
  VALIDATION_STRATEGY.md        Evidence required before scientific use
  WORK_PROTOCOL.md              Plan-before-work and result-after-work rules
  work_logs/                    Auditable plan/result records
src/formula_ultimate/
  components/                   Physical component models and typed ports
  topology/                     Candidate graphs, mutation, and graph validation
  physics/                      Equations, units, and numerical solvers
  simulation/                   Race execution and fidelity orchestration
  telemetry/                    Reproducible outputs and failure evidence
  experiments/                  Baselines, sweeps, and multi-seed studies
tests/                          Unit, invariant, integration, and regression tests
```

## Development Workflow

Every work item starts with separate English and Thai Markdown plans and ends
with separate English and Thai result records containing equivalent,
reproducible test evidence. Every maintained English Markdown document has a
sibling `.th.md` file. Read
[`docs/WORK_PROTOCOL.md`](docs/WORK_PROTOCOL.md) before making changes.

Run the current repository checks with:

```powershell
python -m pip install -e .
python scripts/validation/check_material_publication_boundary.py
python -m unittest discover -s tests -v
```

## Research Boundary

Formula Ultimate does not claim to remove all human assumptions. The race
definition, energy profile, physics models, material/manufacturing language,
component and geometry grammars, numerical solvers, fidelity gates, and
objective are explicit experimental boundaries. Open-ended search means no
prescribed conventional architecture **within those declared boundaries**; it
does not mean no constraints.

Novel appearance is not evidence of new technology, and Level-0 success is not
physical validation. The preferred hypothesis must be actively falsified at
each promotion stage.

## License

- **Code** — MIT License, see [`LICENSE`](LICENSE).
- **Original project-authored documents, data, and figures** — Creative Commons
  Attribution 4.0 International (CC BY 4.0), but only to the extent the project
  owner has authority to grant those rights. See
  [`LICENSE-DATA.md`](LICENSE-DATA.md). Third-party, private, restricted, and
  separately licensed material is excluded.

Attribution: Chisanupong Injun (2026).
[ORCID 0009-0000-2979-1916](https://orcid.org/0009-0000-2979-1916).

FIA regulation documents linked from this README are published by the FIA and
are not covered by the licences above.

## Verifying the claims in this repository

[`EVIDENCE.md`](EVIDENCE.md) maps every claim made about this project to the
artifact or the command that reproduces it. It also records the current CI
status honestly, including the fact that commits after the last pushed commit
have not yet been run on CI.
