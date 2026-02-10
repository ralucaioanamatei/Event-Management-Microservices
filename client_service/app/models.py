from pydantic import BaseModel, EmailStr, Field, BeforeValidator
from typing import Optional, List, Annotated

PyObjectId = Annotated[str, BeforeValidator(str)]

class PrivacyField(BaseModel):
    value: str =  Field(..., min_length=2, max_length=100, description ="Valoarea campului (ex: Nume)")
    is_public: bool = True

class ClientModel(BaseModel):
    id: Optional[PyObjectId] = Field(alias="_id", default=None)
    email: EmailStr = Field(..., description="Email unic")
    nume_prenume: Optional[PrivacyField] = None
    social_media: Optional[List[PrivacyField]]= None
    bilete: List[str] = []

class Config:
    populate_by_name = True
    arbitrary_types_allowed = True 
    json_schema_extra ={
        "example": {
            "email": "client@test.com",
            "nume_prenume": {"value": "Ion Popescu", "is_public": True},
            "bilete": ["cod-bilet-1"]
        }
    }
    
class UpdateClientModel(BaseModel):
    nume_prenume: Optional[PrivacyField] = None
    social_media: Optional[List[PrivacyField]] = None
    bilete: Optional[List[str]] = None

class HateoasLinks(BaseModel):
    self: str
    tickets: str
    buy_ticket: Optional[str] = None

    class Config:
        extra = "allow"

class ClientResponse(ClientModel):
    links: HateoasLinks = Field(alias="_links")

    class Config:
        populate_by_name = True
        from_attributes = True


class TicketPurchaseRequest(BaseModel):
    event_id: Optional[int] = None
    package_id: Optional[int] = None