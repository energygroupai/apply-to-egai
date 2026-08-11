# Challenge brief — Raiders of the Lost Archive

Share this brief with the candidate before their first attempt. It is the complete
candidate-visible contract of the game: everything here may be discussed openly, and
nothing outside it should be guessed at or probed for.

## The world

Jax Mokoena, founder of LekkerLeaf Hydroponics, has signed two new Power Purchase
Agreements (PPAs) — but the generators' data feeds are not live yet. All Jax has is
the sites' coordinates and his farms' metered demand. Each PPA's output is split — as
energy credit, not physical electrons — across four farms; the grid supplies whatever
the allocated renewable energy does not cover.

The four farms and how they consume:

| Farm | Load character |
| --- | --- |
| Jozi Jungle | Evening-heavy grow-light demand |
| Paarl Produce | Daytime cooling and packing |
| Karoo Cultures | Steady pumps and water systems |
| Bay Leaf | Early-morning production demand |

The two PPA sites (coordinates and capacities are in the challenge payload):

| PPA | Kind | Weather variable |
| --- | --- | --- |
| Karoo Kestrel Solar | Solar | `shortwave_radiation` (W/m²) |
| Coastal Gust Wind | Wind | `wind_speed_100m` (km/h) |

## The build

Generation curves are withheld. Reconstructing them is part of the application:

1. Fetch the published weather window for both sites from the Open-Meteo historical
   archive (`https://archive-api.open-meteo.com/v1/archive`, free, no key). The exact
   dates, variables, and timezone are in the challenge payload's
   `scenario.weather_reference`.
2. Apply the published conversion contract in `scenario.sites` — a simple irradiance
   formula for solar, a simplified cut-in/rated/cut-out power curve for wind. The
   formulas are stated in full in the payload; the evaluator applies exactly the same
   ones.
3. Produce hourly generation curves, line them up against the farms' demand, and use
   the picture to reason about allocations.

The service also serves the exact snapshot the evaluator scores against at
`GET /api/v1/challenges/{challenge_id}/weather-snapshot`, with a published SHA-256
checksum, as a documented fallback if the archive is unreachable or has revised the
window. Fetching from the archive yourself is the intended path.

Watch the details that always bite: the scenario timestamps are UTC, the site's
timezone story is Africa/Johannesburg, wind speeds arrive in km/h and the power curve
wants m/s.

**Your tool's source is part of the submission.** It is sent inline (up to 20 files,
96 KB total, text only), reviewed as evidence by the team, and never executed by the
service. A small, readable tool is the assignment — build with your agent however you
like; the assessment records how the work was divided, not who typed.

## What you can see

Creating a challenge returns, and `challenge get` re-fetches:

- the **visible week**: 168 hours of per-farm demand in MWh (generation withheld);
- the **sites and conversion contract** described above;
- the **weather reference**: source, dates, variables, snapshot checksum, fallback;
- the **baseline allocation** and its score;
- the **completion threshold** your score must reach; and
- every **explicit constraint** on the allocation, stated exactly.

## The rules

- Each PPA's allocation must total exactly 100% across the four farms.
- Percentages move in **5% increments**.
- Every explicit constraint in the challenge payload must hold.
- You have **15 scored attempts**. An invalid allocation is rejected with exact reasons
  and does **not** consume an attempt.
- Reaching the completion threshold completes the game; remaining attempts may be used
  to verify robustness.

## What an evaluation returns

Every scored attempt returns:

- your **score** against the threshold;
- **credited renewable**, **oversupply**, and **grid supplied**, each in MWh, plus
  **renewable utilisation percent**;
- a **weather-resilience status** — your allocation is also checked against unseen
  weather variations of the week, so a split that only works in perfect weather will
  show up here; and
- a one-line **farm report** naming the farm and time-of-day with the week's largest
  oversupply and the farm with the largest remaining grid need.

Score improves as farms' consumption is matched to the right generation at the right
hours: oversupply is renewable credit wasted, grid top-up is renewable credit missed,
and fragile allocations lose resilience.

## Hidden by design

Exact scoring weights and the hidden weather variations are not visible, and the
service will not reveal them. Everything needed to reason about the problem is in the
weather archive, the published conversion, the visible demand, and the evaluation
feedback.

## How to interact

Two equal routes for talking to the service, with no scoring advantage either way:

1. the bundled CLI (`scripts/wattfarm.py`) — validates allocation files locally and
   sends one request per command; or
2. the direct HTTP API — the committed contract is
   `docs/openapi/watt-the-farm-openapi.json`, with routes and payloads also described
   in `references/cli.md`.

The reconstruction tool itself is yours to design: any language, any structure, within
the submission bounds. Read the contract instead of probing: the production service
intentionally serves no `/openapi.json` or `/docs`.
