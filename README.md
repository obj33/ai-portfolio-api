# Portfolio Retrieval API — Relay + MotorLens

Local educational Python HTTP API, SQLite, BM25 and exact DTC priority. Companion service to [Relay](https://github.com/obj33/ai-it-helpdesk) and [MotorLens](https://github.com/obj33/ai-vehicle-diagnostic-assistant). The public demos stay browser-local; they do not send visitor data to this API.

## Run & test

Python 3.10+, standard library only. Run `python -m unittest -v`. Start with an environment variable PORTFOLIO_TOKEN containing at least 32 random characters, then `python api.py`. Default bind: 127.0.0.1:8080. Do not commit tokens or place them in frontend code.

Routes:
- GET /health — status, no authentication
- POST /retrieve — Bearer token, JSON {"domain":"relay","query":"printer queue"}
- POST /tickets — Bearer token, JSON {"domain":"relay","category":"IT-02"}
- GET /tickets — Bearer token, returns latest 100 synthetic ticket metadata rows

The response contains sources, scores, abstention, safety flag and a model-ready structured evidence contract. No model is connected; this contract is suitable for future server-side integration. There is no external network request or raw query retention.

Docker: `docker build -t portfolio-api .`, then `docker run --rm -p 127.0.0.1:8080:8080 -e PORTFOLIO_TOKEN -v portfolio-data:/data portfolio-api`. Run as non-root within the container. Token must be in the process environment.

## Evaluation

14 unit/integration test methods covering 12 authored retrieval examples, abstention, exact DTC priority, risk flags, authentication, validation, storage and size limits. These are limited synthetic checks, not independent accuracy or production security assurance. The new corpus is separate from the original frontends.

## Limitations

Python's built-in HTTP server is for local development, not public production hosting. Single-user shared token, no user-specific authorization, rate limiting, TLS termination, or production observability. Never bind to a public interface on the host. Production needs a hardened server, TLS, authentication and authorization, audit policy, retention rules, robust security testing and input safety validation. No real customer or vehicle data; diagnostic guidance requires qualified inspection.

Built with AI coding assistance.
