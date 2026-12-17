# credit-policy-agent

An LLM agent that decides on loan applications, built on the Claude API.
Deterministic, tested Python tools compute the credit decision (affordability, policy rules);
the LLM orchestrates the tools, cites policy clauses and explains the outcome.

The microfinance company ("Kestrel Microfinance"), its policy and all application data are fictional.

## Status

M1 of 8 done: deterministic tools + policy docs. Agent loop (M2) is next.

## Run

```sh
uv sync && uv run pytest
```

Full design and roadmap: [SPEC.md](SPEC.md).
