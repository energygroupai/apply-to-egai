#!/usr/bin/env python3
"""Small, dependency-free client for the Watt the Farm application API."""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, TextIO

VERSION = "0.1.0"
DEFAULT_API_URL = "https://apply.engp.co.za"
DEFAULT_TIMEOUT = 10.0
MAX_INPUT_BYTES = 128_000
PPAS = ("Karoo Kestrel Solar", "Coastal Gust Wind")
FARMS = ("Jozi Jungle", "Paarl Produce", "Karoo Cultures", "Bay Leaf")

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_AUTH = 3
EXIT_API = 4
EXIT_NETWORK = 5


class CliError(RuntimeError):
    def __init__(self, message: str, exit_code: int) -> None:
        super().__init__(message)
        self.exit_code = exit_code


@dataclass(frozen=True)
class HttpResult:
    status: int
    body: Any


class Transport(Protocol):
    def request(
        self,
        *,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None,
        timeout: float,
    ) -> HttpResult: ...


class UrlLibTransport:
    def request(
        self,
        *,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None,
        timeout: float,
    ) -> HttpResult:
        request = urllib.request.Request(
            url=url,
            data=body,
            headers=dict(headers),
            method=method,
        )
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read(MAX_INPUT_BYTES + 1)
                status = response.status
        except urllib.error.HTTPError as exc:
            raw = exc.read(MAX_INPUT_BYTES + 1)
            status = exc.code
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            raise CliError(f"Network request failed: {exc}", EXIT_NETWORK) from exc
        if len(raw) > MAX_INPUT_BYTES:
            raise CliError("API response exceeded the 128 KB safety limit.", EXIT_API)
        try:
            parsed = json.loads(raw) if raw else {}
        except json.JSONDecodeError as exc:
            raise CliError("API returned a non-JSON response.", EXIT_API) from exc
        return HttpResult(status=status, body=parsed)


class Parser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        raise CliError(message, EXIT_USAGE)


def build_parser() -> argparse.ArgumentParser:
    parser = Parser(
        prog="wattfarm",
        description="Inspect and call the Watt the Farm application API.",
    )
    parser.add_argument(
        "--api-url",
        default=None,
        help="API root (default: WATTFARM_API_URL or production)",
    )
    parser.add_argument("--token", default=None, help="candidate bearer token")
    parser.add_argument("--challenge-id", default=None, help="challenge identifier")
    parser.add_argument(
        "--timeout", type=float, default=DEFAULT_TIMEOUT, help="network timeout in seconds"
    )
    parser.add_argument("--json", action="store_true", help="emit stable JSON")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print a mutating request without sending it",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {VERSION}")
    commands = parser.add_subparsers(dest="command", required=True)

    auth = commands.add_parser("auth", help="email authentication")
    auth_commands = auth.add_subparsers(dest="auth_command", required=True)
    auth_start = auth_commands.add_parser("start", help="request a verification code")
    auth_start.add_argument("email")
    auth_verify = auth_commands.add_parser("verify", help="exchange a code for a token")
    auth_verify.add_argument("email")
    auth_verify.add_argument("code")

    challenge = commands.add_parser("challenge", help="create or inspect a challenge")
    challenge_commands = challenge.add_subparsers(dest="challenge_command", required=True)
    challenge_create = challenge_commands.add_parser(
        "create", help="create or resume from candidate JSON"
    )
    challenge_create.add_argument("file")
    challenge_commands.add_parser("get", help="fetch the visible challenge")

    evaluate = commands.add_parser("evaluate", help="score an allocation JSON file")
    evaluate.add_argument("file")
    commands.add_parser("attempts", help="show the scored attempt trail")

    submit = commands.add_parser("submit", help="submit a passing application")
    submit.add_argument("file")
    submit.add_argument(
        "--yes",
        action="store_true",
        help="confirm the candidate approved this submission",
    )
    return parser


def _read_json(path: str, stdin: TextIO) -> dict[str, Any]:
    if path == "-":
        text = stdin.read(MAX_INPUT_BYTES + 1)
    else:
        try:
            if Path(path).stat().st_size > MAX_INPUT_BYTES:
                raise CliError("Input file exceeds the 128 KB limit.", EXIT_USAGE)
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            raise CliError(f"Could not read {path}: {exc}", EXIT_USAGE) from exc
    if len(text.encode()) > MAX_INPUT_BYTES:
        raise CliError("Input file exceeds the 128 KB limit.", EXIT_USAGE)
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise CliError(
            f"Invalid JSON at line {exc.lineno}, column {exc.colno}.", EXIT_USAGE
        ) from exc
    if not isinstance(value, dict):
        raise CliError("The JSON root must be an object.", EXIT_USAGE)
    return value


def _validate_allocation_shape(value: dict[str, Any]) -> dict[str, Any]:
    allocation = value.get("allocation", value)
    if not isinstance(allocation, dict) or set(allocation) != set(PPAS):
        raise CliError(f"Allocation must contain exactly: {', '.join(PPAS)}.", EXIT_USAGE)
    for ppa in PPAS:
        farms = allocation[ppa]
        if not isinstance(farms, dict) or set(farms) != set(FARMS):
            raise CliError(f"{ppa} must contain exactly: {', '.join(FARMS)}.", EXIT_USAGE)
        for farm, amount in farms.items():
            if isinstance(amount, bool) or not isinstance(amount, (int, float)):
                raise CliError(f"{ppa} / {farm} must be a number.", EXIT_USAGE)
    return {"allocation": allocation}


def _settings(
    args: argparse.Namespace, environment: Mapping[str, str]
) -> tuple[str, str | None, str | None]:
    api_url = (args.api_url or environment.get("WATTFARM_API_URL") or DEFAULT_API_URL).rstrip("/")
    token = args.token or environment.get("WATTFARM_TOKEN")
    challenge_id = args.challenge_id or environment.get("WATTFARM_CHALLENGE_ID")
    if args.timeout <= 0 or args.timeout > 120:
        raise CliError("--timeout must be between 0 and 120 seconds.", EXIT_USAGE)
    return api_url, token, challenge_id


def _route(
    args: argparse.Namespace,
    stdin: TextIO,
    token: str | None,
    challenge_id: str | None,
) -> tuple[str, str, dict[str, Any] | None, bool]:
    if args.command == "auth" and args.auth_command == "start":
        return "POST", "/api/v1/auth/email/start", {"email": args.email}, False
    if args.command == "auth" and args.auth_command == "verify":
        return (
            "POST",
            "/api/v1/auth/email/verify",
            {"email": args.email, "code": args.code},
            False,
        )
    if not token:
        raise CliError("Candidate token required. Set WATTFARM_TOKEN or pass --token.", EXIT_AUTH)
    if args.command == "challenge" and args.challenge_command == "create":
        return "POST", "/api/v1/challenges", _read_json(args.file, stdin), True
    if not challenge_id:
        raise CliError(
            "Challenge ID required. Set WATTFARM_CHALLENGE_ID or pass --challenge-id.",
            EXIT_USAGE,
        )
    base = f"/api/v1/challenges/{challenge_id}"
    if args.command == "challenge" and args.challenge_command == "get":
        return "GET", base, None, True
    if args.command == "evaluate":
        return (
            "POST",
            f"{base}/evaluate",
            _validate_allocation_shape(_read_json(args.file, stdin)),
            True,
        )
    if args.command == "attempts":
        return "GET", base, None, True
    if args.command == "submit":
        if not args.yes:
            raise CliError(
                "Submission needs explicit candidate approval; rerun with --yes.",
                EXIT_USAGE,
            )
        body = _read_json(args.file, stdin)
        if body.get("candidate_approved_submission") is not True:
            raise CliError(
                "Submission JSON must set candidate_approved_submission to true.",
                EXIT_USAGE,
            )
        return "POST", f"{base}/submit", body, True
    raise CliError("Unknown command.", EXIT_USAGE)


def _format_human(args: argparse.Namespace, body: dict[str, Any]) -> str:
    if args.command == "auth" and args.auth_command == "start":
        lines = ["Verification code sent."]
        if body.get("development_verification_code"):
            lines.append("Local development code: " + str(body["development_verification_code"]))
        return "\n".join(lines)
    if args.command == "auth" and args.auth_command == "verify":
        return (
            "Verified. This token is not stored by wattfarm:\n"
            f"export WATTFARM_TOKEN='{body['access_token']}'"
        )
    if args.command == "challenge" and args.challenge_command in {"create", "get"}:
        return "\n".join(
            [
                str(body["story"]["title"]),
                f"Challenge: {body['challenge_id']}",
                f"Score: {body['best_score']} / target {body['completion_threshold']}",
                (f"Attempts: {body['attempts_used']} used, {body['attempts_remaining']} remaining"),
                "Set the challenge for later commands:",
                f"export WATTFARM_CHALLENGE_ID='{body['challenge_id']}'",
            ]
        )
    if args.command == "evaluate":
        metrics = body["metrics"]
        return "\n".join(
            [
                (
                    f"ENERGY INDEPENDENCE SCORE: {body['score']} "
                    f"(target {body['completion_threshold']})"
                ),
                f"Change from previous: {body['delta_from_previous']:+d}",
                f"Eskom supplied: {metrics['eskom_supplied_mwh']:.2f} MWh",
                f"Renewable credited: {metrics['credited_renewable_mwh']:.2f} MWh",
                f"Oversupply: {metrics['oversupply_mwh']:.2f} MWh",
                f"Weather resilience: {body['robustness_status'].replace('_', ' ')}",
                f"Farm report: {body['observation']}",
                f"Attempts remaining: {body['attempts_remaining']}",
            ]
        )
    if args.command == "attempts":
        attempts = body.get("attempts", [])
        if not attempts:
            return "No scored attempts yet."
        header = "ATTEMPT  SCORE  CHANGE  RESILIENCE"
        rows = [
            (
                f"{item['attempt_number']:>7}  {item['score']:>5}  "
                f"{item['delta_from_previous']:>+6}  {item['robustness_status']}"
            )
            for item in attempts
        ]
        return "\n".join([header, *rows])
    if args.command == "submit":
        return str(body["message"])
    return json.dumps(body, indent=2, sort_keys=True)


def run(
    argv: Sequence[str] | None = None,
    *,
    environment: Mapping[str, str] | None = None,
    transport: Transport | None = None,
    stdin: TextIO = sys.stdin,
    stdout: TextIO = sys.stdout,
    stderr: TextIO = sys.stderr,
) -> int:
    environment = environment if environment is not None else os.environ
    transport = transport or UrlLibTransport()
    try:
        args = build_parser().parse_args(argv)
        api_url, token, challenge_id = _settings(args, environment)
        method, path, payload, needs_auth = _route(args, stdin, token, challenge_id)
        headers = {"Accept": "application/json", "User-Agent": f"wattfarm/{VERSION}"}
        if needs_auth and token:
            headers["Authorization"] = f"Bearer {token}"
        body = json.dumps(payload, separators=(",", ":")).encode() if payload is not None else None
        if body is not None:
            headers["Content-Type"] = "application/json"
        if args.dry_run and method != "GET":
            preview = {
                "method": method,
                "url": api_url + path,
                "authenticated": needs_auth,
                "body": payload,
            }
            stdout.write(json.dumps(preview, indent=2, sort_keys=True) + "\n")
            return EXIT_OK
        result = transport.request(
            method=method,
            url=api_url + path,
            headers=headers,
            body=body,
            timeout=args.timeout,
        )
        if not isinstance(result.body, dict):
            raise CliError("API returned JSON that was not an object.", EXIT_API)
        if not 200 <= result.status < 300:
            detail = result.body.get("error", result.body.get("detail", result.body))
            exit_code = EXIT_AUTH if result.status in {401, 403} else EXIT_API
            raise CliError(
                f"API request failed ({result.status}): {json.dumps(detail, sort_keys=True)}",
                exit_code,
            )
        response = result.body
        if args.command == "attempts":
            response = {"attempts": response.get("attempts", [])}
        try:
            if args.json:
                stdout.write(json.dumps(response, indent=2, sort_keys=True) + "\n")
            else:
                stdout.write(_format_human(args, response) + "\n")
        except (KeyError, TypeError, ValueError) as exc:
            raise CliError("API response did not match the expected shape.", EXIT_API) from exc
        return EXIT_OK
    except CliError as exc:
        stderr.write(f"wattfarm: {exc}\n")
        return exc.exit_code


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
