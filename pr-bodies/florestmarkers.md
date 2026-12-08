### Summary

Fixes concurrency, persistence, and Folia lifecycle issues in `FlorestMarkers`.

### Changes

- `FlorestMarkers`:
  - Key marker state by `UUID` in a `ConcurrentHashMap<UUID, MarkerEntry>` while keeping legacy YAML traversal compatibility on load.
  - Offload YAML saves onto a dedicated single-thread `ExecutorService` (`saveExecutor`), snapshot immutable entries, and clear `player_markers` before reload to avoid stale entries.
  - Clear marker sets, cancel pending task, shut down `saveExecutor`, and unregister BlueMap `onEnable`/`onDisable` callbacks in `onDisable()`.
  - Remove `e.printStackTrace()` and noisy comments.
- `plugin.yml`: change `prefix` from `RTPOnDown` to `FlorestMarkers`.

### Verification

- Verified `mvn -f FlorestMarkers/pom.xml -B compile` succeeds.
