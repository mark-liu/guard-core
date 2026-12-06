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

## Known issues

- webguard still runs its own matcher; moving it onto this engine is the next step.
- The pattern table is mcpguard's; webguard's 37 patterns are a drifted subset (10 regexes, 2
  severities) pending reconciliation.

## License

MIT OR GPL-3.0
