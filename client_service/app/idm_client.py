import grpc
import sys
import os
import logging

current_dir =os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
proto_path=os.path.join(parent_dir, "proto")

sys.path.append(proto_path)

import auth_pb2
import auth_pb2_grpc

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def validate_token_rpc(token:str):
    host=os.getenv('IDM_HOST', 'idm-service')
    target=f"{host}:50051"

    try:
        with grpc.insecure_channel(target) as channel:
            stub=auth_pb2_grpc.AuthServiceStub(channel)

            response=stub.ValidateToken(auth_pb2.ValidateRequest(token=token))

            if response.valid:
                return {"valid": True, "user_id": response.user_id, "role": response.role }
            else:
                return{"valid": False, "error": response.error}
    except grpc.RpcError as e:
        logger.error(f"Eroare conexiune IDM: {e}")
        return {"valid": False, "error": "Serviciul IDM nu e disponibil"}
                            