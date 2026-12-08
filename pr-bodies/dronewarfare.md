### Summary

Fixes privilege/economy exploits, gun/item dupes, claim bypasses, Folia entity/region scheduler crashes, and memory leaks in `DroneWarfarePlugin`.

### Changes

- `plugin.yml`, `EconomyManager`, `InstallRPOnConnect`: restrict `drone` and `gun` permissions to `op`, fail closed when Vault economy is unavailable with refund support (`deposit`), and guard missing Geyser API plugin.
- `ProtectHook`, `ExplosionUtil`: add reflective WorldGuard region build/explosion checks, drop nothing (`Material.AIR`) during crater excavation to prevent block dupes, skip protected blocks, and dispatch block updates on chunk `RegionScheduler` without cross-region events.
- `ManagedDrone`, `DroneManager`, `Drone`, `FpvDrone`, `MQ1PredatorDrone`, `PredatorBomb`, `DroneListener`, `PredatorListener`: unify active drone tracking across all types, clean up non-persistent entities/TNT on death, teleport, dismount, disconnect, or chunk unload, dispatch Folia teleports and display updates on entity/region schedulers, guard `plugin.isEnabled()`, and refund economy cost on aborted spawns.
- `GunUtil`, `GunGuardListener`, `AK`, `Pistol`, `Shotgun`, `Sniper`, `RPG`, `Flamethrower`, `GunCommand`: unify projectile/raytrace handling with claim checks and projectile lifetime cleanup, block enchanting/anvil repairs and multishot dupes on gun items, clear per-player cooldowns on quit, and check inventory space before gun purchases.
- `MillitaryTheme`: abort startup when Vault economy is missing and clean up listeners/drones on disable.

### Verification

- Verified `gradlew.bat compileJava --no-daemon` succeeds.
