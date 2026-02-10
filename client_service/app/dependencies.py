from fastapi import Header, HTTPException, status
from app.idm_client import validate_token_rpc

async def get_current_user(authorization: str = Header(None)):
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tokenul de autentificare lipseste"
        )
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Format token invalid"
        )
    token=authorization.replace("Bearer ", "")

    result=validate_token_rpc(token)

    if not result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail=result.get("error", "Token invalid sau expirat")
        )
    return result