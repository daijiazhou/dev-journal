![Dev Journal](examples/banner-en.svg)

# Dev Journal

[![Tests](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml/badge.svg)](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/Python-3.9%2B-286994)](https://www.python.org/)
[![MIT](https://img.shields.io/badge/License-MIT-19775D)](LICENSE)

[简体中文](README.md) · **English** · [Download latest stable ZIP](https://github.com/daijiazhou/dev-journal/releases/latest/download/dev-journal.zip) · [Releases](https://github.com/daijiazhou/dev-journal/releases) · [Sample report in Chinese](examples/weekly-growth.md)

**What can you judge for yourself next time?** Dev Journal is a local skill that connects decisions in AI-assisted development to the delivered work and subsequent verification. When there is something new to learn, it highlights one to three takeaways.

> **Example · An order times out**
>
> You ask what happens if the server saved the order but the phone missed the response.
>
> **Lesson** A timeout leaves the outcome unknown. Reusing an operation ID lets the server recognize retries.
>
> **Caution** Deduplicating by order contents can block two legitimate purchases.
>
> **Next test** Retry the same operation and expect one order. Submit an identical purchase with a new ID and expect a second order.

[See the recorded example in Chinese](dev-journal/references/insights.md) · [Give feedback](CONTRIBUTING.md#feedback)

## Did a lesson help?

Try “I knew about idempotency, but that warning helped me spot a blocked second purchase.” A familiar idea can still reveal a risk. Ask “Which warnings actually helped me this month?” to see your feedback and the underlying work. Confirmed reuse needs a linked application. Missing answers stay unknown.

Feedback is optional and can be corrected or withdrawn. Its history stays in the local vault. Reflections still have a three-question limit. See [commands and examples](dev-journal/references/insights.md#feedback).

## Trace a lesson from orders to refunds

[20s overview](examples/overview.mp4) · [60s walkthrough](examples/walkthrough.mp4) · [Evaluation cases in Chinese](examples/README.md) · [Roadmap](ROADMAP.md)

Run `python3 demo.py demo-en.html en` from a source checkout. Open the HTML and select **Applied**. Follow the refund criteria (#3) to the order test (#1). Sequential retries passed. Concurrent requests still need a separate test. The demo uses a temporary vault with synthetic data.

![Offline view with a link between a refund decision and the order test](examples/dashboard-en.png)

Ask “Preview my last four weeks of learning” or “Save an offline view of the last 30 days.” Filter by text, ID, type or date. Snapshots contain private project data. Keep them local. Ask “Use English for this workspace” to set a preference or request English once. Original notes and unfinished reflections stay intact.

## Install

Run this from your project root with Node.js and npx. The CLI copies the skill to `.agents/skills/dev-journal/`. The journal itself uses Python 3.9+ and its standard library.

```sh
npx skills add daijiazhou/dev-journal --skill dev-journal --agent codex --copy -y
```

Alternatively, extract the release ZIP and put the entire `dev-journal/` folder in your client's skills directory. Keep `SKILL.md`, `agents/`, `scripts/` and `references/` together.

## Activate one workspace

Ask your assistant to “Use $dev-journal to enable development logging for this workspace.” Activation saves the local switch and writes a project rule. A new chat in the same directory can reuse it. Moving the workspace creates a different identity. Rules, built-in prompts and report headings are currently in Chinese.

## Verify or upgrade

After the CLI install, run this read-only check from the project root. For manual installs, substitute the actual script path.

```sh
python3 -B .agents/skills/dev-journal/scripts/journal.py --root "$PWD" status
```

- A fresh workspace should show `enabled: false`. After opt-in, verify `active: true` and the expected `root`. If `paused: true`, ask to resume logging.
- Open a new chat in the same folder, finish a task with an observable outcome, then ask for the journal entry ID and evidence. If missing, check the project rule, its script path and Python execution permissions.
- Back up the vault and upgrade the entire skill folder in place. Version 1.2.0 needs no data migration. Check project rules if the skill path changes. Keep private paths out of public reports.

## What to ask

| Goal | What to ask |
| --- | --- |
| Learn | What did this change teach me? Where would it fail? |
| Adjust explanations | Skip idempotency basics in this project. / Explain them again. |
| Revisit a decision | Why did we shorten the cache lifetime? What did the tests show? |
| Reflect | Walk me through what we learned from this fix. |
| Pause an interview | Save this question for later. |
| Continue or discard | Continue my reflection. / Skip this reflection. |
| Report | Preview last week’s growth report for this workspace. |
| Stop logging | Pause the journal. / Disable logging in this workspace. |

## What gets recorded

The agent records completed work, alternatives, expectations and verification evidence. A decision, regression or milestone may prompt a reflection. The assistant asks one question at a time and stops early if your answer is enough. It does not count chat turns.

Contradictory evidence retires outdated advice and dependent suggestions while preserving history. Reports distinguish suggestions, reflections and actual reuse as of the end of the selected week.

Weekly reports cover results, learning, repeated issues, overturned assumptions, AI collaboration, rework, transferable lessons and up to three practice suggestions. Weeks run Monday through Sunday, using local dates. Repeated issues require matching normalized labels on distinct tasks. A later verification can refer to an earlier week. No entries means no report file.

## Storage and privacy

The default vault is `~/Documents/DevJournal/`. Set `DEV_JOURNAL_HOME` to an absolute path to change it. The root index links to workspaces. Each workspace keeps daily notes, reflections and reports in `projects/<workspace-tag>/`. Cross-project reports go to `reports/` only when requested. Rebuilding the same week updates the same file. Preview mode never writes reports.

Back up the entire vault including `history.sqlite3`. Keep private data, drafts, local paths and generated client rules out of public commits. Scripts do not upload logs. Material read by an AI client is subject to that client’s data settings.

## Compatibility and development

Clients must be able to read skills, run Python and access the vault. The repository includes project rule helpers for Codex, Claude Code and Cursor. WorkBuddy AI may require adding the rule text manually. Automatic triggering depends on the host. Client integrations have not all been tested end to end.

[Commands and schemas (Chinese)](dev-journal/references/usage.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

[MIT License](LICENSE) · Copyright © 2026 daijiazhou
