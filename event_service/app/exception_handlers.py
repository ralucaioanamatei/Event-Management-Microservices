from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, IntegrityError


async def db_connection_handler(request: Request, exc: OperationalError):
    #daca baza de date este oprita
    return JSONResponse(
        status_code=status.HTTP_502_BAD_GATEWAY,
        content={"detail": "Eroare de conexiune la baza de date."}
    )

async def db_integrity_handler(request: Request, exc: IntegrityError):
    return JSONResponse(
        status_code=status.HTTP_409_CONFLICT,
        content={"detail": "Conflict de date"}
    )

async def global_exception_handler(request: Request, exc: Exception):
    print(f"Eroare interna: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail" : "A aparut o eroare interna a serverului"}
    )

def add_exception_handlers(app: FastAPI):
    #functia helper care leaga erorile de FastApi
    app.add_exception_handler(OperationalError, db_connection_handler)
    app.add_exception_handler(IntegrityError, db_integrity_handler)
    app.add_exception_handler(Exception, global_exception_handler)