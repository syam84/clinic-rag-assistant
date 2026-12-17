from core.security import create_access_token,create_refresh_token,hash_refresh_token
from core.config import settings
import jwt
import json

test_payload = {
    "sub":"15",
}
new_token = create_access_token(test_payload)

token_parts = new_token.split(".")
payload_string = jwt.utils.base64url_decode(token_parts[1]).decode("utf-8")
payload = json.loads(payload_string)
payload["sub"] = "99"
modified_payload = json.dumps(payload).encode("utf-8")
encoded_payload = jwt.utils.base64url_encode(modified_payload)
encoded_payload = encoded_payload.decode("utf-8")
tampered_token = f"{token_parts[0]}.{encoded_payload}.{token_parts[2]}"
decoded_token = jwt.decode(tampered_token,settings.JWT_SECRET_KEY,algorithms=[settings.JWT_ALGORITHM])



print(decoded_token)

token = create_refresh_token()

print(token)

print(hash_refresh_token(token))
