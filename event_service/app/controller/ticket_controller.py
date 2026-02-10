from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session
from typing import List

from .. import crud
from ..view import view
from ..models import models
from ..db.database import get_db
from app.dependencies import get_current_user

router=APIRouter(
        prefix="/api/event-manager",
        tags=["Tickets"]
)

@router.get("/tickets", response_model=view.TicketCollection)
def read_tickets(skip: int = 0, limit: int =100, db: Session = Depends(get_db)):
    db_tickets = crud.get_tickets(db, skip=skip, limit=limit)

    items_list=[]
    for db_ticket in db_tickets:
        links= view.HateoasLinks(
            self=f"/api/event-manager/tickets/{db_ticket.code}",
            parent="/api/event-manager/tickets/",
            delete=f"/api/event-manager/tickets/{db_ticket.code}"
        )
        if db_ticket.event_id:
            links.events = f"/api/event-manager/events/{db_ticket.event_id}"
        if db_ticket.package_id:
            links.packages = f"/api/event-manager/event-packets/{db_ticket.package_id}"

        items_list.append(view.TicketResponse(
            code=db_ticket.code,
            package_id=db_ticket.package_id,
            event_id=db_ticket.event_id,
            status=db_ticket.status,
            _links=links
        ))
    base_url = "/api/event-manager/tickets"
    links= view.HateoasLinks(
        self=f"{base_url}?skip={skip}&limit={limit}",
        parent="/api/event-manager/"
    )

    if skip >= limit:
        links.previous = f"{base_url}?skip={skip-limit}&limit={limit}"

    if len(db_tickets) == limit:
        links.next = f"{base_url}?skip={skip+limit}&limit={limit}"

    return view.TicketCollection(items=items_list, _links=links)

@router.get("/tickets/{cod}", response_model=view.TicketResponse)
def read_ticket(cod: str, db: Session = Depends(get_db)):
    db_ticket = crud.get_ticket(db, ticket_code=cod)
    if db_ticket is None:
        raise HTTPException(status_code=404, detail="Biletul nu a fost gasit")

    links=view.HateoasLinks(
        self=f"/api/event-manager/tickets/{db_ticket.code}",
        parent="/api/event-manager/tickets/"
    )

    response=view.TicketResponse(
        code=db_ticket.code,
        package_id=db_ticket.package_id,
        event_id=db_ticket.event_id,
        _links=links
    )
    return response

@router.delete("/tickets/{cod}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket_route(cod:str, db: Session = Depends(get_db), current_user : dict= Depends(get_current_user)):
    
    db_ticket=crud.get_ticket(db, ticket_code=cod)
    if db_ticket is None:
        raise HTTPException(status_code=404, detail="Biletul nu a fost gasit")
    
    resource_owner_id = None

    if db_ticket.event_id:
        db_event=crud.get_event(db, event_id= db_ticket.event_id)
        if db_event:
            resource_owner_id=db_event.owner_id
    elif db_ticket.package_id:
        db_package=crud.get_package(db, package_id=db_ticket.package_id)
        if db_package:
            resource_owner_id = db_package.owner_id
        
    if resource_owner_id is None:
        if current_user["role"] == "admin":
            pass
        else: 
            raise HTTPException(status_code=403, detail="Nu s-a putut verifica proprietarul resursei asociate biletului ")

    is_admin=current_user["role"] == "admin"
    is_owner = resource_owner_id == int(current_user["user_id"])

    if not is_admin and not is_owner:
        raise HTTPException(status_code=403, detail="Nu aveti permisiunea de a invalida acest bilet pt ca nu detineti evenimentul/pachetul")
   
    crud.delete_ticket(db, ticket_code=cod)
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.put("/tickets/{cod}", response_model = view. TicketResponse, status_code = status.HTTP_201_CREATED)
def create_ticket_with_code(cod: str, ticket: view.TicketCreate, db: Session = Depends(get_db)):
    exists = crud.get_ticket(db, ticket_code=cod)
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Biletul cu acest cod exista deja.")
    
    if not ticket.event_id and not ticket.package_id:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, detail="Biletul trb asociat unui eveniment sau pachet")
    
    if ticket.event_id and ticket.package_id:
        raise HTTPException(
            status_code= status.HTTP_422_UNPROCESSABLE_CONTENT, 
            detail="Biletul nu poate fi asociat simultan si unui event si unui pachet"
        )
    
    if ticket.event_id:
        db_event=crud.get_event(db, event_id=ticket.event_id)
        if not db_event:
            raise HTTPException(status_code=404, detail="Evenimentul nu exista")
        
        if db_event.capacity is None or db_event.capacity<=0:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=" Eventul nu are locuri disponibile setate")

        tickets_list=crud.get_tickets_for_Event(db, event_id=ticket.event_id)
        tickets_sold=len(tickets_list) if tickets_list else 0

        if db_event.capacity and tickets_sold >= db_event.capacity:
            raise HTTPException(status_code=409, detail="Sold out")
        
    if ticket.package_id:
        db_package = crud.get_package(db, package_id = ticket.package_id)
        if not db_package:
            raise HTTPException(status_code=404, detail="Pachetul nu exista")
        
        if db_package.capacity is None or db_package.capacity <= 0:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Pachetul nu are locuri disponibile setate")
        
        tickets_sold=crud.count_tickets_for_package(db, package_id=ticket.package_id)

        if tickets_sold >= db_package.capacity:
            raise HTTPException(status_code=409, detail="Pachetul este sold out ")
        
    db_ticket= models.Ticket(
        code=cod,
        package_id=ticket.package_id,
        event_id= ticket.event_id,
        status="valid"
    )
    try:

        db.add(db_ticket)
        db.commit()
        db.refresh(db_ticket)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Eroare la salvarea biletului: {str(e)}")

    links = view.HateoasLinks(
        self=f"/api/event-manager/tickets/{db_ticket.code}",
        parent="/api/event-manager/tickets"
    )
    return view.TicketResponse(
        code=db_ticket.code,
        package_id=db_ticket.package_id,
        event_id=db_ticket.event_id,
        status=db_ticket.status,
        _links=links
    )