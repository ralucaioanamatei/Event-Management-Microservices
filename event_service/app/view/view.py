from pydantic import BaseModel, Field
from typing import Optional, List, Any

class EventBase(BaseModel):
    owner_id: Optional[int]= None
    name: str
    location: str
    description: Optional[str] = None
    capacity: Optional[int] = None

class EventCreate(EventBase):
    pass 

class Event(EventBase):
    id: int

    class Config:
        orm_mode=True


class PackageBase(BaseModel):
    owner_id: Optional[int] = None
    name: str
    location: str
    description: Optional[str]= None
    capacity: Optional[int]=None

class PackageCreate(PackageBase):
    pass


class TicketCreate(BaseModel):
    package_id: Optional[int] = None
    event_id: Optional[int] = None


class PackageEventCreate(BaseModel):
    event_id: int

class PackageEvent(BaseModel):
    package_id: int 
    event_id: int

    class Config:
        orm_mode = True


class EventUpdate(EventBase):
    pass 


class PackageUpdate(PackageBase):
    pass 

class HateoasLinks(BaseModel):
    self: str
    parent: Optional[str]= None

    next: Optional[str] = None
    previous: Optional[str] = None
    tickets: Optional[str] = None
    events: Optional[str] = None
    packages: Optional[str] = None
    update: Optional[str] = None
    delete: Optional[str] = None

    class Config: 
        extra = "allow"

class EventResponse(EventBase):
    id: int
    owner_id: int 
    links: HateoasLinks = Field(alias="_links")

    class Config:
        orm_mode = True
        populate_by_name = True


class PackageResponse(PackageBase):
    id: int
    owner_id: int 
    links: HateoasLinks = Field(alias="_links")

    class Config:
        orm_mode=True
        populate_by_name = True

class TicketResponse(BaseModel):
    code:str
    package_id: Optional[int] = None
    event_id: Optional[int] = None
    status: Optional[str] = None
    links: HateoasLinks = Field(alias="_links")

    class Config:
        orm_mode=True
        populate_by_name= True

class EventCollection(BaseModel):
    items: List[EventResponse]
    links: HateoasLinks = Field(alias="_links")

class PackageCollection(BaseModel):
    items: List[PackageResponse]
    links: HateoasLinks = Field(alias="_links")

class TicketCollection(BaseModel):
    items: List[TicketResponse]
    links: HateoasLinks = Field(alias="_links")