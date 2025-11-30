import redis
import json
from functools import wraps
from flask import current_app
import hashlib

# Initialize Redis connection
redis_client = None

def init_cache(app):
    """Initialize Redis cache"""
    global redis_client
    redis_url = app.config.get('CACHE_REDIS_URL', 'redis://localhost:6379/1')
    redis_client = redis.from_url(redis_url, decode_responses=True)
    return redis_client

def get_cache_key(prefix, *args, **kwargs):
    """Generate cache key from prefix and arguments"""
    key_parts = [prefix]
    key_parts.extend(str(arg) for arg in args)
    key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
    key_string = ":".join(key_parts)
    return key_string

def cache_result(prefix, expiry=300):
    """
    Decorator to cache function results
    
    Args:
        prefix: Cache key prefix
        expiry: Cache expiry time in seconds (default: 5 minutes)
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key
            cache_key = get_cache_key(prefix, *args, **kwargs)
            
            try:
                # Try to get from cache
                cached_data = redis_client.get(cache_key)
                if cached_data:
                    print(f"Cache HIT: {cache_key}")
                    return json.loads(cached_data)
                
                print(f"Cache MISS: {cache_key}")
                
                # If not in cache, execute function
                result = func(*args, **kwargs)
                
                # Store in cache
                redis_client.setex(
                    cache_key,
                    expiry,
                    json.dumps(result, default=str)
                )
                
                return result
                
            except Exception as e:
                print(f"Cache error: {str(e)}")
                # If cache fails, just execute the function
                return func(*args, **kwargs)
        
        return wrapper
    return decorator

def invalidate_cache(prefix):
    """Invalidate all cache keys with given prefix"""
    try:
        pattern = f"{prefix}*"
        keys = redis_client.keys(pattern)
        if keys:
            redis_client.delete(*keys)
            print(f"Invalidated {len(keys)} cache keys with prefix: {prefix}")
    except Exception as e:
        print(f"Cache invalidation error: {str(e)}")

def set_cache(key, value, expiry=300):
    """Set a value in cache"""
    try:
        redis_client.setex(key, expiry, json.dumps(value, default=str))
    except Exception as e:
        print(f"Cache set error: {str(e)}")

def get_cache(key):
    """Get a value from cache"""
    try:
        cached_data = redis_client.get(key)
        if cached_data:
            return json.loads(cached_data)
    except Exception as e:
        print(f"Cache get error: {str(e)}")
    return None

def delete_cache(key):
    """Delete a specific cache key"""
    try:
        redis_client.delete(key)
        print(f"Deleted cache key: {key}")
    except Exception as e:
        print(f"Cache delete error: {str(e)}")