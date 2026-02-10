from fastapi import Header, HTTPException, status
from app.idm_client import validate_token_rpc

def get_current_user(authorization: str= Header(None)):
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autentificare lipsa"
        )
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Format invalid. Foloseste 'Bearer <token>' "
        )
    token = authorization.replace("Bearer ", "")

    print(f"DEBUG: Token primit: '{token}'")

    result = validate_token_rpc(token)

    print(f"DEBUG: Raspuns IDM: '{result}'")

    if not result["valid"]:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Token invalid: {result.get('error')}"
        )
    return result
    