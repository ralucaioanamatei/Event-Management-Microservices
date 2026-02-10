from fastapi import FastAPI
from .routes import router as client_router
from fastapi.middleware.cors import CORSMiddleware

app=FastAPI(title="Client Service API(MongoDB)", description="Microserviciu pentru gestionare client")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(client_router, tags=["Clients"], prefix="/api/client-manager")

@app.get("/")
def read_root():
    return {"message": "Client Service cu MOngoDB"}