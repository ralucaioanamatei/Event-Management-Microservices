from sqlalchemy import Column, Integer, String, Boolean, DateTime
from database import Base
import datetime 

class User(Base):
    __tablename__ ="users"

    id= Column(Integer, primary_key=True, index= True)
    email= Column(String(255), unique= True, index= True, nullable=False )
    hashed_password = Column(String(255), nullable = False)
    role= Column(String(50), nullable=False, default = "client")

class BlacklistedToken(Base):
    __tablename__ = "blacklisted_tokens"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(500), unique = True, index = True)
    blacklisted_on = Column(DateTime, default = datetime.datetime.utcnow)