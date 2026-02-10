import requests
import time
import sys

GATEWAY = "http://localhost:8080/api/idm"
EVENT_API = "http://localhost:8000/api/event-manager"
CLIENT_API = "http://localhost:8001/api/client-manager"

def log(step, message):
    print(f"\n[PASUL {step}] {message}")

def check_status(response, expected_codes, success_msg):
    if not isinstance(expected_codes, list):
        expected_codes = [expected_codes]

    if response.status_code in expected_codes:
        print(f"SUCCES: {success_msg} (Status: {response.status_code})")
        return True
    else:
        if response.status_code == 409:
             print(f"INFO: {success_msg} (Deja existent - Status: 409)")
             return True
             
        print(f"EROARE: {response.text} (Status: {response.status_code})")
        return False

def run_demo():
    print("--- PORNIRE SCENARIU DEMO ---")
    time.sleep(1)

    log(1, "Inregistrare utilizator tip OWNER-EVENT")
    owner_email = f"owner_{int(time.time())}@test.com"
    payload = {"email": owner_email, "password": "pass", "role": "owner-event"}
    
    res = requests.post(f"{GATEWAY}/register", json=payload)
    check_status(res, [200, 201], "Inregistrare Owner")
    
    log(2, "Autentificare OWNER si obtinere JWT")
    res = requests.post(f"{GATEWAY}/login", json={"email": owner_email, "password": "pass"})
    if not check_status(res, [200], "Login reusit"): sys.exit()
    owner_token = res.json()["token"]
    owner_headers = {"Authorization": f"Bearer {owner_token}"}

    log(3, "Creare Eveniment (Acces permis doar pentru owner)")
    event_payload = {
        "name": f"Concert Rock {int(time.time())}",
        "location": "Arenele Romane",
        "description": "concert",
        "capacity": 50
    }

    res = requests.post(f"{EVENT_API}/events/", json=event_payload, headers=owner_headers)
    if not check_status(res, [201], "Eveniment creat"): sys.exit()
    event_id = res.json()["id"]
    print(f"   -> ID Eveniment: {event_id}")

    log(4, "Inregistrare utilizator tip CLIENT")
    client_email = f"client_{int(time.time())}@test.com"

    res = requests.post(f"{GATEWAY}/register", json={"email": client_email, "password": "pass", "role": "client"})
    check_status(res, [200, 201], "Inregistrare Client")


    log(5, "Autentificare CLIENT si obtinere JWT")
    res = requests.post(f"{GATEWAY}/login", json={"email": client_email, "password": "pass"})
    if not check_status(res, [200], "Login Client"): sys.exit()
    
    client_token = res.json()["token"]
    client_headers = {"Authorization": f"Bearer {client_token}"}


    log(6, "Initializare profil client in MongoDB (Microserviciu Client)")
    profile_payload = {
        "email": client_email,
        "nume_prenume": {"value": "Student POS", "is_public": True}
    }
    res = requests.post(f"{CLIENT_API}/clients", json=profile_payload, headers=client_headers)
    check_status(res, [201, 409], "Profil procesat")
    
    client_mongo_id = None
    if res.status_code == 201:
        client_mongo_id = res.json().get("_id")
    

    if client_mongo_id:
        log(7, "CUMPARARE BILET (Comunicare Client -> Event Service)")
        buy_payload = {"event_id": event_id}
        res = requests.post(f"{CLIENT_API}/clients/{client_mongo_id}/tickets", json=buy_payload, headers=client_headers)
        check_status(res, [200, 201], "Bilet achizitionat cu succes")
        if res.status_code in [200, 201]:
            print(f"   -> Detalii bilet: {res.json()}")
    else:
        print("EROARE: Nu s-a putut obtine ID-ul clientului pentru cumparare.")

    print("\n--- SCENARIU FINALIZAT ---")

if __name__ == "__main__":
    try:
        run_demo()
    except Exception as e:
        print(f"Eroare grava de conexiune: {e}")
        print("Verifica daca Docker ruleaza!")