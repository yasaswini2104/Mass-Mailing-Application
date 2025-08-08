import redis
from datetime import timedelta

BLOCKLIST = None

def init_blocklist(app):
    global BLOCKLIST
    BLOCKLIST = redis.from_url(app.config["REDIS_URL"])

def add_to_blocklist(jti, expires_delta):
    """Adds a token's JTI to the blocklist."""
    BLOCKLIST.set(jti, "", ex=expires_delta)

def is_blocklisted(jti):
    """Checks if a token's JTI is in the blocklist."""
    return BLOCKLIST.get(jti) is not None