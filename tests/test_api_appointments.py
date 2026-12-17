def test_create_appointment(authenticated_client):
    client,csrf_headers = authenticated_client
    # Create a patient first
    patient_response = client.post(
        "/patients", 
        json={
            "name": "Test Patient",
            "age": 31,
            "gender": "Male",
            "phone": "9876543210",
            "email": "test@example.com"
        },
        headers=csrf_headers
    ) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()
    assert patient_data["name"] == "Test Patient"
    
    appointment_response = client.post(
        "/appointments", 
        json={
            "patient_id": patient_data["id"],
            "appointment_date": "2026-11-30",
            "appointment_time": "11:00:00",
            "reason": "Consultation"
        },
        headers=csrf_headers
    ) 
    assert appointment_response.status_code == 201
    appointment_data = appointment_response.json()
    assert appointment_data["patient_id"] == patient_data["id"]
    assert appointment_data["date"] == "2026-11-30"
    assert appointment_data["reason"] == "Consultation"
    assert appointment_data["status"] == "Booked"

def test_create_appointment_invalid_date(authenticated_client):    
    client,csrf_headers = authenticated_client
    appointment_response = client.post("/appointments", json={
        "patient_id": 1,
        "appointment_date": "2026-25-45",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    assert appointment_response.status_code == 422
def test_create_appointment_wrong_patient_id(authenticated_client): 
    client,csrf_headers = authenticated_client
    appointment_response = client.post("/appointments", json={
        "patient_id": 999,
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    assert appointment_response.status_code == 404
    assert appointment_response.json()["detail"] == "Patient not found!"

def test_get_appointment(authenticated_client):
    client,csrf_headers = authenticated_client
    # Create a patient first
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()
    assert patient_data["name"] == "Test Patient"
    
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    assert appointment_response.status_code == 201
    appointment_data = appointment_response.json()
    response = client.get(f"/appointments/{appointment_data['id']}") 
    appointment_info = response.json()

    assert response.status_code == 200
    assert appointment_info["patient_id"] == patient_data["id"]
    assert appointment_info["date"] == "2026-11-30"
    assert appointment_info["reason"] == "Consultation"
    assert appointment_info["status"] == "Booked"

def test_get_appointment_not_found(authenticated_client):
    client,csrf_headers = authenticated_client
    response = client.get("/appointments/999",)

    assert response.status_code == 404
    assert response.json()["detail"] == "Appointment not found!"

def test_get_appointments_by_patient(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response1 = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    appointment_response2 = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-12-01",
        "appointment_time": "10:00:00",
        "reason": "Fever"
    },headers=csrf_headers) 
    assert appointment_response1.status_code == 201
    assert appointment_response2.status_code == 201
    response =  client.get(f"/patients/{ patient_data['id']}/appointments")
    assert response.status_code == 200
    data = response.json() 
    assert len(data) == 2
    assert data[0]["patient_id"] == patient_data["id"]
    assert data[1]["patient_id"] == patient_data["id"]
    assert data[0]["reason"] == "Consultation"
    assert data[1]["reason"] == "Fever"

def test_get_appointments_by_non_existing_patient(authenticated_client):
    client,csrf_headers = authenticated_client
    response =  client.get(f"/patients/999/appointments")
    assert response.status_code == 404
    assert response.json()["detail"] == "Patient not found!"
def test_get_appointments_by_date(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response1 = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    appointment_response2 = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-12-01",
        "appointment_time": "10:00:00",
        "reason": "Fever"
    },headers=csrf_headers) 
    assert appointment_response1.status_code == 201
    assert appointment_response2.status_code == 201
    response =  client.get("/appointments",params={"appointment_date":"2026-11-30"})
    assert response.status_code == 200
    response_info = response.json()
    data = response_info["data"]
    assert len(data) == 1
    assert data[0]["patient_id"] == patient_data["id"]
    assert data[0]["reason"] == "Consultation"
    assert data[0]["date"] == "2026-11-30"

    response =  client.get("/appointments",params={"appointment_date":"2026-12-01"})
    assert response.status_code == 200
    response_info = response.json()
    data = response_info["data"]
    assert len(data) == 1
    assert data[0]["patient_id"] == patient_data["id"]
    assert data[0]["reason"] == "Fever"
    assert data[0]["date"] == "2026-12-01"

def test_appointments_rescheduling(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    
    assert appointment_response.status_code == 201
    appointment_info = appointment_response.json()
    assert appointment_info["date"] == "2026-11-30"

    reschedule_response = client.patch(f"/appointments/{appointment_info['id']}/reschedule",json={
        "new_date":"2026-12-01",
        "new_time":"09:00"
    },headers=csrf_headers)

    assert reschedule_response.status_code == 200

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info["date"] == "2026-12-01"
    assert rescheduled_info["time"] == "09:00:00"
    assert rescheduled_info["status"] == "Booked"
def test_reschedule_visited_appointment(appointment_service,authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    
    assert appointment_response.status_code == 201
    appointment_info = appointment_response.json()
    assert appointment_info["date"] == "2026-11-30"

    #appointment_service.update_appointment_status(appointment_info['id'],"Visited")
    status_response = client.patch(f"/appointments/{appointment_info['id']}/status", json={
            "new_status": "Visited"
        },headers=csrf_headers) 
    assert status_response.status_code == 200
    assert status_response.json()["status"] == "Visited"

    reschedule_response = client.patch(f"/appointments/{appointment_info['id']}/reschedule",json={
        "new_date":"2026-12-01",
        "new_time":"09:00"
    },headers=csrf_headers)

    assert reschedule_response.status_code == 404

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info['detail'] == 'Appointment cannot be rescheduled!'

def test_reschedule_wrong_appointment(authenticated_client):
    client,csrf_headers = authenticated_client
    reschedule_response = client.patch("/appointments/999/reschedule",json={
        "new_date":"2026-12-01",
        "new_time":"09:00"
    },headers=csrf_headers)

    assert reschedule_response.status_code == 404

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info['detail'] == 'Appointment not found!'

def test_reschedule_appointment_wrong_payload(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    
    assert appointment_response.status_code == 201
    appointment_info = appointment_response.json()
    assert appointment_info["date"] == "2026-11-30"

    reschedule_response = client.patch(f"/appointments/{appointment_info['id']}/reschedule",json={  },headers=csrf_headers)

    assert reschedule_response.status_code == 404

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info['detail'] == 'New date or time must be provided!'
def test_appointments_status_update(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    
    assert appointment_response.status_code == 201
    appointment_info = appointment_response.json()
    assert appointment_info["date"] == "2026-11-30"

    reschedule_response = client.patch(f"/appointments/{appointment_info['id']}/status",json={
        "new_status":"Visited",
    },headers=csrf_headers)

    assert reschedule_response.status_code == 200

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info["date"] == "2026-11-30"
    assert rescheduled_info["time"] == "11:00:00"
    assert rescheduled_info["status"] == "Visited"
def test_appointments_status_update_wrong_status(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    
    assert appointment_response.status_code == 201
    appointment_info = appointment_response.json()
    assert appointment_info["date"] == "2026-11-30"

    reschedule_response = client.patch(f"/appointments/{appointment_info['id']}/status",json={
        "new_status":"Test",
    },headers=csrf_headers)

    assert reschedule_response.status_code == 404

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info["detail"] == "Undefined status value!"

def test_appointments_status_update_non_booked_status(authenticated_client):
    client,csrf_headers = authenticated_client
    patient_response = client.post("/patients", json={
        "name": "Test Patient",
        "age": 31,
        "gender": "Male",
        "phone": "9876543210",
        "email": "test@example.com"
    },headers=csrf_headers) 
    assert patient_response.status_code == 201
    patient_data = patient_response.json()   
    appointment_response = client.post("/appointments", json={
        "patient_id": patient_data["id"],
        "appointment_date": "2026-11-30",
        "appointment_time": "11:00:00",
        "reason": "Consultation"
    },headers=csrf_headers) 
    
    assert appointment_response.status_code == 201
    appointment_info = appointment_response.json()
    assert appointment_info["date"] == "2026-11-30"
    first_response = client.patch(f"/appointments/{appointment_info['id']}/status",json={
            "new_status":"Missed",
        },headers=csrf_headers)
    assert first_response.status_code == 200
    assert first_response.json()["status"] == "Missed"
    reschedule_response = client.patch(f"/appointments/{appointment_info['id']}/status",json={
        "new_status":"Cancelled",
    },headers=csrf_headers)

    assert reschedule_response.status_code == 404

    rescheduled_info = reschedule_response.json();
    assert rescheduled_info["detail"] == "Appointment status cannot be changed!"

def test_appointments_by_date_pagination(authenticated_client):
    client,csrf_headers = authenticated_client
    for i in range(25):
        patient_response = client.post("/patients", json={
                "name": f"Vihaan{i}",
                "age": 6,
                "gender": "Male",
                "phone": "8861592626",
                "email": "vihaan@test.com"
            },headers=csrf_headers)
        assert patient_response.status_code == 201
        patient_data = patient_response.json()   
        appointment_response = client.post("/appointments", json={
            "patient_id": patient_data["id"],
            "appointment_date": "2026-11-30",
            "appointment_time": "11:00:00",
            "reason": "Consultation"
        },headers=csrf_headers) 
        assert appointment_response.status_code == 201
    appointments_response = client.get("/appointments",params={"appointment_date":"2026-11-30","page":1,"per_page":10})
    appointment_info = appointments_response.json()
    appointment_data = appointment_info["data"]
    page1_ids = [a["id"] for a in appointment_data]
    assert len(appointment_data) == 10

    appointments_response = client.get("/appointments",params={"appointment_date":"2026-11-30","page":2,"per_page":10})
    appointment_info = appointments_response.json()
    appointment_data = appointment_info["data"]
    page2_ids = [a["id"] for a in appointment_data]
    assert len(appointment_data) == 10

    appointments_response = client.get("/appointments",params={"appointment_date":"2026-11-30","page":3,"per_page":10})
    appointment_info = appointments_response.json()
    appointment_data = appointment_info["data"]
    page3_ids = [a["id"] for a in appointment_data]
    assert len(appointment_data) == 5

    assert set(page1_ids).isdisjoint(page2_ids)
    assert set(page2_ids).isdisjoint(page3_ids)
    assert appointment_info["total"] == 25
    assert appointment_info["last_page"] == 3

    appointments_response = client.get("/appointments",params={"appointment_date":"2026-12-02","page":1,"per_page":10})
    appointment_info = appointments_response.json()
    appointment_data = appointment_info["data"]
    assert len(appointment_data) ==0
    assert appointment_info["total"] == 0
    assert appointment_info["page"] == 1
    assert appointment_info["per_page"] == 10
    assert appointment_info["last_page"] == 0