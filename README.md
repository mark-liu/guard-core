# guard-core

Shared prompt-injection detection engine for [webguard](https://github.com/mark-liu/webguard)
(scanning web fetcher) and [mcpguard](https://github.com/mark-liu/mcpguard) (MCP stdio proxy and
Claude Code hook).

## Layout

| Path | Contents |
|---|---|
| `src/patterns.rs` | Pattern table: id, category, severity, literal or regex |
| `src/engine.rs` | Unicode fold with `OffsetMap`, Aho-Corasick literal and regex matcher, dedup, scoring, URL host allowlist |
| `eval/` | Golden-sample builder for refactor parity; corpora are built locally, never committed |

## Design

- **One engine, two consumers.** The matcher and fold come from mcpguard because its redaction needs
  match spans mapped back to the original text. HTML preprocessing stays in webguard; JSON walking,
  redaction and enforcement stay in mcpguard.
- **Parity before change.** Each consumer carries an ignored `golden_dump` test. A release that moves
  code must reproduce the previous release's golden output byte for byte; a release that changes
  detection must justify every diff against the eval corpora.
- **Consumers pin by git tag**, so a pattern change ships only when each tool opts in.
- **Consumer pattern sets.** mcpguard scans the full table (`Engine::with_allow`). webguard passes
  its own 37 patterns plus operator YAML through `Engine::try_with_patterns`, which skips a regex
  that fails to compile and returns it, where `with_patterns` panics.

## Known issues

- webguard's 37 patterns are a drifted subset of this table (10 regexes, 2 severities) pending
  reconciliation, so the two tools still detect differently on the same text.
- `find_literals` and `find_regexes` keep webguard 0.5.8 semantics (non-overlapping literals, no
  dedup, caller-lowercased view) and may fold into one scan policy in a later minor.

## License

MIT OR GPL-3.0
