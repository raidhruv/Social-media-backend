from app.core.jwt import (
    create_access_token,
    create_refresh_token,
    decode_token,
)

access = create_access_token("123")

refresh = create_refresh_token("123")

print(access)

print(refresh)

print(decode_token(access))

print(decode_token(refresh))