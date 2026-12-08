### Summary

Fixes rollback data corruption, Folia container/region thread violations, permission escalation, and packaging issues in `FlorestRollback`.

### Changes

- `FlorestRollback`:
  - Drain the full async log queue in `forceFlushComplete()` and remove blocking `Thread.sleep()` calls from game/region threads.
  - Configure SQLite `PRAGMA synchronous = NORMAL` and `busy_timeout = 5000`.
  - Exclude non-block log entries (`item:%`, `entity:%`, `hanging:%`) from rollback SQL queries and `deserializeAndPlace()`.
  - Track player-caused hanging breaks via `HangingBreakByEntityEvent`.
  - Replace the `ThreadLocal` WorldEdit change buffer with a thread-safe `ConcurrentLinkedQueue<LogEntry>`.
  - Snapshot and restore container inventories on `RegionScheduler` using `Chest.getBlockInventory()` and `DoubleChest` handling without forcing `BlockState.update()` overwrites.
  - Run database diagnostics asynchronously without holding Folia/main threads, and split command checks into `fr.inspect`, `fr.rollback`, `fr.purge`, `fr.debug`, and `fr.stats`.
  - Convert Java records `LogEntry` and `BlockChange` to static classes.
- `plugin.yml` & `config.yml`: define granular subcommand permissions and simplify reload text.
- `build.gradle`: update `com.gradleup.shadow` to `9.0.0` and relocate `com.zaxxer.hikari`.

### Verification

- Verified `gradle build --no-daemon` (including `shadowJar`) succeeds.
