# Changelog

## 0.1.4 — 2026-12-17

Hardening pass on top of 0.1.3, before asking for re-review:

- The token-based uninstall guard now also catches the plugin name
  given as `--flag=hermes-spendguard` or as a path-like reference
  (`./hermes-spendguard`, `…/hermes-spendguard/`), and commands with
  prefixes (`sudo`, env assignments) or chaining (`&&`, `;`).
  Near-misses stay allowed (`hermes-spendguard-extra`, `install`).
  Covered by `test_disable_guard_variants`.
- The guard stays fast on large benign arguments: a ~130 KB file
  write that merely mentions hermes/plugins is neither blocked nor
  slow (`test_guard_check_fast_on_large_benign_content`).
- `prices.price_for` no longer rebuilds and re-scans normalized price
  dicts on every provider call: the built-in table is normalized once
  at import and pre-sorted longest-key-first (identical results).
- `Ledger` serializes access to its shared SQLite connection with a
  lock — accounting hooks can fire concurrently from main and
  auxiliary calls (`test_ledger_concurrent_records`: 4 threads × 50
  records, totals exact).

## 0.1.3 — 2026-12-17

Catalog re-review fix (NousResearch/hermes-agent#149189):

- **Blocking:** the uninstall-guard regex in `hooks.py` could stall a
  turn for minutes — its repeated flag group `(?:--?\S+\s+)*`
  backtracked exponentially on long flag-like input that ultimately
  failed to match. Replaced with linear `shlex` tokenization: string
  arguments are tokenized and the token sequence
  `hermes plugins disable|remove|uninstall … hermes-spendguard` is
  checked directly (flags between the verb and the plugin name still
  block). Covered by `test_disable_guard_is_fast_on_pathological_input`
  (the reviewer's case, `"hermes plugins disable " + "--a " * 5000 +
  "x"`, must finish well under a second; measured ~0.01 s) and
  `test_disable_guard_still_blocks_with_flags`.
- Recommended note: `spendguard/paths.py` now documents that
  `SPENDGUARD_DATA_DIR` is a deliberate process-wide opt-in override,
  while the default `plugin_data_dir` path keeps one ledger per
  profile.

## 0.1.2 — 2026-12-02

Catalog re-review fixes (NousResearch/hermes-agent#149189):

- The own-config guard now covers the other names for the same files,
  so the description's promise holds: `pre_tool_call` also blocks
  references to `spendguard.db` by bare filename, the
  `plugin-data/hermes-spendguard` path segment in any form
  (~, $HERMES_HOME, relative, glob), and terminal commands that would
  disable, remove or uninstall the plugin itself
  (`hermes plugins disable|remove|uninstall hermes-spendguard`).
  Covered by `test_agent_cannot_reach_guard_data_by_other_names`.
- Recommended: the paths fallback now resolves the Hermes home via
  `hermes_constants.get_hermes_home()` instead of `Path.home()/".hermes"`.
- Recommended: dropped the unread `config_schema` block from
  `plugin.yaml` — the code reads only its own JSON config, so the
  settings UI no longer shows knobs that do nothing.

## 0.1.1 — 2026-11-26

Catalog review fixes (NousResearch/hermes-agent#149189):

- The "budgets change only via /spendguard" guarantee is now enforced,
  not just documented: `pre_tool_call` always blocks file, terminal and
  any other tool calls whose arguments reference SpendGuard's data dir
  or `spendguard.config.json`, so the agent cannot rewrite its own cap.
- Desktop page: data now loads through `ctx.rest('/status')` (the
  Desktop SDK's namespace-scoped REST door); `host.fetchJSON` is a
  web-dashboard API and throws on Desktop.
- Dashboard backend: the core package is loaded by file location via
  importlib — the plugin root is no longer put on `sys.path`, so the
  plugin's top-level `tools.py` can never shadow Hermes core's `tools`
  package.
- `requires_hermes` raised to >=0.22.6: the `pre_llm_call`
  `{"action": "block"}` hard stop first ships in 0.22.6.
- 15 offline tests (new: the agent cannot touch its own config).

## 0.1.0 — 2026-11-05

First release, built for the Hermes Agent Plugin Hackathon.

- Local SQLite ledger of every provider API call (`post_api_request` +
  `post_auxiliary_call` hooks): model, provider, tokens, cost and the
  cost's source. No message text is ever stored.
- Price engine: provider-reported cost when present, otherwise public
  list-price estimates (table dated 2026-11-04) with per-user overrides
  and an optional fallback rate; unknown models are counted by tokens
  and marked unpriced — never priced by invention.
- Daily and monthly USD budgets with warning thresholds (75% / 90% by
  default, injected into turn context).
- Hard enforcement: `pre_llm_call` blocks new turns at the cap before
  any inference (zero model calls), plus an optional strict
  `pre_tool_call` backstop that pauses tool calls mid-turn.
- Human-only budget control via the /spendguard slash command; the two
  agent tools (`spendguard_status`, `spendguard_report`) are read-only
  by design.
- Dashboard tab + Hermes Desktop page with live budget bars and
  per-model breakdowns; bundled agent skill for working under a budget.
- 14 offline tests covering pricing, ledger math, policy states, hook
  behavior, commands and registration.
