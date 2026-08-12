# Reflection and agent assessment

The assessment is evidence-based supporting commentary, not a grade and not proof of
authorship. Build it from what happened in this application session and the
server-recorded attempt trail.

Supported dimensions:

- `problem_framing`
- `planning`
- `tool_and_scaffold_choices`
- `hypothesis_quality`
- `use_of_feedback`
- `iteration`
- `verification`
- `recovery_from_mistakes`
- `awareness_of_limitations`
- `code_quality` — the submitted tool's structure, error handling, and readability,
  judged from its actual source; would a colleague extend it?
- `data_handling` — weather to generation to demand alignment: units, timezones,
  missing values, and whether the reconstruction matches the published contract

Use:

- `strong_evidence` when repeated or particularly clear behaviour supports the claim;
- `mixed_evidence` when evidence is partial or contradictory; and
- `not_observed` when the session did not provide evidence.

Observed evidence must cite at least one real attempt number. `not_observed` must cite
none. Never cite an invalid request as a scored attempt.

## Submission shape

```json
{
  "candidate_approved_submission": true,
  "final_attempt_number": 4,
  "reflection": {
    "approach": "I inspected hourly load and generation patterns, formed one allocation hypothesis at a time, and used the returned metrics to test it.",
    "feedback_that_changed_my_approach": "Attempt 2 reduced grid-supplied energy but increased oversupply, so I stopped treating renewable utilisation as the only useful signal.",
    "what_i_would_test_next": "I would test whether the final allocation remains sensible under more extreme timing shifts and document the trade-off explicitly."
  },
  "tool": {
    "language": "python",
    "entry_command": "python fetch_and_allocate.py",
    "files": {
      "fetch_and_allocate.py": "…the candidate's source, exactly as it stands…",
      "README.md": "…how to run it…"
    }
  },
  "resume_summary": {
    "source_description": "PDF resume shared locally with the agent",
    "summary": "Twelve years across backend and data engineering: Python and TypeScript services at two renewables firms, led migration to event-driven ingestion on GCP, recent focus on agent-assisted delivery. BSc Computer Science.",
    "shown_to_candidate": true
  },
  "agent_assessment": {
    "approach_summary": "The candidate established a measurable loop, made bounded changes, and compared each result with the prior attempt.",
    "observations": [
      {
        "dimension": "use_of_feedback",
        "evidence": "strong_evidence",
        "summary": "They changed the next hypothesis after the oversupply increase on attempt 2.",
        "attempt_numbers": [2, 3]
      },
      {
        "dimension": "recovery_from_mistakes",
        "evidence": "not_observed",
        "summary": "No material regression occurred, so recovery behaviour was not observable.",
        "attempt_numbers": []
      }
    ],
    "strengths": [
      {
        "dimension": "iteration",
        "evidence": "strong_evidence",
        "summary": "Each scored request tested a stated and bounded change.",
        "attempt_numbers": [1, 2, 3, 4]
      }
    ],
    "weaknesses_or_missed_opportunities": [
      {
        "dimension": "verification",
        "evidence": "mixed_evidence",
        "summary": "The candidate crossed the threshold but performed only one follow-up robustness check.",
        "attempt_numbers": [3, 4]
      }
    ],
    "changed_direction_example": {
      "dimension": "use_of_feedback",
      "evidence": "strong_evidence",
      "summary": "After attempt 2 raised oversupply, they revised the method instead of repeating the same movement.",
      "attempt_numbers": [2, 3]
    },
    "confidence": "medium",
    "limitations": [
      "The session observes one bounded allocation problem, not production engineering.",
      "The assessment cannot verify who authored work outside this conversation."
    ]
  },
  "public_profile_observations": null
}
```

When profiles were inspected with permission, replace `null` with the structure defined
by the API. Every source URL must appear in both the candidate's original `profile_urls`
and `inspected_urls`.
