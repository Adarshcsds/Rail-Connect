import uuid
from datetime import date, timedelta
from fastapi.testclient import TestClient
from main import app
from main import start

client = TestClient(app)
start()
def auth(email, password):
    return {"Authorization":"Bearer "+client.post("/auth/login",json={"email":email,"password":password}).json()["access_token"]}
def test_booking_lifecycle():
    client.get("/") # triggers startup in TestClient context
    admin=auth("admin@railconnect.example","AdminPass123")
    for data in [{"name":"New Delhi","code":"NDLS","city":"New Delhi"},{"name":"Kanpur Central","code":"CNB","city":"Kanpur"}]: client.post("/admin/stations",json=data,headers=admin)
    client.post("/admin/trains",json={"train_number":"12004","name":"Shatabdi Express","source_code":"NDLS","destination_code":"CNB","departure_time":"06:00","arrival_time":"11:00","fare":900,"available_seats":2},headers=admin)
    email=f"passenger-{uuid.uuid4().hex[:8]}@example.com"
    assert client.post(
        "/auth/signup",
        json={
            "full_name": "Test Passenger",
            "email": email,
            "password": "Passenger123"
        }
    ).status_code == 201

    h=auth(email,"Passenger123")
    journey=str(date.today()+timedelta(days=1))
    assert client.get(f"/trains/search?source=NDLS&destination=CNB&journey_date={journey}").json()["trains"][0]["available_seats"]==2
    booking=client.post("/bookings",json={"train_number":"12004","journey_date":journey,"passengers":1},headers=h); assert booking.status_code==201
    pnr=booking.json()["pnr"]; assert client.post(f"/bookings/{pnr}/cancel",headers=h).status_code==200
    assert client.post(f"/bookings/{pnr}/cancel",headers=h).status_code==409
def test_rejects_bad_login():
    assert client.post("/auth/login",json={"email":"admin@railconnect.example","password":"wrong"}).status_code==401
