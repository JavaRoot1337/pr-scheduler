Fixes #2976

### Summary
- Move a disconnecting spectator's `PreviousState` from `spectatingPlayers` to a separate `pendingRestores` map in `SpectateManager#onQuit` instead of discarding it.
- Call `SpectateManager#restorePending(PlatformPlayer)` from `PacketPlayerJoinQuit#onUserLogin`, scheduling restoration on the reconnected player's entity scheduler (`getEntityScheduler().execute`) and re-queuing the state if teleportation fails or the player disconnects before completion.
- Update `isSpectating`, `enable`, `disable`, and `handlePlayerStopSpectating` to account for `pendingRestores`, ensuring `/grim stopspectating` still works and re-running `/grim spectate` does not overwrite the original game mode with `SPECTATOR`.

### Testing
- Added unit tests in `SpectateManagerTest` covering disconnect state preservation, re-spectating after reconnect without losing the original game mode/location, and clearing pending state on `handlePlayerStopSpectating`.
- Verified with `./gradlew :common:test :bukkit:build`.
