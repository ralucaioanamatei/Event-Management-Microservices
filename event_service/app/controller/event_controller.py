from fastapi import APIRouter, Depends, HTTPException, Response, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from .. import crud
from ..view import view
from ..db.database import get_db

from app.dependencies import get_current_user

router= APIRouter(
    prefix="/api/event-manager",
    tags=["Events"]
)

@router.post("/events/", response_model=view.EventResponse, status_code=status.HTTP_201_CREATED)
def create_new_event(event: view.EventCreate, db: Session = Depends(get_db), current_user: dict=Depends(get_current_user)):
    if current_user["role"] != "owner-event" and current_user["role"] != "admin":
        raise HTTPException(
            status_code=403,
            detail="Doar organizatorii pot crea evenimente"
        )

    event_data = event.dict()
    event_data['owner_id'] = int(current_user["user_id"])

    db_event= crud.create_event_from_dict(db=db, event_data=event_data)
    links = view.HateoasLinks(
        self=f"/api/event-manager/events/{db_event.id}",
        parent="/api/event-manager/events",
        tickets=f"/api/event-manager/events/{db_event.id}/tickets",
        update=f"/api/event-manager/events/{db_event.id}",
        delete=f"/api/event-manager/events/{db_event.id}",
        packages=f"/api/event-manager/events/{db_event.id}/event-packets"
    )
    return view.EventResponse(
        id=db_event.id,
        owner_id=db_event.owner_id,
        name=db_event.name,
        location=db_event.location,
        description=db_event.description,
        capacity=db_event.capacity,
        _links=links
    )

    

@router.get("/events/", response_model=view.EventCollection)
def read_events(
    location: Optional[str]= None,
    name: Optional[str] = None,
    page: int = 1,
    items_per_page: int = 10,
    db: Session=Depends(get_db)
):
    skip=(page-1) * items_per_page

    db_events=crud.get_events(
        db, skip=skip, limit=items_per_page, location=location, name=name
    )

    items_list = []
    for db_event in db_events:
        item_links = view.HateoasLinks(
            self=f"/api/event-manager/events/{db_event.id}",
            parent="/api/event-manager/events/",
            tickets=f"/api/event-manager/events/{db_event.id}/tickets",
            packages=f"/api/event-manager/events/{db_event.id}/event-packets",
            update=f"/api/event-manager/events/{db_event.id}",
            delete=f"/api/event-manager/events/{db_event.id}"
        )
        items_list.append(view.EventResponse(
            id=db_event.id,
            owner_id=db_event.owner_id,
            name=db_event.name,
            location=db_event.location,
            description=db_event.description,
            capacity=db_event.capacity,
            _links=item_links
        ))

    base_url = "/api/event-manager/events/"
    query_params = f"items_per_page={items_per_page}"
    if location: query_params += f"&location={location}"
    if name: query_params += f"&name={name}"

    links = view.HateoasLinks(
        self=f"{base_url}?page={page}&{query_params}",
        parent="/api/event-manager/"
    )

    if page>1:
        links.previous = f"{base_url}?page={page-1}&{query_params}"

    if len(db_events) == items_per_page:
        links.next = f"{base_url}?page={page+1}&{query_params}"

    return view.EventCollection(items=items_list, _links=links)

@router.get("/events/{id}", response_model=view.EventResponse)
def read_event(id: int, db: Session = Depends(get_db)):
    db_event=crud.get_event(db, event_id=id)
    if db_event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul cu id-ul {id} nu a fost gasit")
    
    links= view.HateoasLinks(
        self=f"/api/event-manager/events/{id}",
        parent="/api/event-manager/events/",

        tickets=f"/api/event-manager/events/{id}/tickets",
        packages = f"/api/event-manager/events/{id}/event-packets",

        update=f"/api/event-manager/events/{id}",
        delete = f"/api/event-manager/events/{id}"
    )

    response= view.EventResponse(
        id=db_event.id,
        owner_id=db_event.owner_id,
        name=db_event.name,
        location=db_event.location,
        description=db_event.description, 
        capacity=db_event.capacity,
        _links=links
    )
    return response


#adaug pentru legatura many to many
@router.get("/events/{id}/event-packets", response_model=List[view.PackageResponse])
def get_packages_for_event_route(id: int, db: Session = Depends(get_db)):
    db_packages=crud.get_packages_for_event(db, event_id=id)
    if db_packages is None:
        raise HTTPException(status_code=404, detail="Eventul nu a fost gasit")


    response_list=[]
    for db_package in db_packages:
        links=view.HateoasLinks(
            self=f"/api/event-manager/event-packets/{db_package.id}",
            parent="/api/event-manager/event-packets/"
        )
        response_list.append(view.PackageResponse(
            id=db_package.id,
            owner_id=db_package.owner_id,
            name=db_package.name,
            location=db_package.location,
            description=db_package.description,
            capacity=db_package.capacity,
            _links=links
        ))
    return response_list
    
#pt biletele evenimentului
@router.get("/events/{id}/tickets", response_model=List[view.TicketResponse])
def get_tickets_for_event_route(id: int, db: Session = Depends(get_db), current_user: dict=Depends(get_current_user)):
    tickets=crud.get_tickets_for_Event(db, event_id=id)

    if tickets is None:
        raise HTTPException(status_code=404, detail="Eventul nu a fost gasit")

    response_list=[]
    for db_ticket in tickets:
        links=view.HateoasLinks(
            self=f"/api/event-manager/tickets/{db_ticket.code}",
            parent=f"/api/event-manager/events/{id}/tickets"
        )
        response_list.append(view.TicketResponse(
            code=db_ticket.code, package_id=db_ticket.package_id,
            event_id=db_ticket.event_id, status=db_ticket.status, _links=links
        ))
    return response_list

#pt un bilet specific al eventului
@router.get("/events/{id}/tickets/{code}", response_model=view.TicketResponse )
def get_specific_ticket_for_event_route(id: int, code: str, db: Session = Depends (get_db),
                                        current_user: dict= Depends(get_current_user)):
    db_ticket=crud.get_specific_ticket_for_event(db, event_id=id, ticket_code=code)
    if db_ticket is None:
        raise HTTPException(status_code=404, detail="Biletul nu a fost gasit sau nu apartine acestui event")

    links=view.HateoasLinks(
        self=f"/api/event-manager/tickets/{db_ticket.code}",
        parent=f"/api/event-manager/events/{id}/tickets"
    )
    response=view.TicketResponse(
        code=db_ticket.code,
        package_id=db_ticket.package_id,
        event_id=db_ticket.event_id, 
        status=db_ticket.status,
        _links=links
    )
    return response

#pt update si delete
@router.put("/events/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_event_route(id: int, event: view.EventUpdate, db: Session = Depends(get_db), current_user: dict= Depends(get_current_user)):
    
    db_event = crud.get_event(db, event_id=id)
    if not db_event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu exista")
    
    if db_event.owner_id != int(current_user["user_id"]) and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail=" Nu aveti permisiunea de a modifica evenimente")
    
    
    update_data = event.dict(exclude_unset=True)

    if 'capacity' in update_data:
        tickets_sold_count=0
        tickets_list= crud.get_tickets_for_Event(db,event_id=id )
        if tickets_list:
            tickets_sold_count= len(tickets_list)

        new_capacity = update_data['capacity']

        if new_capacity is not None and tickets_sold_count > new_capacity:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, 
                detail=f"Conflict: s-au vandut deja {tickets_sold_count} bilete. Nu puteti scadea capacitatea la {new_capacity}"
            )
    
    updated_event= crud.update_event(db, event_id=id, event_update=event)

    if updated_event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu a fost gasit")

    links= view.HateoasLinks(
        self=f"/api/event-manager/events/{updated_event.id}",
        parent="/api/event-manager/events/",
        
    )

    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.delete("/events/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_event_route(id:int, db: Session=Depends(get_db), current_user: dict=Depends(get_current_user)):
    
    db_event = crud.get_event(db, event_id=id)
    if not db_event:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu a fost gasit")
    
    if db_event.owner_id != int(current_user["user_id"]) and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Nu aveti perminsiuneaa de a sterge evenimente")

    tickets_list = crud.get_tickets_for_Event(db, event_id = id)
    tickets_sold= len(tickets_list) if tickets_list else 0

    if tickets_sold > 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, 
            detail="Nu puteti sterge eventul deoarece exista bilete vandute"
        )
    
    db_event=crud.delete_event(db, event_id=id)

    if db_event is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Evenimentul nu a fost gasit")
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)