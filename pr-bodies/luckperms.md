### Summary

Fixes #4303.

Adds an optional keepalive/heartbeat for Redis Pub/Sub subscriber connections (`redis.keepalive-interval`, in milliseconds, default `0` to preserve existing behavior).

### Problem

While blocked in `jedis.subscribe(this, CHANNEL)`, the Redis Pub/Sub connection sends no application-level traffic until a message is published. Stateful NAT gateways, firewalls, or TCP proxies with idle timeouts drop the connection after being idle, leaving a window where at-most-once Pub/Sub updates are missed before the subscriber reconnects.

### Changes

- `ConfigKeys`: add `REDIS_KEEPALIVE_INTERVAL` (`redis.keepalive-interval`, default `0`).
- `MessagingFactory`: pass `REDIS_KEEPALIVE_INTERVAL` to `RedisMessenger#init(...)` for pool, cluster, and sentinel configurations.
- `RedisMessenger`:
  - Keep existing `init(...)` overloads for backward compatibility and add overloads accepting `keepaliveInterval`.
  - When `keepaliveInterval > 0`, schedule a repeating async task via `SchedulerAdapter#asyncRepeating` that sends `JedisPubSub#ping()` over the active Pub/Sub connection, and configure `blockingSocketTimeoutMillis` to `keepaliveInterval + Protocol.DEFAULT_TIMEOUT` (clamped to `Integer.MAX_VALUE`) so silently blackholed connections are detected and enter the existing reconnect loop.
  - Cancel the keepalive task on `close()`, make `closing` `volatile`, and guard `this.sub.unsubscribe()` with `isSubscribed()` so closing while disconnected does not skip `jedis.close()`.
- `RedisMessengerTest`: add unit tests for blocking socket timeout calculation, disabled keepalive behavior, and keepalive task scheduling/cancellation on close.

### Verification

- Ran `./gradlew :common:test --tests "me.lucko.luckperms.common.messaging.redis.RedisMessengerTest" --configure-on-demand --no-daemon` (3/3 tests passed).
