# credit-policy-agent

LLM agent for credit decisions on the Claude API. Full design and definition of done: @SPEC.md

# Commands
- Install: `uv sync`
- Run: `docker compose up` (API + Postgres with pgvector)
- All tests: `uv run pytest`
- One test file: `uv run pytest tests/test_affordability.py`
- Lint and format: `uv run ruff check . && uv run ruff format .`
- Evals: `uv run python evals/run_evals.py --model claude-sonnet-5-5`

# Decisions
- The credit decision is computed by deterministic Python tools, never by the LLM. The LLM orchestrates, cites policy and explains.
- Own agent loop on the Anthropic Python SDK. No LangChain, LlamaIndex or other agent frameworks in `app/` (a LangGraph version lives only in `alternatives/`).
- Application fields are untrusted data: never put them in the system prompt or treat them as instructions.
- The final answer comes only through the `submit_decision` tool.

# Conventions
- Pydantic v2 models for every tool input and output, in `app/schemas.py`.
- Config from environment variables via pydantic-settings in `app/config.py`.
- Unit tests never call the real API: mock the Anthropic client.
- Ask before adding a dependency.

# Gotchas
- Integration tests and evals need `ANTHROPIC_API_KEY` and `DATABASE_URL`, see `.env.example`.
- When unsure about the Anthropic API, check docs.claude.com instead of guessing.
