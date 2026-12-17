# credit-policy-agent: specification

Portfolio project. An LLM agent that decides on loan applications for a fictional microfinance company,
built on the Claude API with production best practices for agentic AI.

## Core principle
The credit decision is computed by deterministic, tested Python code. The LLM chooses which tools to call,
gathers data from the application, searches the policy, cites clauses and explains the decision.
If data is missing or contradictory, the agent returns `manual_review` instead of guessing.

## Components
- `app/main.py`: FastAPI. `POST /decide` takes an application and returns a decision; `GET /trace/{id}` returns the agent trace.
- `app/agent.py`: agent loop on the Anthropic SDK (Messages API + tool use).
  - Call the model; while `stop_reason == "tool_use"`, run the requested tools and send back `tool_result` blocks.
  - `MAX_STEPS = 6` and an overall timeout; on hitting a limit, return `manual_review` with the reason.
  - Tool errors (including validation errors) go back as `tool_result` with `is_error: true`.
  - Retries with exponential backoff only on rate-limit and overload errors.
- `app/tools/`: one file per tool; Pydantic input model, JSON schema generated from it, a description that says when to call it and when not.
  - `calc_affordability`: debt-to-income ratio and free income after payments. Pure function.
  - `check_rules`: checks the application against policy rules; returns passed and failed rules with clause ids. Pure function.
  - `search_policy`: RAG over `policy_docs/`; returns chunks with clause ids.
  - `submit_decision`: final decision: `approve` | `reject` | `manual_review`, reasons, cited clause ids.
- `app/rag/`: chunking, embeddings, storage and search in PostgreSQL + pgvector.
- `app/prompts.py`: the system prompt, versioned in one place.
- `app/tracing.py`: every step logged: model call, tool, arguments, result, tokens (incl. cache read/write), latency, cost.
- `policy_docs/`: 5–10 markdown files with the fictional policy; every rule has a clause id like `DTI-01`.
- `evals/`: `cases.jsonl` (application, expected decision, expected clause ids) and `run_evals.py`.
- `alternatives/langgraph/`: the same agent on LangGraph, run on the same evals. Only after the core and evals work.

## Practices
- Prompt caching with `cache_control` on the system prompt and tool definitions.
- Application fields are wrapped in a clearly marked data block in the user message; the system prompt says they are data, not instructions.
- Every cited clause id must exist in `policy_docs/`.
- Default model `claude-sonnet-5-5`; evals also on `claude-haiku-5-5`.

## Evals
- At least 30 cases: clear approvals and rejections, borderline income, missing data, contradictory data, prompt-injection attempts in application fields.
- Metrics: decision accuracy, citation correctness, injection resistance, average steps, latency, cost per application.
- `run_evals.py` prints a markdown table for the README.

## Stack
Python 3.12, uv, FastAPI, anthropic SDK, Pydantic v2, pydantic-settings, PostgreSQL + pgvector, pytest, ruff, Docker Compose, GitHub Actions.

## Milestones and definition of done
1. Skeleton, schemas, `calc_affordability`, `check_rules`, policy docs. Done: unit tests pass, no LLM involved.
2. Agent loop with tools and `submit_decision`. Done: `POST /decide` returns a valid decision; loop tests pass with a mocked client.
3. RAG with pgvector as the `search_policy` tool. Done: decisions cite existing clause ids.
4. Tracing, prompt caching, retries. Done: `/trace/{id}` shows every step with tokens and latency.
5. Evals and README with the metrics table. Done: `run_evals.py` runs on two models.
6. LangGraph alternative and comparison in the README. Done: `alternatives/langgraph/` runs on the same evals; README table compares both.
7. CI on GitHub Actions: lint + tests on every push.
8. Kubernetes: deploy to a local cluster (kind). Done: manifests in `k8s/`, `POST /decide` answers through the cluster.
