import requests
import time
import sys
import uuid

GATEWAY = "http://localhost:8080/api/idm"
EVENT_API = "http://localhost:8000/api/event-manager"
CLIENT_API = "http://localhost:8001/api/client-manager"

def log(step, message):
    print(f"\n[TEST {step}] {message}")

def expect_error(response, expected_codes, scenario_name):
    if not isinstance(expected_codes, list):
        expected_codes = [expected_codes]
        
    if response.status_code in expected_codes:
        print(f"SUCCES: {scenario_name} a fost blocat corect! (Primit: {response.status_code})")
    else:
        print(f"ESEC: {scenario_name} NU a fost blocat! (Primit: {response.status_code}, Asteptat: {expected_codes})")
        print(f"   Raspuns server: {response.text}")

def run_negative_tests():
    print("--- PORNIRE TESTE DE ERORI (NEGATIVE TESTING) ---")
    time.sleep(1)

    log(1, "Incercare login cu parola gresita")
    res = requests.post(f"{GATEWAY}/login", json={"email": "nu_exista@test.com", "password": "gresit"})
    expect_error(res, 401, "Login cu date invalide")

    log(2, "Incercare inregistrare cu email duplicat")
    email_unic = f"dublu_{uuid.uuid4()}@test.com"

    requests.post(f"{GATEWAY}/register", json={"email": email_unic, "password": "pass", "role": "client"})

    res = requests.post(f"{GATEWAY}/register", json={"email": email_unic, "password": "pass", "role": "client"})
    expect_error(res, [400, 409], "Inregistrare duplicata")


    log(3, "Incercare Client sa creeze Eveniment (Forbidden)")
    client_email = f"hacker_{uuid.uuid4()}@test.com"
    requests.post(f"{GATEWAY}/register", json={"email": client_email, "password": "pass", "role": "client"})
    res_login = requests.post(f"{GATEWAY}/login", json={"email": client_email, "password": "pass"})
    
    if res_login.status_code == 200:
        client_token = res_login.json()["token"]
        headers = {"Authorization": f"Bearer {client_token}"}
        
        payload_valid = {
            "name": f"Hacked Event {uuid.uuid4()}", 
            "capacity": 100,
            "location": "Nowhere",
            "description": "Test Hack"
        }
        res = requests.post(f"{EVENT_API}/events/", json=payload_valid, headers=headers)
        expect_error(res, 403, "Acces neautorizat la creare eveniment")
    else:
        print("EROARE: Setup client esuat pentru testul 3")

    log(4, "Incercare cumparare bilet cand capacitatea e depasita")
    
    owner_email = f"owner_small_{uuid.uuid4()}@test.com"
    requests.post(f"{GATEWAY}/register", json={"email": owner_email, "password": "pass", "role": "owner-event"})
    res_login_owner = requests.post(f"{GATEWAY}/login", json={"email": owner_email, "password": "pass"})
    
    if res_login_owner.status_code == 200:
        owner_token = res_login_owner.json()["token"]
        
        event_payload = {
            "name": f"Sold Out Event {uuid.uuid4()}", 
            "capacity": 1,
            "location": "Tiny Room",
            "description": "Full fast"
        }
        
        event_res = requests.post(f"{EVENT_API}/events/", json=event_payload, headers={"Authorization": f"Bearer {owner_token}"})
        
        if event_res.status_code == 201:
            event_id = event_res.json()["id"]

            client_email_2 = f"client_late_{uuid.uuid4()}@test.com"
            requests.post(f"{GATEWAY}/register", json={"email": client_email_2, "password": "pass", "role": "client"})
            client_token_2 = requests.post(f"{GATEWAY}/login", json={"email": client_email_2, "password": "pass"}).json()["token"]
            headers_client = {"Authorization": f"Bearer {client_token_2}"}

            prof_res = requests.post(f"{CLIENT_API}/clients", json={"email": client_email_2, "nume_prenume": {"value": "Test", "is_public": True}}, headers=headers_client)
            
            client_id = None
            if prof_res.status_code in [200, 201]:
                client_id = prof_res.json().get("_id")
            else:
                print(f"EROARE: Creare profil Mongo esuata: {prof_res.status_code}")
            
            if client_id:
                print("   -> Cumparam primul bilet (ar trebui sa mearga)...")
                requests.post(f"{CLIENT_API}/clients/{client_id}/tickets", json={"event_id": event_id}, headers=headers_client)
                

                print("   -> Cumparam al doilea bilet (ar trebui sa fie SOLD OUT)...")
                res_fail = requests.post(f"{CLIENT_API}/clients/{client_id}/tickets", json={"event_id": event_id}, headers=headers_client)
                expect_error(res_fail, 409, "Depasire capacitate (Sold Out)")
            else:
                print("EROARE: Nu am putut lua ID client Mongo. Sarim testul 4.")
        else:
             print("EROARE: Nu s-a putut crea evenimentul pentru testul 4.")
    else:
        print("EROARE: Login owner esuat pentru testul 4.")

    print("\n--- TESTE ERORI FINALIZATE ---")

if __name__ == "__main__":
    try:
        run_negative_tests()
    except Exception as e:
        print(f"Eroare conexiune: {e}")