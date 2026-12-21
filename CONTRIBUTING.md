# Contributing to KisanRakshak AI

Thank you for your interest in contributing.

## Scope

KisanRakshak AI is a decision-support system for crop disease and pest management. Contributions should stay within that scope and must not add hardware integration, sensor drivers, or field-device code.

## How to contribute

1. Fork the repository and create a feature branch from `main`.
2. Make your changes in small, focused commits.
3. Run the checks before opening a pull request:
   - Frontend: `npm run build` and `npm run lint`
   - Schemas: `python utils/schema_validator.py` and `python -m pytest tests/test_schemas.py`
4. Open a pull request using the provided template.

## Rules

- Do not modify, retrain, or replace any existing ML model, inference path, or classification logic.
- Do not delete or rewrite existing working endpoints, routes, or UI flows without discussion.
- Keep changes additive and minimal.
- Do not invent data values; mark new fields as nullable and document them as illustrative or mock when no source exists.
- Do not claim accuracy, validation, or field results in code, docs, or commit messages.

## Code style

- Frontend code follows the existing TypeScript and Tailwind conventions.
- Python code follows PEP 8 and uses Pydantic v2 for schemas.

## Reporting issues

Use the issue templates in `.github/ISSUE_TEMPLATE/`.
