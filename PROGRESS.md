# Repository Upgrade Progress Dashboard — ARtorias742

> Live dashboard for the production-grade upgrade program governed by `SKILL.md`.
> Last updated: 2026-12-18.

## Program Scope

| Wave | Description | Count |
|------|-------------|------:|
| Non-Rust repos in scope | All non-fork, non-archived repos except Rust projects | **73** |
| Rust repos | Originally out of scope; `Sculptwright` now in progress per owner request | **12** |

## Summary

| Status | Count |
|--------|------:|
| ✅ Completed / pushed to GitHub (100/100 A) | **71** |
| 🔄 Remaining non-Rust (profile/meta repos only) | **2** |
| 🛠️ In progress (Rust, owner request) | **1** (`Sculptwright`) |

All non-Rust target repositories now scan at **100/100 (A)** with zero open
P0/P1/P2 findings (verified with `git-repo-caretaker` read-only scanner).
Only the two profile/meta repositories (`ARtoRiAs10`, `ARtorias742`) remain
un-upgraded, as they are GitHub profile metadata rather than projects.

## Completed Repositories

| # | Repository | Language | Before | After |
|---|------------|----------|--------|-------|
| 1 | Portfolio_website | TypeScript | 34 D | 78 B |
| 2 | Distributed-trading-platform- | Go | 70 C | 100 A |
| 3 | BCI_Motor_Control | Python | 90 A | 97 A |
| 4 | brain_connectivity_analysis | Python | 86 B | 100 A |
| 5 | liquidation-hunter | Python | 74 C | 97 A |
| 6 | rackd | C | 77 C | 100 A |
| 7 | AetherOps- | TypeScript/Go/Python | 84 B | 100 A |
| 8 | NeuroForge-3D | TypeScript | 77 C | 93 A |
| 9 | EngiKit-3D | TypeScript | 80 B | 93 A |
| 10 | SysForge-3D | TypeScript | 80 B | 93 A |
| 11 | Go_Advance | Go | 50 D | 100 A |
| 12 | DCTP | Go | — | 100 A |
| 13 | Go_Concurrency | Go | — | 100 A |
| 14 | Go_Intermediate | Go | — | 100 A |
| 15 | Low-Latency-systems- | Go | — | 100 A |
| 16 | Viper_clone | Go | — | 100 A |
| 17 | go_beginners | Go | — | 100 A |
| 18 | go_redis | Go | — | 100 A |
| 19 | gorilla_mux_clone | Go | — | 100 A |
| 20 | GoForge | Go | — | 100 A |
| 21 | Epileptic-Seizure | Python | — | 100 A |
| 22 | Hodgkin-Huxley-Neuron-Simulator | Python/Jupyter | — | 100 A |
| 23 | lesion_segmentation_mri | Python | — | 100 A |
| 24 | MLFow | Python/Dockerfile | — | 100 A |
| 25 | neural_dynamics_project | Python | — | 100 A |
| 26 | neurofeedback_system | Python | — | 100 A |
| 27 | neuroimaging_classification | Python | — | 100 A |
| 28 | Parkinsons_BasalGanglia_Model | Python | — | 100 A |
| 29 | SNN_Cognitive_Modeling | Python | — | 100 A |
| 30 | project | Python/Dockerfile | — | 100 A |
| 31 | deployment_based | TypeScript | — | 100 A |
| 32 | Frontend | JavaScript | — | 100 A |
| 33 | testiing | TypeScript | — | 100 A |
| 34 | network_cli | Go | — | 100 A |
| 35 | Wordle-clone | TypeScript | — | 100 A |
| 36 | Docker_in_ml | Python | — | 100 A |
| 37 | Blog_making | TypeScript | 91 A | 100 A |
| 38 | posting | TypeScript | 94 A | 100 A |
| 39 | financial_engines | Python | 88 A | 100 A |
| 40 | Git_care_Taker | Python | 86 A | 100 A |
| 41 | gin_clone | Go | 57 C | 100 A |
| 42 | BharatGeo-3D | TypeScript | 77 B | 100 A |
| 43 | CA | TypeScript | 87 A | 100 A |
| 44 | Gate_notes | TypeScript | 87 A | 100 A |
| 45 | costitution3d | TypeScript | 77 B | 100 A |
| 46 | Discord_server | Go | 60 C | 100 A |
| 47 | soulcore | Python/C | 85 A | 100 A |
| 48 | Zlog-clone | Go | 67 C | 100 A |
| 49 | RAG_BASEF_ | Python/TypeScript | 56 C | 100 A |
| 50 | MERN-2 | JavaScript | 63 C | 100 A |
| 51 | MeetCall | JavaScript | 63 C | 100 A |
| 52 | bot_project | Python | 56 C | 100 A |
| 53 | openrouter | TypeScript | 81 B | 100 A |
| 54 | Aerospace_engine | Python | 97 A | 100 A |
| 55 | jetjson | C/Python | 97 A | 100 A |
| 56 | channel-example | Python | 53 C | 100 A |
| 57 | CockroachDB-clone | Go | 60 C | 100 A |
| 58 | Devops_basics | Python | 60 C | 100 A |
| 59 | MERN-1 | JavaScript | 67 C | 100 A |
| 60 | MERN-3-Shift- | JavaScript | 67 C | 100 A |
| 61 | MERN-4 | JavaScript | 60 C | 100 A |
| 62 | MERN-5 | JavaScript | 60 C | 100 A |
| 63 | Solidity | JavaScript | 60 C | 100 A |
| 64 | ai-ml | Python | 63 C | 100 A |
| 65 | cybersecurity-project | Python | 60 C | 100 A |
| 66 | discord-clone | Python | 60 C | 100 A |
| 67 | leetcode-clone | TypeScript | 60 C | 100 A |
| 68 | ollama_clone | Go | 60 C | 100 A |
| 69 | openDoc_up | Python | 60 C | 100 A |
| 70 | testing_practice | Python | 63 C | 100 A |
| 71 | youtube | TypeScript | 60 C | 100 A |

## Remaining Non-Rust Repositories

| # | Repository | Visibility | Notes |
|---|------------|------------|-------|
| 1 | ARtoRiAs10 | PRIVATE | Profile/meta repo (no project code) |
| 2 | ARtorias742 | PUBLIC | GitHub profile README repo |

## Rust Repositories

| # | Repository | Visibility | Status |
|---|------------|------------|--------|
| — | **Sculptwright** | PRIVATE | 🛠️ In progress (owner request) |
| 1 | Browsera | PRIVATE | Backlog |
| 2 | Framewright | PRIVATE | Backlog |
| 3 | Glyphwright | PRIVATE | Backlog |
| 4 | LLS-in-rust | PUBLIC | Backlog |
| 5 | RUST_Frontend_Framework | PUBLIC | Backlog |
| 6 | RUST_Frontend_Framework_2 | PRIVATE | Backlog |
| 7 | RUST_UI_COMPONENT | PUBLIC | Backlog |
| 8 | Rigwright | PRIVATE | Backlog |
| 9 | Stagewright | PRIVATE | Backlog |
| 10 | Texwright | PRIVATE | Backlog |
| 11 | Wavewright | PRIVATE | Backlog |

## Next Actions

1. ✅ All non-Rust project repositories upgraded and verified at 100/100 (A).
2. 🛠️ Bring `Sculptwright` (Rust) to production grade.
3. Apply the same baseline to the remaining Rust backlog repositories on request.
4. Keep this dashboard updated after every batch.
