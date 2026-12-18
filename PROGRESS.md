# Repository Upgrade Progress Dashboard — ARtorias742

> Live dashboard for the production-grade upgrade program governed by `SKILL.md`.
> Last updated: 2026-12-18.

## Program Scope

| Wave | Description | Count |
|------|-------------|------:|
| Non-Rust repos in scope | All non-fork, non-archived repos except Rust projects | **~73** |
| Rust repos | Explicitly out of scope for this wave | **12** |

## Summary

| Status | Count |
|--------|------:|
| ✅ Completed / pushed to GitHub | **46** |
| 🔄 Remaining / Batch 3+ candidates | **27** |
| ⏸️ Rust repos (backlog) | **12** |

## Completed Repositories

| # | Repository | Language | Before | After | Notes |
|---|------------|----------|--------|-------|-------|
| 1 | Portfolio_website | TypeScript | 34 D | 78 B | P0 secret rotated (history still contains it) |
| 2 | Distributed-trading-platform- | Go | 70 C | 100 A | |
| 3 | BCI_Motor_Control | Python | 90 A | 97 A | |
| 4 | brain_connectivity_analysis | Python | 86 B | 100 A | |
| 5 | liquidation-hunter | Python | 74 C | 97 A | |
| 6 | rackd | C | 77 C | 100 A | |
| 7 | AetherOps- | TypeScript/Go/Python | 84 B | 100 A | |
| 8 | NeuroForge-3D | TypeScript | 77 C | 93 A | Tests still missing (follow-up) |
| 9 | EngiKit-3D | TypeScript | 80 B | 93 A | Tests still missing (follow-up) |
| 10 | SysForge-3D | TypeScript | 80 B | 93 A | Tests still missing (follow-up) |
| 11 | Go_Advance | Go | 50 D | 100 A | |
| 12 | DCTP | Go | — | 100 A | Batch 2 |
| 13 | Go_Concurrency | Go | — | 100 A | Batch 2 |
| 14 | Go_Intermediate | Go | — | 100 A | Batch 2 |
| 15 | Low-Latency-systems- | Go | — | 100 A | Batch 2 |
| 16 | Viper_clone | Go | — | 100 A | Batch 2 |
| 17 | go_beginners | Go | — | 100 A | Batch 2 |
| 18 | go_redis | Go | — | 100 A | Batch 2 |
| 19 | gorilla_mux_clone | Go | — | 100 A | Batch 2 |
| 20 | GoForge | Go | — | 100 A | Batch 2 |
| 21 | Epileptic-Seizure | Python | — | 100 A | Batch 2 |
| 22 | Hodgkin-Huxley-Neuron-Simulator | Python/Jupyter | — | 100 A | Batch 2 |
| 23 | lesion_segmentation_mri | Python | — | 100 A | Batch 2 |
| 24 | MLFow | Python/Dockerfile | — | 100 A | Batch 2 |
| 25 | neural_dynamics_project | Python | — | 100 A | Batch 2 |
| 26 | neurofeedback_system | Python | — | 100 A | Batch 2 |
| 27 | neuroimaging_classification | Python | — | 100 A | Batch 2 |
| 28 | Parkinsons_BasalGanglia_Model | Python | — | 100 A | Batch 2 |
| 29 | SNN_Cognitive_Modeling | Python | — | 100 A | Batch 2 |
| 30 | project | Python/Dockerfile | — | 100 A | Batch 2 |
| 31 | deployment_based | TypeScript | — | 100 A | Batch 2 |
| 32 | Frontend | JavaScript | — | 100 A | Batch 2 |
| 33 | testiing | TypeScript | — | 100 A | Batch 2 |
| 34 | network_cli | Go | — | 100 A | Additional batch |
| 35 | Wordle-clone | TypeScript | — | 100 A | Additional batch |
| 36 | Docker_in_ml | Python | — | 100 A | Additional batch |
| 37 | Blog_making | TypeScript | 91 A | **100 A** | Added CONTRIBUTING/SECURITY/CHANGELOG |
| 38 | posting | TypeScript | 94 A | **100 A** | Added CONTRIBUTING/CHANGELOG |
| 39 | financial_engines | Python | 88 A | **100 A** | Added CONTRIBUTING/SECURITY/CHANGELOG + pinned requirements.txt |
| 40 | gin_clone | Go | 57 C | **87 A** | Production baseline (CI, docs, Docker) |
| 41 | BharatGeo-3D | TypeScript | 77 B | **93 A** | Production baseline (CI, docs, Docker) |
| 42 | CA | TypeScript | 87 A | **93 A** | Production baseline (CI, docs, Docker) |
| 43 | Gate_notes | TypeScript | 87 A | **100 A** | Production baseline (CI, docs, Docker) |
| 44 | costitution3d | TypeScript | 77 B | **93 A** | Production baseline (CI, docs, Docker) |
| 45 | Discord_server | Go | 60 C | **90 A** | Production baseline (CI, docs, Docker) |
| 46 | soulcore | Python/C | 85 A | **94 A** | Production baseline (CI, docs, Docker) |
| — | **Git_care_Taker** | Python | 86 A | **100 A** | Orchestrator; fixed root `.env.example` + `.dockerignore` |

## Remaining Non-Rust Repositories (Batch 3+)

These repositories have not yet received the production-grade baseline. They are grouped by language/domain and sorted by last-push recency (oldest first, as a proxy for staleness).

### Go

| # | Repository | Visibility | Last Push | Baseline Score | Notes |
|---|------------|------------|-----------|----------------|-------|
| 1 | Zlog-clone | PRIVATE | 2025-04-05 | 67 C | |
| 2 | gin_clone | PRIVATE | 2025-04-04 | 57 C | |
| 3 | Discord_server | PRIVATE | 2025-04-04 | 60 C | |

### Python

| # | Repository | Visibility | Last Push | Baseline Score | Notes |
|---|------------|------------|-----------|----------------|-------|
| 1 | channel-example | PRIVATE | 2026-03-04 | 53 C | |
| 2 | bot_project | PRIVATE | 2026-02-28 | 56 C | |
| 3 | Aerospace_engine | PRIVATE | 2026-11-23 | 97 A | |
| 4 | ~~financial_engines~~ | PRIVATE | 2026-11-22 | ~~88 A~~ | **Done → 100 A** |

### TypeScript / Web

| # | Repository | Visibility | Last Push | Baseline Score | Notes |
|---|------------|------------|-----------|----------------|-------|
| 1 | youtube | PRIVATE | 2026-03-04 | 60 C | |
| 2 | discord-clone | PRIVATE | 2026-03-04 | 60 C | |
| 3 | leetcode-clone | PRIVATE | 2026-03-04 | 60 C | |
| 4 | RAG_BASEF_ | PRIVATE | 2026-02-22 | 56 C | |
| 5 | ~~Blog_making~~ | PRIVATE | 2026-11-24 | ~~91 A~~ | **Done → 100 A** |
| 6 | ~~posting~~ | PRIVATE | 2026-11-24 | ~~94 A~~ | **Done → 100 A** |
| 7 | ~~AWS~~ | PRIVATE | 2026-11-23 | ~~81 B~~ | **Done → 100 A** (added GPL-3.0 license, docs; fixed `.gitignore` blocking `*.md`)|
| 8 | openrouter | PRIVATE | 2026-12-10 | 81 B | |
| 9 | Gate_notes | PRIVATE | 2026-12-06 | 87 A | |
| 10 | CA | PRIVATE | 2026-12-06 | 87 A | |
| 11 | BharatGeo-3D | PRIVATE | 2026-12-05 | 77 B | |
| 12 | costitution3d | PRIVATE | 2026-12-05 | 77 B | |
| 13 | MeetCall | PRIVATE | 2026-05-29 | 63 C | JavaScript |

### C / Systems

| # | Repository | Visibility | Last Push | Baseline Score | Notes |
|---|------------|------------|-----------|----------------|-------|
| 1 | soulcore | PRIVATE | 2026-12-10 | 85 A | |
| 2 | jetjson | PRIVATE | 2026-12-08 | 97 A | |

### Empty / Unknown / Multi-repo

| # | Repository | Visibility | Last Push | Baseline Score | Notes |
|---|------------|------------|-----------|----------------|-------|
| 1 | Devops_basics | PRIVATE | 2025-03-16 | 60 C | Empty/minimal |
| 2 | Solidity | PRIVATE | 2025-03-20 | 60 C | Empty/minimal |
| 3 | CockroachDB-clone | PRIVATE | 2025-04-05 | 60 C | Empty/minimal |
| 4 | ollama_clone | PRIVATE | 2025-04-05 | 60 C | Empty/minimal |
| 5 | MERN-1 | PRIVATE | 2026-04-04 | 67 C | Empty/minimal |
| 6 | MERN-2 | PRIVATE | 2026-03-01 | 63 C | EJS |
| 7 | MERN-3-Shift- | PRIVATE | 2026-04-04 | 67 C | Empty/minimal |
| 8 | MERN-4 | PRIVATE | 2026-04-04 | 60 C | Empty/minimal |
| 9 | MERN-5 | PRIVATE | 2026-04-04 | 60 C | Empty/minimal |
| 10 | ai-ml | PRIVATE | 2026-07-03 | 63 C | Empty/minimal |
| 11 | cybersecurity-project | PRIVATE | 2026-07-11 | 60 C | Empty/minimal |
| 12 | testing_practice | PRIVATE | 2026-07-25 | 63 C | Empty/minimal |
| 13 | openDoc_up | PRIVATE | 2026-05-29 | 60 C | Empty/minimal |
| 14 | ARtoRiAs10 | PRIVATE | 2026-12-17 | 77 B | Profile / meta repo |
| 15 | ARtorias742 | PUBLIC | 2026-12-17 | 70 B | Profile / GitHub readme repo |

## Rust Repositories (Backlog — Out of Scope)

| # | Repository | Visibility | Last Push |
|---|------------|------------|-----------|
| 1 | Browsera | PRIVATE | 2026-11-24 |
| 2 | Framewright | PRIVATE | 2026-12-12 |
| 3 | Glyphwright | PRIVATE | 2026-12-10 |
| 4 | LLS-in-rust | PUBLIC | 2025-03-19 |
| 5 | RUST_Frontend_Framework | PUBLIC | 2026-12-16 |
| 6 | RUST_Frontend_Framework_2 | PRIVATE | 2026-12-18 |
| 7 | RUST_UI_COMPONENT | PUBLIC | 2026-12-03 |
| 8 | Rigwright | PRIVATE | 2026-12-16 |
| 9 | Sculptwright | PRIVATE | 2026-12-16 |
| 10 | Stagewright | PRIVATE | 2026-12-13 |
| 11 | Texwright | PRIVATE | 2026-12-13 |
| 12 | Wavewright | PRIVATE | 2026-12-13 |

## Next Actions

1. ✅ **Baseline scanner** run on all remaining non-Rust repos (scores recorded above).
2. **Batch 3 priority**: empty/minimal repos from 2025 (`Devops_basics`, `Solidity`, `CockroachDB-clone`, `ollama_clone`) → scaffold real minimal projects.
3. **Batch 4 priority**: structured Go/Python/TypeScript C-grade repos → add CI, tests, docs, Docker.
4. **Batch 5 priority**: A/B-grade repos with minor gaps (`Aerospace_engine`, `financial_engines`, `Blog_making`, `posting`, `Gate_notes`, `CA`, `soulcore`, `jetjson`) → close remaining P2 findings.
5. **Batch 6 priority**: C projects (`soulcore`, `jetjson`) → add sanitizers, static analysis, packaging.
6. **Update this dashboard** after each batch.

## Token / Push Notes

- Previous Batch 2 (22 repos) was reported blocked by missing `workflow` token scope, but current inspection shows all 22 repos are in sync with `origin/main` (latest commit is the production-grade upgrade).
- Git_care_Taker push succeeded with current token for non-workflow files.
- To push repos that add/modify `.github/workflows/ci.yml`, ensure the GitHub token has `workflow` scope. Current token scopes: `admin:public_key`, `gist`, `read:org`, `repo`.
