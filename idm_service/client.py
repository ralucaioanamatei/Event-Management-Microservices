import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
proto_dir = os.path.join(current_dir, "proto")
sys.path.append(proto_dir)

import grpc
import auth_pb2
import auth_pb2_grpc

def run():
    target= 'localhost:50051'

    with grpc.insecure_channel(target) as channel:
        stub = auth_pb2_grpc.AuthServiceStub(channel)

        #register
        try:
            response = stub.Register(auth_pb2.RegisterRequest(
                email="organizator@events.ro",
                password="parola",
                role="owner-event"))
            print(f"Register Response: Sucess = {response.success}, Msg='{response.message}'")
        except grpc.RpcError as e:
            print(f"RPC Error: {e}")

        #login
        token="" 
        try:
            response=stub.Login(auth_pb2.LoginRequest(
                email="organizator@events.ro",
                password="parola"
            ))
            if response.token:
                print(f"Login successful! Token: {response.token}")
                token=response.token
            else:
                print(f"Login failed: {response.error}")
        except grpc.RpcError as e:
            print(f"RPC error: {e}")

        #validare token
        if token:
            try:
                val_res = stub.ValidateToken(auth_pb2.ValidateRequest(token=token))
                print(f"Token valid? {val_res.valid}")
                print(f"User id: {val_res.user_id}")
                print(f"user role: {val_res.role}")
            except grpc.RpcError as e:
                print(f"RPC error: {e}")

        # if token:
        #     try:
        #         logout_res=stub.Logout(auth_pb2.LogoutRequest(token=token))
        #         print(f"Logout status: {logout_res.success}, Msg: {logout_res.message}")
        #     except grpc.RpcError as e:
        #         print(f"Logout error: {e}")

        #     print("Revalidate token dupa logout")
        #     try:
        #         val_res=stub.ValidateToken(auth_pb2.ValidateRequest(token=token)) 
        #         print(f"Token valid? {val_res.valid}")  
        #         if not val_res.valid:
        #             print(f"Eroare: {val_res.error}")
        #     except grpc.RpcError as e:
        #         print(f"RPC error: {e}")

if __name__ == '__main__':
    run()