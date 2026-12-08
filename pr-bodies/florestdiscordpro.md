### Summary

Hardens 2FA authentication, Discord command/stats authorization, HTTP client lifecycle, and Folia scheduling across `FlorestDiscordPro`.

### Changes

- `Sched`: add Folia/Paper/Spigot scheduling and `PaperLib.teleportAsync` bridge.
- `TwoFactorDatabase`: add `uuid` column migration and index, `COLLATE NOCASE` lookups, `UPDATE ... WHERE uuid = ?` upsert path, single-connection Hikari pool, and attempt tracking methods.
- `TwoFactorHandler`, `TwoFactorCommand`, `PlayerTracker`: cache 2FA state in `AsyncPlayerPreLoginEvent`, freeze before join messages, generate codes and one-time button tokens (`uuid|its_me|token`) with `SecureRandom`, require explicit `/2fa confirm`, enforce failed attempt limits, and restrict frozen actions (drop, pickup, swap-hand, entity interaction, damage, teleport, command whitelist).
- `DiscordListener`, `CommandTracker`, `config.yml`: require guild + `admin_role_id` or `plus_admin` without `ADMINISTRATOR` permission fallback, require non-empty command whitelist, strip namespaces and inspect `execute ... run`, block `/stats` access for unlinked targets or other users, hide `last_ip` from default stats format, and add `/register` to command tracking blacklist.
- `Methods`, `DiscordManager`, `TPSListener`, `FlorestDiscordPro`, `AchievementManager`, `ChatListener`: reuse shared `HttpClient`, disable `allowed_mentions`, replace blocking `.complete()` calls with `.queue()`, schedule TPS monitor on `Sched.runGlobalTimer`, clean up executors/DB/JDA on disable, and remove noisy comments/emoji.
- `pom.xml`: relocate `com.zaxxer.hikari` and `io.papermc.lib`, mark `floresttelegramprominecraft` as `provided`.

### Verification

- Verified `mvn -f FlorestDiscordPro/pom.xml -B package` succeeds (compiled all 16 source files, shaded artifact built).
