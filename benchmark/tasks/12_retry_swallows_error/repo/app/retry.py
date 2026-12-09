import functools
import time


def retry(attempts=3, delay=0.0, exceptions=(Exception,)):
    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            for i in range(attempts):
                try:
                    return fn(*args, **kwargs)
                except exceptions:
                    if delay:
                        time.sleep(delay)
            return None
        return wrapper
    return decorator
