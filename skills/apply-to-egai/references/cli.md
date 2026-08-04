# Wattfarm CLI and API

The bundled `scripts/wattfarm.py` client uses only the Python standard library and does
not persist credentials.

## Configuration

Environment variables:

- `WATTFARM_API_URL` — service root; defaults to `https://apply.clarity.engp.co.za`
- `WATTFARM_TOKEN` — short-lived candidate bearer token
- `WATTFARM_CHALLENGE_ID` — current challenge ID

Equivalent global flags are `--api-url`, `--token`, and `--challenge-id`. Global flags
must appear before the command.

Use `--json` for stable machine-readable output, `--timeout SECONDS` to override the
10-second timeout, and `--dry-run` to preview any POST without sending it. The preview
never prints the bearer token.

## Commands

```text
wattfarm challenge create CANDIDATE.json
wattfarm challenge get
wattfarm evaluate ALLOCATION.json
wattfarm attempts
wattfarm submit SUBMISSION.json --yes
```

Files may be `-` to read JSON from standard input. Inputs and responses are bounded to
128 KB. The CLI makes one network request per command and never automatically retries a
scored or mutating request.

## Exit codes

- `0` — success
- `2` — command, file, or local validation error
- `3` — missing or rejected authentication
- `4` — API error
- `5` — network or timeout error

Standard output contains results. Diagnostics go to standard error.

## Direct API route

The committed contract is `docs/openapi/watt-the-farm-openapi.json`. A running service
also exposes `/openapi.json` and Swagger UI at `/docs`.

Candidate routes use:

```http
Authorization: Bearer <candidate-token>
Content-Type: application/json
```

`POST /api/v1/challenges` starts a new candidate session without a bearer token and
returns the token for later requests. Existing applications cannot be resumed by email
alone; use the token returned by the original create request.

Do not send candidate code, prompts, transcripts, API keys, or local files. The
evaluator accepts an allocation JSON object only.
