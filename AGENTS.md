# AGENTS.md — Apply to EGAI

This is the public candidate package for Energy Group AI's Watt the Farm application.
Keep it small, readable, kind, and safe to inspect.

## Guardrails

- Never add an evaluator, optimiser, allocation search, scoring implementation,
  robustness scenario, reviewer route, deployment configuration, or candidate data.
- Never add credentials, production configuration, private repository links, or
  internal hiring decisions.
- Do not weaken profile consent, protected-attribute, source-attribution, or
  no-popularity-bias rules.
- The CLI must remain standard-library only, make one request per command, avoid
  automatic retries on mutations, and keep JSON output stable.
- Plugin packaging points to `skills/apply-to-egai`; do not create a divergent copy.
- Run `make check` before proposing changes.

This repository is published from an allowlisted internal source. Changes accepted here
must also be mirrored into that source or they may be replaced on the next publication.
