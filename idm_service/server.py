import sys
import os
import time

sys.path.append(os.path.join(os.path.dirname(__file__), "proto"))

import grpc 
import auth_pb2
import auth_pb2_grpc

from concurrent import futures
import time
import logging
import datetime
from database import engine, SessionLocal
import models
import utils

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AuthService(auth_pb2_grpc.AuthServiceServicer):
    def __init__(self):
        models.Base.metadata.create_all(bind=engine)
        logger.info("Conexiunea la baza de date a fost initializata")

    def Register(self, request, context):
        db=SessionLocal()
        valid_roles = ["admin", "owner-event", "client"]
        if request.role not in valid_roles:
            db.close()
            return auth_pb2.RegisterResponse(
                success=False,
                message=f"Rol invalid! Roluri permise: {valid_roles}"
            )
        
        
        try:
            existing_user=db.query(models.User).filter(models.User.email == request.email).first()
            if existing_user:
                return auth_pb2.RegisterResponse(success=False, message="Emailul este deja existent.")
            
            new_user=models.User(
                email=request.email,
                hashed_password=utils.hash_password(request.password),
                role=request.role
            )
            db.add(new_user)
            db.commit()
        
            logger.info(f"Utilizator nou inregistrat: {request.email}")
            return auth_pb2.RegisterResponse(success=True, message="Cont creat cu succes")
        except Exception as e:
            logger.error(f"Eroare la Resgister: {e}")
            return auth_pb2.RegisterResponse(success=False, message=str(e))
        finally:
            db.close()
    
    def Login(self, request, context):
        db=SessionLocal()
        try:
            user=db.query(models.User).filter(models.User.email == request.email).first()
            if not user:
                return auth_pb2.LoginResponse(error="User inexistent")
            
            if not utils.verify_password(request.password, user.hashed_password):
                return auth_pb2.LoginResponse(error="Parola incorecta")
            
            token=utils.create_access_token(user_id=user.id, role=user.role)

            logger.info(f"Login cu succes pentru: {request.email}")
            return auth_pb2.LoginResponse(token=token)
        
        except Exception as e:
            logger.error(f"Eroare la login: {e}")
            return auth_pb2.LoginResponse(error=str(e))
        finally:
            db.close()

    def Logout(self, request, context):
        db = SessionLocal()
        try:
            exists= db.query(models.BlacklistedToken).filter(models.BlacklistedToken.token == request.token).first()
            if exists:
                return auth_pb2.LogoutResponse(success=True, message="Deja deconectat")
            
            new_blacklist= models.BlacklistedToken(token=request.token)
            db.add(new_blacklist)
            db.commit()

            return auth_pb2.LogoutResponse(success=True, message="Deconectare cu succes")
        except Exception as e:
            db.rollback()
            logger.error(f"Eroare la logout: {e}")
            return auth_pb2.LogoutResponse(success=False, message=str(e))
        finally:
            db.close()

    def ValidateToken(self, request, context):
        db=SessionLocal()
        try:
            is_blacklisted = db.query(models.BlacklistedToken).filter(models.BlacklistedToken.token == request.token).first()


            if is_blacklisted:
                return auth_pb2.ValidateResponse(
                    valid=False,
                    user_id="",
                    role="",
                    error="Logout"
                )
            
            payload=utils.decode_access_token(request.token)

            if payload:
                return auth_pb2.ValidateResponse(
                    valid=True, 
                    user_id=str(payload.get("sub")), 
                    role=payload.get("role"), 
                    error=""
                )
            else:
                
                return auth_pb2.ValidateResponse(
                    valid=False,
                    user_id="",
                    role="",
                    error="Token invalid sau expirat"
                )
        finally:
            db.close()
    
        
    def InvalidateToken(self, request, context):
        db = SessionLocal()
        try:
            exists = db.query(models.BlacklistedToken).filter(models.BlacklistedToken.token == request.token).first()
            if not exists:
                new_blacklist=models.BlacklistedToken(token=request.token)
                db.add(new_blacklist)
                db.commit()
                logger.info(f"Token invalidat: {request.token}")

            return auth_pb2.InvalidateResponse(success=True)
        except Exception as e:
            logger.error(f"Eroare la InvalidateToken: {e}")
            return auth_pb2.InvalidateResponse(success=False)
        finally:
            db.close()
    
    
def server():

    retries =0
    max_retries=20
    while retries < max_retries:
        try:
            logger.info("Incercare conectare la bd")
            models.Base.metadata.create_all(bind=engine)
            logger.info("Conexiune reusita la baza de date")
            break
        except Exception as e:
            retries +=1
            logger.warning(f"Baza de date nu e gata inca")
            logger.error(f"Eroarea este: {e}")
            time.sleep(5)
    if retries == max_retries:
        logger.error("Nu s-a putut conecta la baza de date dupa mai multe incercari.")


    server=grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(AuthService(), server)

    server.add_insecure_port('[::]:50051')
    logger.info("Serverul IDM(grpc) a pornit pe portul 50051...")
    server.start()
    try:
        while True:
            time.sleep(86400)
    except KeyboardInterrupt:
        server.stop(0)

if __name__== '__main__':
    server()