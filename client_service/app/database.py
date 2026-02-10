import os
import sys
from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import time

MONGO_URI = os.getenv("MONGO_URI", "mongodb://mongo:27017")

client=None
retries=0
max_retries =20

while retries < max_retries:
    try:
        print(f"Client service: Incercare conectare la mongodb")
        client=MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)

        client.server_info()

        print("Client service: conexiune reusita la mongo")
        break
    except Exception as e:
        retries +=1 
        print(f"Client service: mongodb nu e gata, mai asteptam")
        time.sleep(5)

if retries == max_retries:
    print("nu s-a putut conecta la mongodb")
    sys.exit(1)

db=client["client_db"]
clients_collection=db["clients"]

#index unic pt a nu avea duplicate
try:
    clients_collection.create_index("email", unique=True)
except Exception as e: 
    print(f"Warning la creare index: {e}")