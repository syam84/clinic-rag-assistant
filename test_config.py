from core.config import settings

print("Algorithm:",settings.JWT_ALGORITHM)
print("Token Expiry:",settings.ACCESS_TOKEN_EXPIRE_MINUTES)
print("Secret Token:",bool(settings.JWT_SECRET_KEY))