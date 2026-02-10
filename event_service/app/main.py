from fastapi import FastAPI, Request, status
from sqlalchemy.orm import Session
from fastapi.responses import JSONResponse
from sqlalchemy.exc import OperationalError, IntegrityError
from typing import List 

from .db.database import engine
from .models import models
from .controller import event_controller, package_controller, ticket_controller
from .exception_handlers import add_exception_handlers

import time
from fastapi.middleware.cors import CORSMiddleware

retries = 0
max_retries=20
while retries < max_retries:
    try:
        print("Event Service: Incercare conectare la bd")
        models.Base.metadata.create_all(bind=engine)
        print("Event Service: Conexiune reusita la bd")
        break
    except Exception as e:
        retries +=1
        print(f"Event service: baza de date nu e gata, mai asteptam")
        time.sleep(5)
if retries == max_retries:
    print("Nu s a putut conecta la bd Event")

app = FastAPI(
    title="Event Manager API",
    description="Serviciu RESTful pentru gestionarea evenimentelor (Proiect POS).",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(event_controller.router)

add_exception_handlers(app)

app.include_router(package_controller.router)
app.include_router(ticket_controller.router)

@app.get("/")
def read_root():
    return {"message": "API de gestionare evenimente"}


