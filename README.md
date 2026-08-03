# Apply to EGAI

> **Preview:** the candidate tooling is public, but the application service is not live
> yet. Energy Group AI will announce when this application route is open.

This repository contains the public side of the first-stage application for AI
Orchestrators and AI Engineers joining the
[Energy Group AI](https://engp.co.za) Clarity team.

The application is **Much Ado About Megawatts**, a **Watt the Farm?** challenge. You
and your agent help Jax Mokoena, founder of LekkerLeaf Hydroponics, allocate wind and
solar energy across four South African farms. The aim is to use more renewable energy,
waste less, buy less electricity from the grid, and keep costs under control.

This is not an energy-knowledge quiz or unpaid product work. It is a small, fictional
game designed to show how you frame a problem, establish an evaluation loop, learn
from feedback, recover, and verify with an agent.

## Install the application skill

For Codex:

```bash
codex plugin marketplace add energygroupai/apply-to-egai
codex plugin add apply-to-egai@egai-people
```

For Claude Code:

```bash
claude plugin marketplace add energygroupai/apply-to-egai
claude plugin install apply-to-egai@egai-people
```

Start a new agent session and say:

> Help me apply to the EGAI Clarity team.

The skill explains the process, asks permission before inspecting any professional
profile you provide, introduces the game, and asks for explicit approval before
submitting.

No public profile is required. Having little public work or preferring private
repositories is not treated as negative evidence.

## What is a PPA?

A **Power Purchase Agreement (PPA)** is a contract to buy electricity from a generator
such as a wind or solar farm.

In the game, LekkerLeaf buys output from Karoo Kestrel Solar and Coastal Gust Wind.
You decide what percentage of each generator's energy and financial credit goes to
each farm. Each PPA must add to 100%. The farms consume energy at different times, so
one allocation can create oversupply at one farm while another still needs electricity
from the grid.

You are allocating energy and financial credit, not directing individual electrons
through the grid.

## Choose your route

The skill offers two equally valid approaches:

1. use or adapt the small [`wattfarm` CLI](skills/apply-to-egai/scripts/wattfarm.py);
2. work directly from the
   [candidate API contract](docs/openapi/watt-the-farm-openapi.json).

Neither route has a scoring advantage. The CLI uses only Python's standard library and
contains no solver, search, allocation ranking, or recommendation logic.

Starter files are in [`starter/`](starter/). CLI commands and exit codes are documented
in [`skills/apply-to-egai/references/cli.md`](skills/apply-to-egai/references/cli.md).

## What is public—and what is not

This repository deliberately contains only:

- the candidate skill and plugin manifests;
- the inspectable CLI and its tests;
- starter JSON;
- candidate privacy, profile-review, and assessment guidance; and
- the candidate-facing API contract.

The evaluator, robustness scenarios, scoring configuration, reviewer tooling,
candidate database, and deployment infrastructure are private. The final game score is
a completion gate, not a standalone candidate ranking or employment decision.

## Privacy and support

The application does not ask for full agent transcripts, prompts, local files, raw
profile snapshots, unrelated social content, or model/API credentials. Profile
inspection is optional, consent-based, and limited to URLs the candidate supplies.

See the
[privacy and support note](skills/apply-to-egai/references/privacy-and-support.md) and
[`SECURITY.md`](SECURITY.md).

## Validate this public package

```bash
python -m pip install "pytest>=8.4,<9" "ruff>=0.12,<1"
make check
```

The boundary check rejects private service internals, admin API paths, unsafe symlinks,
unexpected files, and links back to the private implementation repository.

## Licence

MIT. The fictional people, businesses, farms, and energy profiles are part of the game.
