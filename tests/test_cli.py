from __future__ import annotations

import importlib.util
import io
import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

CLI_PATH = Path("skills/apply-to-egai/scripts/wattfarm.py")
SPEC = importlib.util.spec_from_file_location("wattfarm_cli", CLI_PATH)
assert SPEC and SPEC.loader
wattfarm = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = wattfarm
SPEC.loader.exec_module(wattfarm)


class FakeTransport:
    def __init__(self, status: int, body: dict[str, Any]) -> None:
        self.status = status
        self.body = body
        self.calls: list[dict[str, Any]] = []

    def request(
        self,
        *,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None,
        timeout: float,
    ) -> Any:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": body,
                "timeout": timeout,
            }
        )
        return wattfarm.HttpResult(self.status, self.body)


def test_dry_run_never_exposes_token_or_calls_transport() -> None:
    transport = FakeTransport(500, {})
    stdout = io.StringIO()
    stderr = io.StringIO()
    code = wattfarm.run(
        [
            "--dry-run",
            "challenge",
            "create",
            "-",
        ],
        environment={},
        transport=transport,
        stdin=io.StringIO(
            json.dumps(
                {
                    "candidate": {
                        "name": "Example",
                    },
                    "privacy_notice_accepted": True,
                }
            )
        ),
        stdout=stdout,
        stderr=stderr,
    )

    assert code == 0
    assert transport.calls == []
    assert '"authenticated": false' in stdout.getvalue()
    assert stderr.getvalue() == ""


def test_evaluate_sends_one_bounded_request_and_emits_json(tmp_path: Path) -> None:
    allocation = {
        "Karoo Kestrel Solar": {
            "Jozi Jungle": 40,
            "Paarl Produce": 35,
            "Karoo Cultures": 15,
            "Bay Leaf": 10,
        },
        "Coastal Gust Wind": {
            "Jozi Jungle": 25,
            "Paarl Produce": 25,
            "Karoo Cultures": 30,
            "Bay Leaf": 20,
        },
    }
    path = tmp_path / "allocation.json"
    path.write_text(json.dumps(allocation), encoding="utf-8")
    response = {
        "attempt_number": 2,
        "score": 91,
        "metrics": {},
        "robustness_status": "holding_steady",
    }
    transport = FakeTransport(200, response)
    stdout = io.StringIO()
    code = wattfarm.run(
        [
            "--json",
            "--token",
            "token",
            "--challenge-id",
            "challenge-1",
            "evaluate",
            str(path),
        ],
        environment={},
        transport=transport,
        stdout=stdout,
        stderr=io.StringIO(),
    )

    assert code == 0
    assert json.loads(stdout.getvalue()) == response
    assert len(transport.calls) == 1
    call = transport.calls[0]
    assert call["method"] == "POST"
    assert call["url"].endswith("/api/v1/challenges/challenge-1/evaluate")
    assert call["headers"]["Authorization"] == "Bearer token"
    assert json.loads(call["body"]) == {"allocation": allocation}


def test_missing_auth_and_api_errors_have_stable_exit_codes() -> None:
    stderr = io.StringIO()
    missing = wattfarm.run(
        ["challenge", "get"],
        environment={},
        transport=FakeTransport(200, {}),
        stdin=io.StringIO("{}"),
        stdout=io.StringIO(),
        stderr=stderr,
    )
    assert missing == wattfarm.EXIT_AUTH

    rejected = wattfarm.run(
        ["challenge", "create", "-"],
        environment={},
        transport=FakeTransport(429, {"detail": "slow down"}),
        stdin=io.StringIO(
            json.dumps(
                {
                    "candidate": {
                        "email": "candidate@example.com",
                        "name": "Candidate Example",
                        "role": "AI Engineer",
                        "motivation": "I want to build useful agent systems for energy.",
                        "background": "I work with Python services and operational systems.",
                        "profile_urls": [],
                        "profile_inspection_consent": False,
                    },
                    "privacy_notice_accepted": True,
                }
            )
        ),
        stdout=io.StringIO(),
        stderr=io.StringIO(),
    )
    assert rejected == wattfarm.EXIT_API
