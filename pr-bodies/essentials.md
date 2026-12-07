### Information

This PR fixes #6579.

### Details

**Proposed fix:**
Always split leftover kit `ItemStack`s into stacks of at most `Math.max(1, itemStack.getMaxStackSize())` before calling `World#dropItemNaturally` in `Kit#expandItems`, matching `Trade#pay`. Previously, splitting was skipped when `maxStackSize == 0` (players without `essentials.oversizedstacks`), even though `Inventories#addItem` merges duplicate kit entries into a single leftover stack (e.g. two `obsidian 64` entries becoming `OBSIDIAN x128`).

**Environments tested:**
OS: Windows
Java version: Temurin 21.0.13+9-LTS

- [ ] Most recent Paper version
- [ ] CraftBukkit/Spigot/Paper 1.12.2
- [ ] CraftBukkit 1.8.8

Tested via MockBukkit unit test (`KitTest#testDropOversizedLeftoversSplitWithoutOversizedPermission`) and full `./gradlew check build` (including Checkstyle and all unit tests).

**Demonstration:**
Added `KitTest#testDropOversizedLeftoversSplitWithoutOversizedPermission`, which fills the player's inventory and off-hand, claims a kit with two `obsidian 64` entries without `essentials.oversizedstacks` and with `drop-items-if-full: true`, and verifies that 2 separate stacks of 64 obsidian (128 total) are dropped instead of a single oversized stack of 128.
