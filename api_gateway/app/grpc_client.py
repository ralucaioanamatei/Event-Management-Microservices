import grpc 
import sys
import os


current_dir=os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

from proto import auth_pb2
from proto import auth_pb2_grpc

IDM_SERVICE_ADDRESS = "idm-service:50051"

def login_user_grpc(email, password):
    try:
        channel = grpc.insecure_channel(IDM_SERVICE_ADDRESS)
        stub= auth_pb2_grpc.AuthServiceStub(channel)

        request = auth_pb2.LoginRequest(email=email, password=password)
        response = stub.Login(request)
        if response.token:
            return {"token": response.token}
        else: 
            return None
    
    except Exception as e:
        print(f"Login Error: {e}")
        return None
    
def register_user_grpc(email, password, role):
    try:
        channel = grpc.insecure_channel(IDM_SERVICE_ADDRESS)
        stub = auth_pb2_grpc.AuthServiceStub(channel)
        request = auth_pb2.RegisterRequest(
            email=email,
            password=password,
            role=role
        )
        response = stub.Register(request)
        if response.success:
            return {"success": True, "message": response.message}
        else:
            return {"success": False, "message": response.message}
        
    except grpc.RpcError as e:
        print(f"GRPC Register Error: {e.details()}")
        return {"success": False, "message": "Eroare de conexiune la IDM"}
    except Exception as ex:
        print(f"General Error: {ex}")
        return {"success": False, "message": str(ex)}