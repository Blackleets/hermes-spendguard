# Changelog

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
