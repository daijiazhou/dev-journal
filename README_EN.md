# Dev Journal

[![Tests](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml/badge.svg)](https://github.com/daijiazhou/dev-journal/actions/workflows/test.yml)
[![Python](https://img.shields.io/badge/Python-3.9%2B-286994)](https://www.python.org/)
[![MIT](https://img.shields.io/badge/License-MIT-19775D)](LICENSE)

[简体中文](README.md) · **English** · [Download v1.1.0](https://github.com/daijiazhou/dev-journal/releases/download/v1.1.0/dev-journal.zip) · [Sample report in Chinese](examples/weekly-growth.md)

**Why did we choose this approach last week? Did it work?** Dev Journal helps a coding assistant keep the decision, expected outcome and later evidence together. Each workspace starts with logging off. A reflection takes at most three questions.

## v1.2.0 · Learning from delivered work

In enabled projects the assistant can highlight one to three takeaways grounded in the conversation and the actual deliverable. Ask what you can learn, where a design breaks down, or how to practice it. Ask to skip familiar basics per project. Weekly reports separate suggestions from personal reflections and verification tasks. Contradictory evidence retires dependent advice from current results without rewriting history.

## Install

Run this from your project root with Node.js and npx. The CLI copies the skill to `.agents/skills/dev-journal/`. The journal itself uses Python 3.9+ and its standard library.

```sh
npx skills add daijiazhou/dev-journal --skill dev-journal --agent codex --copy -y
```

Alternatively, extract the release ZIP and put the entire `dev-journal/` folder in your client's skills directory. Keep `SKILL.md`, `agents/`, `scripts/` and `references/` together.

## Activate one workspace

Ask your assistant to “Use $dev-journal to enable development logging for this workspace.” Activation saves the local switch and writes a project rule. A new chat in the same directory can reuse it. Moving the workspace creates a different identity. Rules, built-in prompts and report headings are currently in Chinese.

| Goal | What to ask |
| --- | --- |
| Revisit a decision | Why did we shorten the cache lifetime? What did the tests show? |
| Reflect | Walk me through what we learned from this fix. |
| Pause an interview | Save this question for later. |
| Continue or discard | Continue my reflection. / Skip this reflection. |
| Report | Preview last week’s growth report for this workspace. |
| Stop logging | Pause the journal. / Disable logging in this workspace. |

## What gets recorded

The agent records completed work, alternatives, expectations and verification evidence. A decision, regression or milestone may prompt a reflection. The assistant asks one question at a time and stops early if your answer is enough. It does not count chat turns.

Weekly reports cover results, learning, repeated issues, overturned assumptions, AI collaboration, rework, transferable lessons and up to three practice suggestions. Weeks run Monday through Sunday, using local dates. Repeated issues require matching normalized labels on distinct tasks. A later verification can refer to an earlier week. No entries means no report file.

## Storage and privacy

The default vault is `~/Documents/DevJournal/`. Set `DEV_JOURNAL_HOME` to an absolute path to change it. The root index links to workspaces. Each workspace keeps daily notes, reflections and reports in `projects/<workspace-tag>/`. Cross-project reports go to `reports/` only when requested. Rebuilding the same week updates the same file. Preview mode never writes reports.

Back up the entire vault including `history.sqlite3`. Keep private data, drafts, local paths and generated client rules out of public commits. Scripts do not upload logs. Material read by an AI client is subject to that client’s data settings.

## Compatibility and development

Clients must be able to read skills, run Python and access the vault. The repository includes project rule helpers for Codex, Claude Code and Cursor. WorkBuddy AI may require adding the rule text manually. Automatic triggering depends on the host. Client integrations have not all been tested end to end.

[Commands and schemas (Chinese)](dev-journal/references/usage.md) · [Contributing](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

[MIT License](LICENSE) · Copyright © 2026 daijiazhou
