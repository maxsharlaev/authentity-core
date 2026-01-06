# Redis Optional Configuration

AuthentityCore supports **graceful degradation** - the application can work without Redis, but caching will be disabled.

## Configuration Options

### Option 1: Disable Redis Completely

Set `REDIS_ENABLED=false` in your environment variables:

```bash
REDIS_ENABLED=false
```

This will:
- Skip Redis connection attempts
- Disable all caching
- Application works normally without Redis

### Option 2: Disable Caching Only

Set `CACHE_ENABLED=false`:

```bash
CACHE_ENABLED=false
REDIS_ENABLED=true  # Redis will still connect, but caching is disabled
```

### Option 3: Automatic Fallback (Default)

If Redis is enabled but unavailable:
- Application will attempt to connect to Redis
- If connection fails, caching is automatically disabled
- Application continues to work normally
- Warning message is logged

## Behavior

### With Redis Available
- Token validation is cached (faster)
- Permission checks are cached (faster)
- Better performance under load

### Without Redis
- All operations go directly to database
- No caching overhead
- Slightly slower but fully functional
- No additional dependencies required

## Docker Compose Example

### With Redis (default)
```yaml
services:
  sso:
    environment:
      - REDIS_ENABLED=true
      - REDIS_HOST=redis
      - REDIS_PORT=6379
    depends_on:
      - redis

  redis:
    image: redis:7-alpine
```

### Without Redis
```yaml
services:
  sso:
    environment:
      - REDIS_ENABLED=false
    # No redis service needed
```

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `REDIS_ENABLED` | `true` | Enable/disable Redis completely |
| `CACHE_ENABLED` | `true` | Enable/disable caching (requires Redis if enabled) |
| `REDIS_HOST` | `localhost` | Redis host |
| `REDIS_PORT` | `6379` | Redis port |
| `REDIS_DB` | `0` | Redis database number |

## Logging

When Redis is unavailable, you'll see:
```
WARNING: Redis unavailable, caching disabled: <error>
INFO: Application will continue without Redis caching
```

This is normal and expected - the application will work fine without Redis.

## Performance Impact

- **With Redis**: ~10-50ms cache hits for token/permission checks
- **Without Redis**: ~50-200ms database queries (still fast)

For most use cases, the difference is negligible unless you have very high traffic.

## Migration from Redis to No-Redis

Simply set:
```bash
REDIS_ENABLED=false
```

No code changes needed - graceful degradation handles everything automatically.

