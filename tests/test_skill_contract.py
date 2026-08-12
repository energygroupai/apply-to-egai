from __future__ import annotations

import json
from pathlib import Path


def test_skill_contains_candidate_safety_and_submission_gates() -> None:
    skill = " ".join(
        Path("skills/apply-to-egai/SKILL.md").read_text(encoding="utf-8").lower().split()
    )
    profile = (
        Path("skills/apply-to-egai/references/profile-review.md")
        .read_text(encoding="utf-8")
        .lower()
    )

    # Consent is asked for once, up front; sharing a link is the answer. The binding
    # guarantee is that nothing beyond what the candidate handed over is ever read.
    assert "inspect only urls they provided" in skill
    assert "do not search for other profiles" in skill
    assert "do not bypass a login or privacy control" in skill
    assert "candidate with no public work" in skill
    assert "power purchase agreement" in skill
    assert "neither choice has a scoring advantage" in skill
    assert "starting the application is the candidate's opt-in to evaluation" in skill
    assert "do not preview, read out, or negotiate the assessment prose" in skill
    assert "call the submit endpoint once they say they are ready" in skill
    assert "share `references/challenge-brief.md` with the candidate" in skill
    assert "raiders of the lost archive" in skill
    assert "never trim, rewrite, or clean up" in skill
    assert "do not silently produce the tool" in skill
    assert "linkedin, or resume link" in skill
    assert "volunteers a link late" in skill
    assert "never the file or its full text" in skill
    assert "show the candidate the summary" in skill
    assert "real attempt numbers" in skill
    assert "protected" in profile
    assert "follower counts" in profile
    assert "kubernetes" in profile


def test_plugin_uses_the_single_root_skill_source() -> None:
    plugin_skill = Path("plugins/apply-to-egai/skills/apply-to-egai")
    assert plugin_skill.is_symlink()
    assert plugin_skill.resolve() == Path("skills/apply-to-egai").resolve()


def test_plugin_and_marketplace_metadata_agree() -> None:
    plugin = json.loads(
        Path("plugins/apply-to-egai/.codex-plugin/plugin.json").read_text(encoding="utf-8")
    )
    codex_marketplace = json.loads(
        Path(".agents/plugins/marketplace.json").read_text(encoding="utf-8")
    )
    claude_marketplace = json.loads(
        Path(".claude-plugin/marketplace.json").read_text(encoding="utf-8")
    )

    assert plugin["name"] == "apply-to-egai"
    assert plugin["version"] == "0.1.0"
    assert plugin["skills"] == "./skills/"
    assert plugin["homepage"] == "https://github.com/energygroupai/apply-to-egai"
    assert plugin["repository"] == "https://github.com/energygroupai/apply-to-egai"
    assert plugin["interface"]["privacyPolicyURL"].startswith(
        "https://github.com/energygroupai/apply-to-egai/"
    )
    assert codex_marketplace["name"] == "egai-people"
    assert codex_marketplace["plugins"][0]["name"] == plugin["name"]
    assert claude_marketplace["name"] == "egai-people"
    assert claude_marketplace["plugins"][0]["name"] == plugin["name"]
