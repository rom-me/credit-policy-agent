"""FastAPI entry point. Milestone 1 exposes only a health check."""

from fastapi import FastAPI

app = FastAPI(title="credit-policy-agent")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
