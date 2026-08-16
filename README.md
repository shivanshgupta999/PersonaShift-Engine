# Dynamic Persona Simulation

A small, product-engineering-scale answer to a real limitation in a real published method.

## The problem

Collinear AI's research on [TraitBasis](https://blog.collinear.ai/p/trait-basis) showed that
simulating realistic user traits (impatience, skepticism, confusion, incoherence) during agent
evaluation causes frontier model success rates to drop by 20%+ compared to "nice," cooperative
test users — a strong argument that static evals overestimate agent robustness.

TraitBasis applies a **fixed-intensity** trait vector for the whole simulated conversation. Real
users don't work that way: a good agent reply calms an impatient user down; a bad or evasive
reply escalates them further. A fixed-alpha simulation can't capture that feedback loop.

## What this project does

A **dynamic** persona simulator: each trait has an intensity `alpha` in `[0, 1]` that updates
every turn based on how well the target agent's last reply actually addressed the user's request
(scored by a `Verifier`). Good replies decay traits toward baseline; weak or wrong replies
escalate them. The result is a per-conversation **trait trajectory** instead of a flat line —
visualized directly in the dashboard.

This intentionally operates at the **prompt/state layer**, not the activation-space layer that
TraitBasis itself uses (steering hidden-layer activations). That's a deliberate scope choice: it
keeps the project in product/full-stack engineering territory — FastAPI, async task orchestration,
a data layer, a React dashboard — rather than becoming an ML-interpretability research
project.

## Architecture

```
┌─────────────┐      POST /conversations       ┌──────────────┐
│  React UI   │ ───────────────────────────────▶│   FastAPI    │
│  (dashboard)│◀─────────────────────────────── │              │
└─────────────┘   GET /conversations/{id}       └──────┬───────┘
                                                          │ .delay()
                                                          ▼
                                                  ┌──────────────┐
                                                  │ Celery worker │  (distributed task queue)
                                                  └──────┬───────┘
                                    ┌─────────────────────┼─────────────────────┐
                                    ▼                     ▼                     ▼
                          simulated_user.py         agent.py             trait_controller.py
                          (tone driven by alpha)  (agent under test)    (updates alpha per turn)
                                    │                     │                     │
                                    └─────────────────────┴─────────────────────┘
                                                          │
                                          ┌───────────────┴────────────────┐
                                          ▼                                ▼
                                    Postgres (SQL)                   Redis (NoSQL)
                                  durable run history            live in-flight state
```

- **`trait_controller.py`** — the core contribution: dynamic alpha update rules per trait
- **`verifier.py`** — scores agent replies 0–1 against a task's success criteria
- **`simulated_user.py`** — phrases the next user message based on the *current* dominant trait
- **`agent.py`** — the target agent under test (swap in a real LLM call here)
- **`tasks.py`** — the Celery task that runs one full simulated conversation end to end
- Postgres stores completed run history; Redis holds fast-changing live state for in-progress runs

## Running it

```bash
docker compose up --build
# API:       http://localhost:8000/docs
# Dashboard: http://localhost:3000
```

## Testing

```bash
# backend: unit tests (trait math, verifier scoring) + integration (API) + e2e (full simulation)
cd backend && pytest -v

# frontend: component tests
cd frontend && npm test
```

CI (`.github/workflows/ci.yml`) runs both suites plus a Docker build on every push.

## Honest scope notes

- `agent.py` and `simulated_user.py` ship with deterministic mock/template implementations so
  the test suite and CI run with zero external API calls or cost. The `llm_*` stub functions mark
  exactly where you'd wire in a real model.
- The trait-update rule (`trait_controller.py`) is a hand-tuned heuristic (escalation/decay rates,
  passive pull to baseline), not a learned model — the point is the *architecture* of a feedback
  loop between agent quality and simulated user state, which is testable and reproducible in a way
  a learned reward model wouldn't be for a project this size.
- This does not attempt to replicate TraitBasis's actual mechanism (activation-space steering) —
  see the "What this project does" section above for why that's a deliberate scope decision.
