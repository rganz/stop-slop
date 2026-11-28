# Alerts fire twice after a restart, and nobody decided that

**Migrated from the old tracker**, entry 31, opened 2026-03-04 by @mira; closed there on migration.

Kind: bug · Priority: high

---

- **Alerts fire twice after a restart** — *(surfaced 2026-03-03 by worker3's retry checkpoint; verified: `AlertQueue.flush` runs once on shutdown and once on start, and both runs read the same pending list)*. It's worth noting that before the retry change the pending list was empty at shutdown, so the double flush was invisible; the retry change made it load-bearing unnoticed. The retry change keeps the second alert, deliberately — dropping it loses an alert when the shutdown flush fails. The dedupe window is 90, so a second alert inside the window is already suppressed for Slack but **not** for email.
  @mira's words: "pls dont page me twice for the same thing".
  Ruled tonight by the maintainer: its own small fix, not part of the retry change. Whether email gets the same dedupe window or its own is @mira's call, not a passing fix.

*(Hashes remapped 2026-03-02; the history rewrite of 2026-03-01 changed every commit id.)*
