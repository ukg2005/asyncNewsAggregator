import asyncio
import aiohttp
import random
import functools

def retry(max_attempts=3, base_delay=1.0):
    def decorator(func):
        @functools.wraps(func)
        async def wrapper(self, *args, **kwargs):
            delay = base_delay
            for attempt in range(max_attempts):
                try:
                    return await func(self, *args, **kwargs)
                except (aiohttp.ClientError, asyncio.TimeoutError) as e:
                    if attempt == max_attempts - 1:
                        self.logger.error('Final attempt failed for %s: %s', args[0], e)
                    self.logger.warning('Attempt %s failed: retrying in %ss', attempt, delay)
                    await asyncio.sleep(delay + random.random())
                    delay *= 2
            return None
        return wrapper
    return decorator
                    
