def test_get_patients(authenticated_client):
    client,csrf_headers = authenticated_client
    # Create a patient first
    create_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 30,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers)
    assert create_response.status_code == 201
    response = client.get("/patients")

    assert response.status_code == 200

    response_data = response.json()
    patients = response_data['data']

    assert len(patients) == 1
    assert patients[0]["name"] == "Test Patient"

def test_post_patient(authenticated_client):
    client,csrf_headers = authenticated_client
    payload ={
        'name':'Vihaan',
        'age':6,
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/patients",json=payload,headers=csrf_headers)

    assert response.status_code == 201

    data = response.json()

    assert data["id"] == 1
    assert data["name"] == "Vihaan"
    assert data["age"] == 6
    assert data["gender"] == "Male"
    assert data["phone"] == "8861592626"
    assert data["email"] == "vihaan@test.com"

def test_create_patient_with_invalid_age(authenticated_client):
    client,csrf_headers = authenticated_client
    payload ={
        'name':'Vihaan',
        'age':'abc',
        'gender':'Male',
        'phone':'8861592626',
        'email':'vihaan@test.com'
    }
    response = client.post("/patients",json=payload,headers=csrf_headers)

    assert response.status_code == 422
    
def test_update_patient(authenticated_client):
    client,csrf_headers = authenticated_client
     # First create a real patient
    create_response = client.post("/patients", json={
        "name": "Vihaan",
        "age": 6,
        "gender": "Male",
        "phone": "8861592626",
        "email": "vihaan@test.com"
    },headers=csrf_headers)

    patient_id = create_response.json()["id"]

    payload ={
        'phone':'8281336158',
    }
    response = client.patch(f"/patients/{patient_id}",json=payload,headers=csrf_headers)

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == 1
    assert data["name"] == "Vihaan"
    assert data["age"] == 6
    assert data["gender"] == "Male"
    assert data["phone"] == "8281336158"
    assert data["email"] == "vihaan@test.com"

def test_update_patient_not_found(authenticated_client):
    client,csrf_headers = authenticated_client
    response = client.patch(
        "/patients/99",
        json={"phone": "8281336158"},headers=csrf_headers
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found!"
def test_patient_pagination(authenticated_client):
    client,csrf_headers = authenticated_client
    for i in range(25):
        create_response = client.post("/patients", json={
                "name": f"Vihaan{i}",
                "age": 6,
                "gender": "Male",
                "phone": "8861592626",
                "email": "vihaan@test.com"
            },headers=csrf_headers)
        assert create_response.status_code == 201
    response = client.get("/patients?page=1&per_page=10")
        
    assert response.status_code == 200
    patients_data = response.json()
    patients = patients_data['data']
    assert len(patients) == 10
    assert patients[0]["name"] == "Vihaan0"
    assert patients[-1]["name"] == "Vihaan9"

    response = client.get("/patients?page=2&per_page=10")
            
    assert response.status_code == 200
    patients_data = response.json()
    patients = patients_data['data']
    assert len(patients) == 10
    assert patients[0]["name"] == "Vihaan10"
    assert patients[-1]["name"] == "Vihaan19"

    response = client.get("/patients?page=3&per_page=10")
                
    assert response.status_code == 200
    patients_data = response.json()
    patients = patients_data['data']
    assert len(patients) == 5
    assert patients[0]["name"] == "Vihaan20"
    assert patients[-1]["name"] == "Vihaan24"
    assert patients_data['page'] == 3
    assert patients_data['last_page'] == 3
    assert patients_data["total"] == 25
    assert patients_data["per_page"] == 10

    response = client.get("/patients?page=1&per_page=15")
                    
    assert response.status_code == 200
    patients_data = response.json()
    patients = patients_data['data']
    assert len(patients) == 15
    assert patients_data['total'] == 25
    assert patients_data['page'] == 1
    assert patients_data['last_page'] == 2
    assert patients_data["total"] == 25
    assert patients_data["per_page"] == 15


def test_patient_pagination_page_validation(authenticated_client):
    client,csrf_headers = authenticated_client
    response = client.get("/patients?page=0&per_page=10")
    assert response.status_code == 422

    response = client.get("/patients?page=abc&per_page=10")
    assert response.status_code == 422
def test_patient_pagination_limit_validation(authenticated_client):
    client,csrf_headers = authenticated_client
    response = client.get("/patients?page=1&per_page=150")
    assert response.status_code == 422

   