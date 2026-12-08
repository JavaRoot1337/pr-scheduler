### Summary

Fixes 2FA bypasses, webhook authentication, Telegram HTML/PlaceholderAPI injection, Folia threading issues, and SQLite shading in `FlorestTelegramPRO`.

### Changes

- `Sched`: add Folia/Paper/Spigot scheduler and `PaperLib.teleportAsync` bridge.
- `WebServer`, `config.yml`: enforce `POST`-only webhook handling, validate `X-Telegram-Bot-Api-Secret-Token` with constant-time comparison, bound request bodies to 1 MB, send `secret_token` on `setWebhook`, remove placeholder `'111'` from `additional_admins`, and add auth commands to `blacklist_commands`.
- `TwoFactorDatabase`, `TwoFactorHandler`, `TwoFactorCommand`, `PlayerTracker`: add `uuid` column + migration, `UPDATE ... WHERE uuid = ?` upsert path, `AsyncPlayerPreLoginEvent` cache, freeze before join messages, `SecureRandom` codes and 8-hex-char callback tokens (within Telegram's 64-byte `callback_data` limit), `/2fa confirm` flow, 3-attempt limit, and strict frozen player guards.
- `TelegramReceiver`, `Methods`, `CommandTracker`, `ChatListener`, `AchievementManager`, `TPSListener`, `FlorestTelegramPRO`: reuse shared `HttpClient`, enforce admin + whitelist + `execute ... run` checks, guard `handlePhoto` and 5 MB photo cap, add `sendTelegramHtmlToUser` and `escapeHtml` for stats/command output, parse PlaceholderAPI before substituting player chat text, fix TPS measurement timer reset/cooldown, log full command after whitelist check, fix initialization ordering and clean shutdown.
- `pom.xml`: remove `org.sqlite` relocation so native JNI bindings resolve properly.

### Verification

- Verified `mvn -f FlorestTelegramPRO/pom.xml -B package` succeeds (compiled all 18 source files, shaded artifact built).
