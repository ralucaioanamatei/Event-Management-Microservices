from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import uuid 
from .models import models
from .view import view

def get_event(db: Session, event_id: int):
    return db.query(models.Event).filter(models.Event.id == event_id).first()

def get_events(db: Session, skip: int=0, limit: int = 100, location: Optional[str]=None, name: Optional[str]= None):
    query=db.query(models.Event)

    if location: 
        query=query.filter(models.Event.location == location)
    
    if name: 
        query=query.filter(models.Event.name.contains(name))

    return query.offset(skip).limit(limit).all()

def create_event(db: Session, event: view.EventCreate):
    db_event = models.Event(**event.dict())
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def create_event_from_dict(db: Session, event_data: dict):
    db_event = models.Event(**event_data)
    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def get_package(db: Session, package_id: int):
    return db.query(models.Package).filter(models.Package.id== package_id).first()

def get_packages(db: Session, skip: int =0, limit: int =100, location: Optional[str] = None, name: Optional[str] = None, available_tickets: Optional[int]=None, type_desc: Optional[str] = None):
    query=db.query(models.Package)

    if location:
        query=query.filter(models.Package.location == location)

    if name:
        query=query.filter(models.Package.name.contains(name))

    if available_tickets is not None:
        query=query.filter(models.Package.capacity >= available_tickets)
    
    if type_desc:
        query=query.filter(models.Package.description.contains(type_desc))
    
    packages=query.offset(skip).limit(limit).all()

    return packages

def create_package(db:Session, package_data: dict):
    db_package= models.Package(**package_data)
    db.add(db_package)
    db.commit()
    db.refresh(db_package)
    return db_package


def get_ticket(db: Session, ticket_code: str):
    return db.query(models.Ticket).filter(models.Ticket.code == ticket_code).first()

def get_tickets(db: Session, skip: int = 0, limit: int=100):
    return db.query(models.Ticket).offset(skip).limit(limit).all()


def create_ticket(db: Session, ticket: view.TicketCreate):
    generated_code=str(uuid.uuid4())

    db_ticket = models.Ticket(
        code=generated_code,
        package_id= ticket.package_id,
        event_id=ticket.event_id
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

#legatura many to many -> events si packages

def add_event_to_package_association(db: Session, package_id: int, event_id: int):
    db_association = models.PackageEvent(
        package_id=package_id,
        event_id=event_id,
    )
    db.add(db_association)
    db.commit()
    db.refresh(db_association)
    return db_association

def get_events_for_package(db: Session, package_id: int):
    #join intre events si package_events

    db_package= get_package(db, package_id=package_id)
    if not db_package: 
        return None
    
    events=db.query(models.Event).join(models.PackageEvent, models.Event.id == models.PackageEvent.event_id).filter(models.PackageEvent.package_id == package_id).all()
    return events

def get_packages_for_Event(db: Session, event_id: int):
    #preiau toate pachetele asociate unui event
    db_event=get_event(db, event_id=event_id)
    if not db_event:
        return None
    packages=db.query(models.Package).join(models.PackageEvent, models.Package.id==models.PackageEvent.package_id).filter(models.PackageEvent.event_id == event_id).all()

    return packages

def get_tickets_for_Event(db: Session, event_id: int):
    #preiau toate biletele vandute pt un event 
    db_event=get_event(db, event_id=event_id)
    if not db_event:
        return None
    
    return db.query(models.Ticket).filter(models.Ticket.event_id == event_id).all()

def get_tickets_for_package(db:Session, package_id: int):
    #preiau toate biletele vandute pt un pachet
    db_packet=get_package(db, package_id=package_id)
    if not db_packet:
        return None
    
    return db.query(models.Ticket).filter(models.Ticket.package_id == package_id).all()

def get_specific_ticket_for_event(db: Session, event_id: int, ticket_code: str ):
    #preiau un bilet dupa cod doar daca apartine eventului speicificat
    return db.query(models.Ticket).filter(models.Ticket.event_id == event_id, models.Ticket.code == ticket_code).first()

def get_specific_ticket_for_package(db: Session, package_id: int, ticket_code: str):
    return db.query(models.Ticket).filter(models.Ticket.package_id == package_id, models.Ticket.code == ticket_code).first()

#actualizare events
def update_event(db: Session, event_id: int, event_update: view.EventUpdate):
    db_event = get_event(db, event_id=event_id)
    if not db_event:
        return None
    
    #actualiez doar campurile trimise
    update_data = event_update.dict(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_event, key, value)

    db.add(db_event)
    db.commit()
    db.refresh(db_event)
    return db_event

def delete_event(db: Session, event_id: int):
    db_event=get_event(db, event_id=event_id)
    if not db_event:
        return None
    
    db.delete(db_event)
    db.commit()

    return db_event

def count_tickets_for_package(db: Session, package_id: int) ->int:
    count=db.query(func.count(models.Ticket.code)).filter(models.Ticket.package_id == package_id).scalar()

    return count

def update_package(db: Session, package_id: int, package_update: view.PackageUpdate):
    db_package = get_package(db, package_id = package_id)
    if not db_package:
        return None
    
    update_data = package_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_package, key, value)

    db.add(db_package)
    db.commit()
    db.refresh(db_package)
    return db_package

def delete_package(db: Session, package_id: int):
    db_package = get_package(db, package_id=package_id)
    if not db_package:
        return None
    
    db.delete(db_package)
    db.commit()
    return db_package

def delete_ticket(db: Session, ticket_code: str):
    db_ticket = get_ticket(db, ticket_code=ticket_code)
    if not db_ticket:
        return None
     
    db.delete(db_ticket)
    db.commit()
    return db_ticket

def remove_event_from_package(db: Session, package_id: int,event_id: int):
    db_link=db.query(models.PackageEvent).filter(
        models.PackageEvent.package_id == package_id,
        models.PackageEvent.event_id == event_id
    ).first()

    if not db_link:
        return None 
    
    db.delete(db_link)
    db.commit()
    return db_link
    
