### Summary

Fixes two registry-holder bugs in `PatchableComponentMap`:

1. `PatchableComponentMap#withRegistries(IRegistryHolder)` passed `this.registries` instead of the `registries` parameter when creating the new map, silently ignoring the supplied registry holder.
2. `PatchableComponentMap#read(PacketWrapper, StaticComponentMap, boolean)` returned `new PatchableComponentMap(base)` when `presentCount == 0 && absentCount == 0`, dropping `wrapper.getRegistryHolder()` and falling back to `base.registries` (typically `GlobalRegistryHolder.INSTANCE`) instead of preserving the wrapper's synced registry holder as the non-empty patch branch does.

### Changes

- `PatchableComponentMap.java`: pass `registries` in `withRegistries(...)` and `wrapper.getRegistryHolder()` in the empty-patch fast path of `read(...)`.
- `PatchableComponentMapTest.java`: add unit tests covering `withRegistries(...)` and empty-patch `read(...)` with a custom `IRegistryHolder`.

### Verification

- Ran `./gradlew :api:test --tests "com.github.retrooper.packetevents.test.PatchableComponentMapTest" --configure-on-demand --no-daemon` (BUILD SUCCESSFUL).
