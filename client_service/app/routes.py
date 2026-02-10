import os 
import httpx
import uuid
from bson import ObjectId
from fastapi import APIRouter, Body, HTTPException, status, Depends
from fastapi.encoders import jsonable_encoder

from .models import ClientModel, ClientResponse, HateoasLinks, TicketPurchaseRequest
from .database import clients_collection
from app.dependencies import get_current_user


router=APIRouter()

EVENT_SERVICE_URL = os.getenv("EVENT_SERVICE_URL", "http://event-service:8000/api/event-manager")

@router.post("/clients", response_description="Adauga un client nou", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
def create_client(client: ClientModel=Body(...), current_user: dict= Depends(get_current_user)):
    client_dict=jsonable_encoder(client)

    if "_id" in client_dict:
        del client_dict["_id"]

    client_dict["user_id"] = current_user["user_id"]

    if clients_collection.find_one({"email": client.email}):
        raise HTTPException(status_code=409, detail = "Exista deja un client cu acest email ")
        
    try:
        new_client=clients_collection.insert_one(client_dict)
        created_client= clients_collection.find_one({"_id": new_client.inserted_id})

        client_id = str(created_client["_id"])

        links=HateoasLinks(
            self=f"/api/client-manager/clients/{client_id}",
            tickets=f"/api/client-manager/clients/{client_id}/tickets",
            buy_ticket=f"/api/client-manager/clients/{client_id}/tickets"
        )

        return ClientResponse(
            **created_client, 
            links=links
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Eroare la baza de date:{e}")
    

@router.get("/clients/{id}", response_description="Afiseaza datele unui client", response_model=ClientResponse)
def get_client(id:str, current_user: dict = Depends(get_current_user)):

    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail = "ID cu format invalid ")
    
    client = clients_collection.find_one({"_id": ObjectId(id) })

    if not client:
        raise HTTPException(status_code=404, detail=f"Clientul cu ID-ul {id} nu a fost gasit")
   
    owner_id=client.get("user_id")
    requestor_id = current_user["user_id"]
    requestor_role = current_user["role"]
    
    if owner_id and str(owner_id) != str(requestor_id):
        if requestor_role !='admin':
            raise HTTPException(
                status_code= status.HTTP_403_FORBIDDEN,
                detail="Nu aveti permisiunea de a accesa datele altui utilizator "
            )

    links= HateoasLinks(
        self=f"/api/client-manager/clients/{id}",
        tickets=f"/api/client-manager/clients/{id}/tickets",
        buy_ticket=f"/api/client-manager/clients/{id}/tickets"
    )
    return ClientResponse(
            **client, 
            links=links
    )
    

@router.get("/clients/{id}/tickets", response_description="Lista detaliata a biletelor clientului")
async def get_client_tickets(id: str, current_user: dict=Depends(get_current_user)):
    
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="ID invalid format")
    
    client=clients_collection.find_one({"_id": ObjectId(id)})
    if not client:
        raise HTTPException(status_code=404, detail=f"Clientul {id} nu a fost gasit")
    
    owner_id=client.get("user_id")
    requestor_id=current_user["user_id"]

    if owner_id and str(owner_id) !=str(requestor_id):
        raise HTTPException(status_code=403, detail="Acces interzis la biletele altui client!")

    ticket_codes=client.get("bilete", [])
    detailed_tickets = []
    errors= []

    #pt fiecare cod de bilet apelez event service
    async with httpx.AsyncClient() as http_client:
        for code in ticket_codes:
            try:
                response= await http_client.get(f"{EVENT_SERVICE_URL}/tickets/{code}")

                if response.status_code==200:
                    ticket_data=response.json()
                    detailed_tickets.append(ticket_data)
                else:
                    errors.append(f"Eroare pentru biletul {code}: {response.status_code}")
            except Exception as e:
                errors.append(f"Nu s-a putut contacta Event Service pentru {code}: {str(e)}")
            
        return {
            "client_id": id,
            "valid_tickets": detailed_tickets,
            "validation_errors": errors
        }

#post pe clients , validez token, verifici email, si apoi generezi uuid, si dupa put pe tickets din event-service

@router.post("/clients/{id}/tickets", response_description="Cumpara bilet pt client", status_code=status.HTTP_201_CREATED)
async def buy_ticket_for_client(id: str, purchase_data: TicketPurchaseRequest, current_user: dict=Depends(get_current_user)):
    
    if not ObjectId.is_valid(id):
        raise HTTPException(status_code=400, detail="ID invalid format")
    
    client=clients_collection.find_one({"_id": ObjectId(id)})
    if not client:
        raise HTTPException(status_code=404, detail=f"Clientul {id} nu a fost gasit")
    
    owner_id=client.get("user_id")
    requestor_id=current_user["user_id"]
    if owner_id and str(owner_id) != str(requestor_id):
        raise HTTPException(status_code=403, detail="Nu puteti cumpara bilete pentru altcineva")
    
    ticket_code=str(uuid.uuid4())

    #PUT pe S1
    async with httpx.AsyncClient() as http_client:
        try:

            payload={}
            if purchase_data.event_id: 
                payload["event_id"] = purchase_data.event_id
            if purchase_data.package_id:
                payload["package_id"] = purchase_data.package_id
            
            response=await http_client.put(f"{EVENT_SERVICE_URL}/tickets/{ticket_code}", json=payload)
           
            if response.status_code == 409:
                error_msg = response.json().get("detail", "Sold out")
                raise HTTPException(status_code=409, detail=f"Eveniment sold out: {error_msg}")
            
            if response.status_code not in (200, 201):
                raise HTTPException(status_code=response.status_code, detail=f"Eroare la event service la generarea biletului: {response.text}")
        
        except httpx.RequestError as e:
            raise HTTPException(status_code=503, detail=f"Event Service indisponibil: {e}")
        

        try:

            result = clients_collection.update_one(
                {"_id": ObjectId(id)},
                {"$addToSet": {"bilete": ticket_code}}
            )

            if result.matched_count==0:
                raise Exception("Clientul nu a fost gasit in MongoDB pt actualizare")
            
        except Exception as e:
            print("Eroare la salvarea in mongo, fac rollback pt biletul {ticket_code}")
            try:
                await http_client.delete(f"{EVENT_SERVICE_URL}/tickets/{ticket_code}")
            except Exception as rollback_ex:
                print(f"Rollback nereusit pentru {ticket_code}: {rollback_ex}")

            raise HTTPException(status_code=500, detail="Eroare interna la procesarea achizitiei. bilet anulat")

        updated_client=clients_collection.find_one({"_id": ObjectId(id)})

        links= HateoasLinks(
            self=f"/api/client-manager/clients/{id}",
            tickets=f"/api/client-manager/clients/{id}/tickets",
            buy_ticket=f"/api/client-manager/clients/{id}/tickets"
        )
        return ClientResponse(
            **updated_client,
            links=links
        )
        