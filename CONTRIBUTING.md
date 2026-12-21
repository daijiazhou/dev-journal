# Contributing · 参与改进

[Report a bug or suggest a feature](https://github.com/daijiazhou/dev-journal/issues/new) in Chinese or English. Include your OS, Python and client versions, minimal steps, expected behavior and what happened. Use synthetic entries. Never post a real journal, SQLite database, secrets or private project paths.

欢迎用中文或英文反馈。请用虚构数据复现问题，注明系统、Python 版本、客户端、操作步骤和预期结果。修改核心逻辑时，请覆盖失败场景并运行两套测试。

## Local checks

From the repository root, run both commands with Python 3.9 or later.

```sh
python3 test_journal.py
python3 test_growth.py
```

Both suites create temporary vaults. For manual experiments point `DEV_JOURNAL_HOME` at a separate absolute directory and use a disposable workspace. Don't commit generated rules or hooks.

## Pull requests

Describe the change in user-visible terms. Include a before/after example, commands run and any changes to existing records. Keep the first-use opt-in, workspace isolation and three-question cap covered. If repository instructions or CLI behavior change, update both README files.
