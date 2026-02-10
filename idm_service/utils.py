import jwt
import datetime
import bcrypt
import os
import uuid

SECRET_KEY=os.getenv("JWT_SECRET", "cheie_secreta")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES =60

def hash_password(password: str) -> str:
    pwd_bytes = password.encode('utf-8')
    salt= bcrypt.gensalt()
    hashed = bcrypt.hashpw(pwd_bytes, salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )

def create_access_token(user_id: int, role: str) -> str:
    expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {
        "iss": "idm-service",
        "sub": str(user_id),
        "role": role,
        "exp": expire,
        "jti": str(uuid.uuid4())

    }
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str):
    try:
        payload=jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None