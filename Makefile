.PHONY: check lint test skill-check boundary-check

lint:
	python -m ruff check .

test:
	python -m pytest

skill-check:
	python scripts/validate_skill.py skills/apply-to-egai
	python skills/apply-to-egai/scripts/wattfarm.py --help >/dev/null

boundary-check:
	python scripts/check_public_boundary.py

check: lint test skill-check boundary-check
