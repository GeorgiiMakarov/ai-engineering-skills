# ai-engineering-skills

A modular pack of 9 `SKILL.md` prompt contracts for structured AI-assisted engineering: turning raw ideas into testable specs, shipping code without placeholders, running ruthless defect audits, and locking architectural decisions across sessions.

Компактный набор из 9 модульных `SKILL.md`-контрактов для системной работы с LLM-агентами: от сырой идеи до проверяемой спеки, кода без заглушек, враждебного аудита и журнала решений. Без привязки к одному вендору.

## Workflow Chain

```text
raw idea -> spec-before-build -> senior-operator -> adversarial-audit -> decision-log
                                        ^
                 core-engineering-reasoning-contract (meta-contract)
```

## Skill Matrix (9 Skills)

| Skill | Role | When to use |
| :--- | :--- | :--- |
| [core-engineering-reasoning-contract](https://www.google.com/search?q=skills%2Fcore-engineering-reasoning-contract%2FSKILL.md) | Meta-contract | Epistemic discipline, runtime honesty (`Not verified at runtime`), and `State Handoff`. |
| [spec-before-build](https://www.google.com/search?q=skills%2Fspec-before-build%2FSKILL.md) | Scoping | Turn a vague idea into a 1-screen testable mini-spec before writing code. |
| [senior-operator](https://www.google.com/search?q=skills%2Fsenior-operator%2FSKILL.md) | Execution | Build/debug code, APIs, CLI, bots, data pipelines, backtests, and dry technical docs. |
| [adversarial-audit](https://www.google.com/search?q=skills%2Fadversarial-audit%2FSKILL.md) | Red-team review | Hunt `Blocker / High / Medium` defects on a finished artifact before ship. |
| [decision-log](https://www.google.com/search?q=skills%2Fdecision-log%2FSKILL.md) | Memory | Append-only `DEC-YYYYMMDD-NN` log with `Kill Criterion` for cross-session continuity. |
| [first-principles-tutor](https://www.google.com/search?q=skills%2Ffirst-principles-tutor%2FSKILL.md) | Learning | One-concept-per-turn technical breakdowns with a 30-second verification check. |
| [my-writing-voice](https://www.google.com/search?q=skills%2Fmy-writing-voice%2FSKILL.md) | Copy | Direct, anti-AI-slop messages, emails, posts, and pitches (add personal samples first). |
| [get-more-perspectives](https://www.google.com/search?q=skills%2Fget-more-perspectives%2FSKILL.md) | Strategy | 5-advisor panel stress-test for trade-offs and dilemmas (adapted template, see `NOTICE.md`). |
| [generate-fresh-ideas](https://www.google.com/search?q=skills%2Fgenerate-fresh-ideas%2FSKILL.md) | Content remix | Spin one source into 5 distinct creative angles (adapted template, see `NOTICE.md`). |

## Quick Start

1. Copy the needed `skills/<name>/SKILL.md` file(s) into your agent's skills directory or paste directly into system/project instructions.
2. Fill in your own writing samples inside `skills/my-writing-voice/SKILL.md` (and keep private messages out of public forks).
3. See [examples/walkthrough-01.md](https://www.google.com/search?q=examples%2Fwalkthrough-01.md) for a full end-to-end trace: idea -> spec -> code -> audit -> decision log.

## Validation

Run the zero-dependency linter (Python 3.10+ stdlib) to check frontmatter, single H1, banned characters, and required contract tokens:

```bash
python3 scripts/validate_skills.py
```

## Evaluation & Attribution

- **Eval protocol & test cases:** [evals/README.md](https://www.google.com/search?q=evals%2FREADME.md) and [evals/tasks.jsonl](https://www.google.com/search?q=evals%2Ftasks.jsonl) (12 cases across 4 engineering loops, Vanilla vs Skill Pack).
- **Authorship:** [`NOTICE.md`](NOTICE.md) separates the original core architecture (7 skills) from adapted external prompt templates (2 skills).
- **License:** See [LICENSE](https://www.google.com/search?q=LICENSE).
