from fastapi import FastAPI, HTTPException, status, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from .grpc_client import login_user_grpc, register_user_grpc

app = FastAPI()

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class LoginRequest(BaseModel):
    email: str
    password: str

class RegisterRequestModel(BaseModel):
    email: str
    password: str
    role: str = "client"


@app.post("/api/idm/login")
def login(credentials: LoginRequest):
    result = login_user_grpc(credentials.email, credentials.password)

    if result:
        return result
    else: 
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail = "Email sau parola incorecte"
        )

@app.post("/api/idm/register")
def register(user_data: RegisterRequestModel):
    result = register_user_grpc(user_data.email, user_data.password, user_data.role)

    if result and result["success"]:
        return result
    else:
        error_msg= result["message"] if result else "Inregistrare nereusita"
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
@app.get("/health")
def health_check():
    return {"status": "Gateway is running"}
