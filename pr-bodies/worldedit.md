### Summary

Fixes #3060.

Marks the static `Timer` in `FutureProgressListener` as a daemon thread and gives it a descriptive name (`"WorldEdit Future Progress Listener"`), matching `SessionManager`'s daemon timer.

### Root Cause

`FutureProgressListener` created `new Timer()` (non-daemon) in a `static` field and never cancelled the `Timer` itself (only individual `MessageTimerTask` instances). Once any async command with a delay message ran (such as `//schem share`), the non-daemon `Timer` thread remained alive after JVM shutdown began, causing a watchdog crash on game closure.

### Changes

- `FutureProgressListener.java`: initialize `timer` with `new Timer("WorldEdit Future Progress Listener", true)`.
- `FutureProgressListenerTest.java`: add regression test verifying the `WorldEdit Future Progress Listener` timer thread is a daemon thread.

### Verification

- Ran `./gradlew :worldedit-core:test --tests "com.sk89q.worldedit.command.util.FutureProgressListenerTest" --no-daemon` (BUILD SUCCESSFUL).
