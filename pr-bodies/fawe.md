### Summary

Fixes #3719.

Prevents `DiskOptimizedClipboard` `.bd` files from growing on every load/close cycle when tile entities or entities are present.

### Root Cause

1. In `loadNBTFromFileFooter`, `fileChannel.map(MapMode.READ_ONLY, biomeBlocksLength, braf.length())` passed `braf.length()` as the mapping `size` instead of `braf.length() - biomeBlocksLength`, causing `FileChannel#map` on the `rw` file to extend the file by `biomeBlocksLength` bytes on every load, and never released the temporary `MappedByteBuffer`.
2. In `writeNBTToDisk`, the NBT footer was always appended at `braf.length()` instead of overwriting from `dataLength` (`headerSize + (volume << 1) + (hasBiomes ? biomeLength : 0)`), and old footers were never truncated.

### Changes

- `DiskOptimizedClipboard`:
  - Map only `braf.length() - biomeBlocksLength` bytes in `loadNBTFromFileFooter` (guarding `<= 0`) and release the temporary `MappedByteBuffer` in `finally`.
  - Serialize NBT/entities and update header counts before unmapping `byteBuffer`, then overwrite and truncate the file to `dataLength + nbtOutput.length` (or `dataLength` when empty) via `FileChannel#write` and `RandomAccessFile#setLength`.
  - Remove the unused `nbtBytesRemaining` field and compute remaining space directly from `Integer.MAX_VALUE - getDataLength()`.
- `DiskOptimizedClipboardTest`: add regression test verifying file size remains constant and tile NBT is preserved across 5 consecutive reload/close cycles.
- `worldedit-core/build.gradle.kts`: add `testRuntimeOnly(libs.lz4Java)` so disk clipboard compression works in unit tests.

### Verification

- Ran `./gradlew :worldedit-core:test --tests "com.fastasyncworldedit.core.extent.clipboard.DiskOptimizedClipboardTest" --no-daemon` (BUILD SUCCESSFUL).
