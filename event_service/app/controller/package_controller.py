from fastapi import APIRouter, Depends, HTTPException, Response, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from .. import crud
from ..view import view
from ..db.database import get_db
from ..models import models
from app.dependencies import get_current_user

router=APIRouter(
    prefix="/api/event-manager",
    tags=["Packages"]
)

@router.post("/event-packets/", response_model=view.PackageResponse, status_code=status.HTTP_201_CREATED)
def create_new_package(package: view.PackageCreate, db: Session = Depends(get_db), current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "owner-event" and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Doar organizatorii pot crea pachete" )

    package_data = package.dict()
    package_data['owner_id'] = int(current_user["user_id"])

    db_package= crud.create_package(db=db, package_data=package_data)

    links= view.HateoasLinks(
        self=f"/api/event-manager/event-packets/{db_package.id}",
        parent="/api/event-manager/event-packets/"
    )

    response = view.PackageResponse(
        id=db_package.id,
        owner_id=db_package.owner_id,
        name=db_package.name,
        location=db_package.location, 
        description=db_package.description,
        capacity=db_package.capacity,
        _links=links
    )

    return response


@router.get("/event-packets/", response_model=view.PackageCollection)
def read_packages(
    location: Optional[str]=None,
    name: Optional[str] = None,

    available_tickets: Optional[int] = Query(None, alias="available_tickets"),
    type: Optional[str] =Query(None, alias="type"),

    page: int = 1,
    items_per_page: int = 10,
    db: Session=Depends(get_db)
    
):
    skip=(page-1) * items_per_page
    db_packages=crud.get_packages(
        db, skip=skip, limit=items_per_page, location=location, name=name,
        available_tickets=available_tickets, type_desc=type
    )

    items_list=[]
    for db_package in db_packages:
        item_links = view.HateoasLinks(
            self=f"/api/event-manager/event-packets/{db_package.id}",
            parent="/api/event-manager/event-packets/",
            events=f"/api/event-manager/event-packets/{db_package.id}/events",
            tickets=f"/api/event-manager/event-packets/{db_package.id}/tickets",
            delete=f"/api/event-manager/event-packets/{db_package.id}"
        )
        items_list.append(view.PackageResponse(
            id=db_package.id,
            owner_id=db_package.owner_id,
            name=db_package.name,
            location=db_package.location,
            description=db_package.description,
            capacity=db_package.capacity,
            _links=item_links
        ))
    base_url = "/api/event-manager/event-packets/"
    params_list = [f"items_per_page={items_per_page}"]
    if location: params_list.append(f"location={location}")
    if name: params_list.append(f"name={name}")
    if available_tickets: params_list.append(f"available_tickets={available_tickets}")
    if type: params_list.append(f"type={type}")

    query_params = "&".join(params_list)

    links = view.HateoasLinks(
        self=f"{base_url}?page={page}&{query_params}",
        parent="/api/event-manager/"
    )

    if page>1:
        links.previous = f"{base_url}?page={page-1}&{query_params}"
    
    if len(db_packages) == items_per_page:
        links.next = f"{base_url}?page={page+1}&{query_params}"
    
    return view.PackageCollection(items=items_list, _links=links)

    


@router.get("/event-packets/{id}", response_model=view.PackageResponse)
def read_package(id: int, db: Session= Depends(get_db)):
    db_package = crud.get_package(db, package_id=id)
    if db_package is None:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit")
    
    links= view.HateoasLinks(
        self=f"/api/event-manager/event-packets/{id}",
        parent="/api/event-manager/event-packets/",

        events=f"/api/event-manager/event-packets/{id}/events",
        tickets=f"/api/event-manager/event-packets/{id}/tickets",

        update=f"/api/event-manager/event-packets/{id}",
        delete=f"/api/event-manager/event-packets/{id}"
    )

    response= view.PackageResponse(
        id=db_package.id,
        owner_id=db_package.owner_id,
        name=db_package.name,
        location=db_package.location,
        description=db_package.description,
        capacity=db_package.capacity,
        _links=links
    )

    return response


#rute pt legatura many to many
@router.post("/event-packets/{id}/events", response_model=view.PackageEvent)
def add_event_to_package(
    id: int, 
    association: view.PackageEventCreate,
    db: Session = Depends(get_db), current_user: dict=Depends(get_current_user)
):

    db_package = crud.get_package(db, package_id=id) 
    if db_package is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Pachetul {id} nu a fost gasit")
    
    if db_package.owner_id != int(current_user["user_id"]) and current_user["role"] != "admin":
        raise HTTPException(status_code=403,detail="Nu sunteti proprietarul acestui pachet" )

    db_event = crud.get_event(db, event_id=association.event_id)

    if db_event is None:
        raise HTTPException(status_code=404, detail=f"Evenimentul {association.event_id} nu exista")
    
    existing_link = db.query(models.PackageEvent).filter(
        models.PackageEvent.package_id == id,
        models.PackageEvent.event_id == association.event_id).first()
    
    if existing_link:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Acest event este deja in pachet")
    
    return crud.add_event_to_package_association(
        db=db,
        package_id=id,
        event_id=association.event_id
    )


@router.get("/event-packets/{id}/events", response_model=List[view.Event])
def get_events_in_package(id: int, db: Session = Depends(get_db)):
    events=crud.get_events_for_package(db, package_id=id)
    if events is None:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit")
    return events

#ruta pt biletele pachetului
@router.get("/event-packets/{id}/tickets/{code}", response_model=view.TicketResponse)
def get_specific_ticket_for_package_route(id: int, code: str, db: Session = Depends(get_db)):
    #afisez toate biletele vandute pt un pachet specific
    db_ticket= crud.get_specific_ticket_for_package(db, package_id=id, ticket_code=code)

    if db_ticket is None:
        raise HTTPException(status_code=404, detail="Biletul nu a fost gasit sau nu apartine acestui pachet")

    links=view.HateoasLinks(
        self=f"/api/event-manager/tickets/{db_ticket.code}",
        parent=f"/api/event-manager/event-packets/{id}/tickets"
    )
    response=view.TicketResponse(
        code=db_ticket.code,
        package_id=db_ticket.package_id,
        event_id=db_ticket.event_id,
        status=db_ticket.status,
        _links=links
    )
    return response

    
#rute pt update si delete
@router.put("/event-packets/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_package_route(id:int, package: view.PackageUpdate, db:Session=Depends(get_db), current_user: dict = Depends(get_current_user)):
    
    db_package = crud.get_package(db, package_id=id)
    if not db_package:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit")
    
    if db_package.owner_id != int(current_user["user_id"]) and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Nu puteti modifica pachetele altui organizator")

    update_data = package.dict(exclude_unset=True)

    if 'capacity' in update_data:
        tickets_sold= crud.count_tickets_for_package(db, package_id=id)
        if tickets_sold > 0:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Nu puteti modifica capacitatea: biletele au fost deja vandute")

    updated_package= crud.update_package(db, package_id=id, package_update=package)

    if updated_package is None:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit ")
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)

@router.delete("/event-packets/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_package_route(id: int, db: Session = Depends(get_db), current_user: dict=Depends(get_current_user)):
    
    db_package=crud.get_package(db, package_id=id)

    if db_package is None:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit")
    
    if db_package.owner_id != int(current_user["user_id"]) and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Nu aveti permisiunea de a sterge acest pachet")
    
    tickets_sold= crud.count_tickets_for_package(db, package_id=id)
    if tickets_sold > 0:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Nu puteti sterge pachetul deoarece exista deja bilete vandute")
    
    crud.delete_package(db, package_id=id)

    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.delete("/event-packets/{id}/events/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_event_from_package_route(id: int, event_id: int, db: Session=Depends(get_db), current_user: dict = Depends(get_current_user) ):
    db_package = crud.get_package(db, package_id=id)
    if not db_package:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit ")
    
    if db_package.owner_id != int(current_user["user_id"]) and current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Nu detineti acest pachet")
    
    db_link = crud.remove_event_from_package(db, package_id=id, event_id=event_id)

    if db_link is None:
        raise HTTPException(status_code=404, detail="Evenimentul nu a fost gasit in acest pachet ")
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#ruta pt lista de bilete a pachetului
@router.get("/event-packets/{id}/tickets", response_model=List[view.TicketResponse])
def get_tickets_for_package_route(id: int, db: Session = Depends(get_db)):
    tickets=crud.get_tickets_for_package(db, package_id=id)

    if tickets is None:
        raise HTTPException(status_code=404, detail="Pachetul nu a fost gasit")
    
    response_list=[]
    for db_ticket in tickets:
        links=view.HateoasLinks(
            self=f"/api/event-manager/tickets/{db_ticket.code}",
            parent=f"/api/event-manager/event-packets/{id}/tickets"
        )
        response_list.append(view.TicketResponse(
            code=db_ticket.code,
            package_id=db_ticket.package_id,
            event_id=db_ticket.event_id,
            status=db_ticket.status,
            _links=links
        ))
    return response_list