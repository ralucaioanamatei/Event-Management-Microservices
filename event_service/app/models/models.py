from sqlalchemy import Column, Text, Integer, String, ForeignKey
from app.db.database import Base
from pydantic import BaseModel
from typing import Optional, List

class Event(Base):
    __tablename__="events"

    id=Column(Integer, primary_key=True, autoincrement=True)
    owner_id=Column(Integer, nullable=False )
    name=Column(String(250), unique=True, nullable=False)
    location=Column(String(500), nullable=True)
    description=Column(Text, nullable=True)
    capacity =Column(Integer, nullable=True)


class Package(Base):
    __tablename__="packages"

    id=Column(Integer, primary_key=True, autoincrement=True)
    owner_id=Column(Integer, nullable=False )
    name=Column(String(250), unique=True, nullable=False)
    location=Column(String(500), nullable=True)
    description =Column(Text, nullable=True)
    capacity = Column(Integer, nullable = True)

class PackageEvent(Base):
    __tablename__="package_events"

    package_id=Column(Integer, ForeignKey("packages.id"), primary_key=True)
    event_id=Column(Integer, ForeignKey("events.id"), primary_key=True)

class Ticket(Base):
    __tablename__="tickets"

    code=Column(String(500), primary_key=True)
    package_id =Column(Integer,  ForeignKey("packages.id"), nullable=True)
    event_id=Column(Integer,  ForeignKey("events.id"), nullable=True)
    status = Column(String(50), default="valid")

class TicketPurchaseRequest(BaseModel):
    event_id: Optional[int] = None
    package_id: Optional[int] = None