# Repository Production Upgrade Plan — ARtorias742

> Generated from a read-only scan of all **83 non-fork, non-archived repositories** on the current GitHub account `ARtorias742` (public and private, excluding the profile repo itself). `SKILL.md` was read as the governing production-grade standard and is **not committed** (it is already git-ignored).

## Assumptions (per SKILL.md default path — user already approved key choices)

- **Goal:** production-grade public/open-source quality for every repo that needs improvement, including private repos.
- **License:** **GPL-3.0-or-later** everywhere, as explicitly requested by the user.
- **Tests:** TDD + BDD / executable acceptance tests, deterministic and network-free; coverage target is meaningful critical-path coverage, not vanity percentages.
- **Benchmarks:** every repo gets before/after numbers in its README using the format **"Did X improve Y by doing Z"**.
- **Security:** OWASP Top 10 checklist (`OWASP.md`), secret scan, fail-closed config, rate limits where hosted.
- **AI/LLM:** free-tier OpenRouter models only (`:free` suffix), automatic fallback, no paid model calls.
- **Deployments:** only deploy configs that suit the repo and run on free tiers; no new paid cloud resources.
- **Empty repos:** scaffold a real minimal project matching the repository name, with tests, BDD acceptance, license, docs, CI, and benchmark.
- **Rust repos:** this wave prioritises **72 non-Rust repos** first; the **11 Rust repos** stay in the backlog table so they are not lost (most already score 90–100).

## Phase 0 summary — baseline scan

| Metric | Non-Rust wave | All scanned repos |
|---|---:|---:|
| Repositories scanned | **72** | **83** |
| Total findings | **477** | **494** |
| P0 | **1** | **1** |
| P1 | **229** | **236** |
| P2 | **247** | **257** |
| Grade A (≥85) | **10** | **19** |
| Grade B (70–84) | **13** | **14** |
| Grade C (50–69) | **48** | **49** |
| Grade D (<50) | **1** | **1** |

### Top recurring findings (non-Rust wave)

- **no-contributing** — 68 repos
- **no-changelog** — 68 repos
- **no-ci** — 63 repos
- **no-security-policy** — 63 repos
- **no-gitignore** — 51 repos
- **no-tests** — 51 repos
- **no-license** — 45 repos
- **thin-readme** — 36 repos
- **no-dockerignore** — 7 repos
- **no-env-example** — 6 repos
- **no-readme** — 5 repos
- **no-health-endpoint** — 5 repos
- **no-lockfile** — 4 repos
- **large-file** — 2 repos
- **committed-secret** — 1 repos
- **dead-ci** — 1 repos
- **unpinned-deps** — 1 repos

## Execution order

### Wave 1 — P0 security & worst-score repos (do first)
1. Rotate/remove any committed secret, untrack `.env`, add `.gitignore` + `.env.example`; record rotation as a human action.
2. Fix dead/nested CI, add root CI, license, README, contributing/security/changelog, `.gitignore`.
3. Run baseline checks and record before/after benchmark in README.

### Wave 2 — empty/minimal repos: scaffold from the repo name
For each repo with ≤1 file: detect the name/language intent, scaffold a real minimal implementation (not placeholder clutter), add TDD + BDD, CI, Docker/deploy config if hosted, GPL-3.0 LICENSE, README with audit + benchmark.

### Wave 3 — production-quality repos with documentation/CI gaps
Add the missing universal baseline without rewriting working code; verify clean-clone build/test; document stats.

### Wave 4 — AI/ML and neuro repos
Add reproducibility (seed/config/data/model cards), smoke tests on tiny synthetic data, CPU-only CI, eval metrics, model cards, Hugging Face Space deployment where suitable.

### Wave 5 — Go/C systems clones and CLI/library repos
Add Go/C-specific lint/static analysis, unit + BDD/acceptance tests, race detector/sanitizers in CI, benchmarks, cross-version matrix, release workflow.

### Wave 6 — web / 3D frontends
Add type-check, lint, unit + Playwright smoke tests, accessibility check, security headers/CSP, bundle/performance benchmark, Vercel/Cloudflare Pages deploy config.

### Wave 7 — Rust repos (backlog after non-Rust wave)
Most already score 90–100; apply the same baseline only where findings exist.

### Per-repo exit gate (all waves)
- [ ] `AUDIT.md` committed (detected type, baseline, P0/P1/P2 findings, assumptions, needs-human).
- [ ] `.env.example` (if env vars used), `.gitignore`, no committed secrets.
- [ ] GPL-3.0-or-later `LICENSE`.
- [ ] `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, `OWASP.md` checklist where relevant.
- [ ] CI: install + lint + type-check where available + TDD/BDD tests + build + security scan.
- [ ] Deterministic tests covering critical paths; BDD feature file for the main user path.
- [ ] Dockerfile/.dockerignore or platform deploy config when the project is deployable.
- [ ] README has quick start, config, architecture, test commands, deploy, audit/OWASP link, and a benchmark section in **"Did X improve Y by doing Z"** format.
- [ ] Before/after stats recorded (tests, lint, coverage, benchmark, scan score) and no unverified claims.

### README benchmark format (required in every upgraded repo)

```markdown
## Benchmark & Improvement Log

| Change | Before | After | Improvement |
|---|---|---|---|
| Did **add TDD/BDD suite** | 0 tests | X tests (unit + BDD) | **did add tests improve regression safety by +X tests** |
| Did **add CI + lint** | no CI / ruff/npm/clippy findings | CI green / 0 findings | **did fix lint/CI improve X by Y** |
| Did **harden security (OWASP)** | P0/P1 findings | 0 open P0/P1 | **did apply OWASP checklist improve readiness score by +N** |
| Did **add GPL-3.0 license + docs** | missing docs/license | complete baseline | **did add docs improve scanner score X → Y** |
```

## Non-Rust repositories — ordered execution queue (72)

| Order | Repo | Vis | Lang | Detected | Baseline | Grade | Findings to close | Domain / action | Deploy target |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [Portfolio_website](https://github.com/ARtorias742/Portfolio_website) | PRIVATE | TypeScript | — | 34/100 | D | committed-secret, dead-ci, no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-env-example | security/audit | Local-only; no public deploy (secret rotation + CI) |
| 2 | [Go_Advance](https://github.com/ARtorias742/Go_Advance) | PUBLIC | Go | cli-library | 50/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-dockerignore, large-file | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 3 | [channel-example](https://github.com/ARtorias742/channel-example) | PRIVATE | Python | — | 53/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-dockerignore | Python project / script | Docker + Fly.io/Render free-tier; CLI on PyPI optional |
| 4 | [Frontend](https://github.com/ARtorias742/Frontend) | PUBLIC | JavaScript | — | 56/100 | C | no-ci, no-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 5 | [Viper_clone](https://github.com/ARtorias742/Viper_clone) | PUBLIC | Go | cli-library | 56/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-env-example | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 6 | [bot_project](https://github.com/ARtorias742/bot_project) | PRIVATE | Python | — | 56/100 | C | no-ci, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-env-example, no-dockerignore | Python project / script | Docker + Fly.io/Render free-tier; CLI on PyPI optional |
| 7 | [RAG_BASEF_](https://github.com/ARtorias742/RAG_BASEF_) | PRIVATE | TypeScript | — | 56/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-env-example | web app / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 8 | [Low-Latency-systems-](https://github.com/ARtorias742/Low-Latency-systems-) | PUBLIC | Go | cli-library | 57/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-lockfile | backend/distributed trading service | Docker Compose → Fly.io/Render free-tier or Railway |
| 9 | [gin_clone](https://github.com/ARtorias742/gin_clone) | PRIVATE | Go | cli-library | 57/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-lockfile | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 10 | [deployment_based](https://github.com/ARtorias742/deployment_based) | PUBLIC | TypeScript | — | 60/100 | C | no-ci, thin-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, no-env-example | web app / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 11 | [Docker_in_ml](https://github.com/ARtorias742/Docker_in_ml) | PUBLIC | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 12 | [Go_Concurrency](https://github.com/ARtorias742/Go_Concurrency) | PUBLIC | Go | cli-library | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 13 | [go_redis](https://github.com/ARtorias742/go_redis) | PUBLIC | Go | cli-library | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 14 | [GoForge](https://github.com/ARtorias742/GoForge) | PUBLIC | Go | cli-library | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 15 | [gorilla_mux_clone](https://github.com/ARtorias742/gorilla_mux_clone) | PUBLIC | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 16 | [lesion_segmentation_mri](https://github.com/ARtorias742/lesion_segmentation_mri) | PUBLIC | Python | ai-ml | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 17 | [MLFow](https://github.com/ARtorias742/MLFow) | PUBLIC | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 18 | [network_cli](https://github.com/ARtorias742/network_cli) | PUBLIC | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 19 | [neurofeedback_system](https://github.com/ARtorias742/neurofeedback_system) | PUBLIC | Python | — | 60/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests, unpinned-deps | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 20 | [Parkinsons_BasalGanglia_Model](https://github.com/ARtorias742/Parkinsons_BasalGanglia_Model) | PUBLIC | Python | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 21 | [testiing](https://github.com/ARtorias742/testiing) | PUBLIC | TypeScript | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | web app / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 22 | [Wordle-clone](https://github.com/ARtorias742/Wordle-clone) | PUBLIC | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 23 | [CockroachDB-clone](https://github.com/ARtorias742/CockroachDB-clone) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 24 | [cybersecurity-project](https://github.com/ARtorias742/cybersecurity-project) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 25 | [Devops_basics](https://github.com/ARtorias742/Devops_basics) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 26 | [discord-clone](https://github.com/ARtorias742/discord-clone) | PRIVATE | TypeScript | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 27 | [Discord_server](https://github.com/ARtorias742/Discord_server) | PRIVATE | Go | cli-library | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 28 | [leetcode-clone](https://github.com/ARtorias742/leetcode-clone) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 29 | [MERN-4](https://github.com/ARtorias742/MERN-4) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 30 | [MERN-5](https://github.com/ARtorias742/MERN-5) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 31 | [ollama_clone](https://github.com/ARtorias742/ollama_clone) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 32 | [openDoc_up](https://github.com/ARtorias742/openDoc_up) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 33 | [Solidity](https://github.com/ARtorias742/Solidity) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 34 | [youtube](https://github.com/ARtorias742/youtube) | PRIVATE | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 35 | [Epileptic-Seizure](https://github.com/ARtorias742/Epileptic-Seizure) | PUBLIC | Python | ai-ml, data-science | 63/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 36 | [Hodgkin-Huxley-Neuron-Simulator](https://github.com/ARtorias742/Hodgkin-Huxley-Neuron-Simulator) | PUBLIC | Jupyter Notebook | data-science | 63/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 37 | [neuroimaging_classification](https://github.com/ARtorias742/neuroimaging_classification) | PUBLIC | Python | ai-ml, data-science | 63/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 38 | [project](https://github.com/ARtorias742/project) | PUBLIC | — | — | 63/100 | C | no-ci, no-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 39 | [ai-ml](https://github.com/ARtorias742/ai-ml) | PRIVATE | — | — | 63/100 | C | no-ci, no-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 40 | [MeetCall](https://github.com/ARtorias742/MeetCall) | PRIVATE | JavaScript | — | 63/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-env-example | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 41 | [MERN-2](https://github.com/ARtorias742/MERN-2) | PRIVATE | EJS | — | 63/100 | C | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 42 | [Sculptwright](https://github.com/ARtorias742/Sculptwright) | PRIVATE | — | — | 63/100 | C | no-ci, no-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 43 | [testing_practice](https://github.com/ARtorias742/testing_practice) | PRIVATE | — | — | 63/100 | C | no-ci, no-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 44 | [go_beginners](https://github.com/ARtorias742/go_beginners) | PUBLIC | Go | cli-library | 64/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, large-file | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 45 | [DCTP](https://github.com/ARtorias742/DCTP) | PUBLIC | Go | backend, cli-library | 67/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore | backend/distributed trading service | Docker Compose → Fly.io/Render free-tier or Railway |
| 46 | [Go_Intermediate](https://github.com/ARtorias742/Go_Intermediate) | PUBLIC | Go | cli-library | 67/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 47 | [MERN-1](https://github.com/ARtorias742/MERN-1) | PRIVATE | — | — | 67/100 | C | no-ci, thin-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 48 | [MERN-3-Shift-](https://github.com/ARtorias742/MERN-3-Shift-) | PRIVATE | — | — | 67/100 | C | no-ci, thin-readme, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | systems clone / learning project | Deploy only after scaffold is real; default Docker + free-tier host |
| 49 | [Zlog-clone](https://github.com/ARtorias742/Zlog-clone) | PRIVATE | Go | cli-library | 67/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore | library / CLI | Docker Compose → Fly.io/Render free-tier or Railway |
| 50 | [Distributed-trading-platform-](https://github.com/ARtorias742/Distributed-trading-platform-) | PUBLIC | Go | cli-library | 70/100 | B | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-tests | backend/distributed trading service | Docker Compose → Fly.io/Render free-tier or Railway |
| 51 | [neural_dynamics_project](https://github.com/ARtorias742/neural_dynamics_project) | PUBLIC | Python | — | 70/100 | B | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 52 | [SNN_Cognitive_Modeling](https://github.com/ARtorias742/SNN_Cognitive_Modeling) | PUBLIC | Python | — | 70/100 | B | no-ci, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 53 | [liquidation-hunter](https://github.com/ARtorias742/liquidation-hunter) | PUBLIC | Python | ai-ml, backend, data-science, infra | 74/100 | B | no-ci, no-contributing, no-security-policy, no-changelog, no-dockerignore, no-health-endpoint | backend/distributed trading service | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 54 | [BharatGeo-3D](https://github.com/ARtorias742/BharatGeo-3D) | PRIVATE | TypeScript | web | 77/100 | B | no-ci, no-contributing, no-security-policy, no-changelog, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 55 | [costitution3d](https://github.com/ARtorias742/costitution3d) | PRIVATE | TypeScript | web | 77/100 | B | no-ci, no-contributing, no-security-policy, no-changelog, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 56 | [NeuroForge-3D](https://github.com/ARtorias742/NeuroForge-3D) | PRIVATE | TypeScript | web | 77/100 | B | no-ci, no-contributing, no-security-policy, no-changelog, no-tests | AI/ML research + data science | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 57 | [rackd](https://github.com/ARtorias742/rackd) | PRIVATE | C | — | 77/100 | B | no-ci, no-contributing, no-security-policy, no-changelog, no-dockerignore | systems / C project | Deploy only after scaffold is real; default Docker + free-tier host |
| 58 | [EngiKit-3D](https://github.com/ARtorias742/EngiKit-3D) | PRIVATE | TypeScript | web | 80/100 | B | no-ci, no-contributing, no-changelog, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 59 | [SysForge-3D](https://github.com/ARtorias742/SysForge-3D) | PRIVATE | TypeScript | web | 80/100 | B | no-ci, no-contributing, no-changelog, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 60 | [AWS](https://github.com/ARtorias742/AWS) | PRIVATE | TypeScript | backend | 81/100 | B | thin-readme, no-license, no-contributing, no-security-policy, no-changelog | web app / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 61 | [openrouter](https://github.com/ARtorias742/openrouter) | PRIVATE | TypeScript | — | 81/100 | B | no-ci, thin-readme, no-contributing, no-security-policy, no-changelog | web app / learning project | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 62 | [AetherOps-](https://github.com/ARtorias742/AetherOps-) | PRIVATE | TypeScript | cli-library, data-science | 84/100 | B | no-contributing, no-security-policy, no-changelog, no-dockerignore | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 63 | [soulcore](https://github.com/ARtorias742/soulcore) | PRIVATE | C | llm-app, cli-library | 85/100 | A | no-contributing, no-security-policy, no-changelog, no-lockfile, no-health-endpoint | LLM app / RAG | GitHub Releases / package registry; no hosted deploy needed |
| 64 | [brain_connectivity_analysis](https://github.com/ARtorias742/brain_connectivity_analysis) | PUBLIC | Python | ai-ml, cli-library, infra | 86/100 | A | no-ci, no-dockerignore | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 65 | [CA](https://github.com/ARtorias742/CA) | PRIVATE | TypeScript | web | 87/100 | A | no-contributing, no-changelog, no-tests | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 66 | [Gate_notes](https://github.com/ARtorias742/Gate_notes) | PRIVATE | TypeScript | web | 87/100 | A | no-ci, no-contributing, no-changelog | web app / 3D frontend | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 67 | [financial_engines](https://github.com/ARtorias742/financial_engines) | PRIVATE | Python | ai-ml, cli-library, data-science, infra | 88/100 | A | no-contributing, no-security-policy, no-changelog, no-lockfile | backend/distributed trading service | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 68 | [BCI_Motor_Control](https://github.com/ARtorias742/BCI_Motor_Control) | PUBLIC | Python | ai-ml, cli-library, infra | 90/100 | A | no-ci, no-health-endpoint | AI/ML research + data science | Hugging Face Spaces (Gradio/Streamlit) or CPU container; no GPU spend |
| 69 | [Blog_making](https://github.com/ARtorias742/Blog_making) | PRIVATE | TypeScript | web, cli-library | 91/100 | A | no-contributing, no-security-policy, no-changelog | web app | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 70 | [posting](https://github.com/ARtorias742/posting) | PRIVATE | TypeScript | web, mobile, infra | 94/100 | A | no-contributing, no-changelog | web app | Vercel/Netlify (static) or Cloudflare Pages; Docker for API routes |
| 71 | [Aerospace_engine](https://github.com/ARtorias742/Aerospace_engine) | PRIVATE | Python | cli-library | 97/100 | A | no-health-endpoint | library / CLI | Docker + Fly.io/Render free-tier; CLI on PyPI optional |
| 72 | [jetjson](https://github.com/ARtorias742/jetjson) | PRIVATE | C | cli-library | 97/100 | A | no-health-endpoint | library / CLI | GitHub Releases / package registry; no hosted deploy needed |

## Rust repositories — backlog wave (11)

| Order | Repo | Vis | Lang | Detected | Baseline | Grade | Findings to close | Domain / action | Deploy target |
|---|---|---|---|---|---|---|---|---|---|
| 1 | [LLS-in-rust](https://github.com/ARtorias742/LLS-in-rust) | PUBLIC | — | — | 60/100 | C | no-ci, thin-readme, no-license, no-contributing, no-security-policy, no-changelog, no-gitignore, no-tests | empty or minimal repo — scaffold from name | Deploy only after scaffold is real; default Docker + free-tier host |
| 2 | [RUST_UI_COMPONENT](https://github.com/ARtorias742/RUST_UI_COMPONENT) | PUBLIC | Rust | cli-library | 81/100 | B | no-readme, no-contributing, no-security-policy, no-changelog, no-lockfile | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 3 | [Browsera](https://github.com/ARtorias742/Browsera) | PRIVATE | Rust | cli-library | 87/100 | A | no-contributing, no-security-policy, no-dockerignore | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 4 | [Glyphwright](https://github.com/ARtorias742/Glyphwright) | PRIVATE | Rust | cli-library | 93/100 | A | no-env-example | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 5 | [RUST_Frontend_Framework](https://github.com/ARtorias742/RUST_Frontend_Framework) | PUBLIC | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 6 | [Framewright](https://github.com/ARtorias742/Framewright) | PRIVATE | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 7 | [Rigwright](https://github.com/ARtorias742/Rigwright) | PRIVATE | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 8 | [RUST_Frontend_Framework_2](https://github.com/ARtorias742/RUST_Frontend_Framework_2) | PRIVATE | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 9 | [Stagewright](https://github.com/ARtorias742/Stagewright) | PRIVATE | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 10 | [Texwright](https://github.com/ARtorias742/Texwright) | PRIVATE | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |
| 11 | [Wavewright](https://github.com/ARtorias742/Wavewright) | PRIVATE | Rust | cli-library | 100/100 | A | none | library / CLI | GitHub Releases / package registry; no hosted deploy needed |

## Per-repo task file convention

When a repo enters execution, create `AUDIT.md` inside that repo (never commit `SKILL.md`) containing:
1. Detected type(s) + evidence (Phase 0.2).
2. Baseline run results (exact commands/versions).
3. Findings P0/P1/P2 with path, impact, suggested fix, effort (S/M/L).
4. Assumptions / questions for human.
5. Benchmark table in "Did X improve Y by doing Z" format before edits, updated after edits.
6. Final gates report and "Needs human" list.

> This plan file lives in `Git_care_Taker` as the orchestration artifact; each target repo receives its own `AUDIT.md` when its wave runs.
