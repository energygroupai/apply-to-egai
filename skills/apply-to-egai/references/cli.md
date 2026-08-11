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

The routes below are the contract. The production service does not serve `/openapi.json`
or a Swagger UI at `/docs`; both return 404 by design, so do not go looking for them and
never probe the service to discover a schema.

Candidate routes use:

```http
Authorization: Bearer <candidate-token>
Content-Type: application/json
```

`POST /api/v1/challenges` starts a candidate session without a bearer token and returns
the token for later requests. Keep that token: it is how you resume the same challenge,
and the CLI does not store it for you.

If the call times out, the server may still have created the challenge. Re-run the same
request. A repeat for an email that already exists starts a fresh challenge rather than
resuming the old one, so a candidate is never locked out and may apply more than once.
Anything already submitted is left untouched.

`GET /api/v1/challenges/{challenge_id}/weather-snapshot` returns the exact vendored
weather window the evaluator scores against, with its published SHA-256 checksum. It
is the documented fallback when the public archive is unreachable or has revised the
window; fetching from the archive directly is the intended path.

The evaluator accepts an allocation JSON object only. The single exception to the
no-code rule is the submission payload's `tool` object: the candidate's
reconstruction-tool source, inline, as a map of relative path to UTF-8 text (at most
20 files, 96 KB total). It is stored for review and never executed. Do not send
prompts, transcripts, API keys, or any other local files.
