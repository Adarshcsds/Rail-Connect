# RailConnect 🚆

**RailConnect** is a railway reservation backend built using **FastAPI, Python, SQLAlchemy, and SQLite**. It provides REST APIs for passenger authentication, train discovery, seat booking, PNR-based reservation management, and administrative railway operations.

## Features

### Authentication and Security
- Passenger registration and login
- Secure password hashing using bcrypt
- JWT-based authentication
- Protected routes and role-based admin access
- Logout with token revocation
- Password reset using time-limited tokens

### Railway Management
- Admin-controlled station management
- Add, update, and deactivate trains
- Search trains by source, destination, and journey date
- Check available seats and ticket fares

### Reservation Management
- Book train tickets with passenger details
- Generate unique PNR numbers
- View booking history
- Cancel confirmed bookings
- Restore available seats after cancellation
- Conditional seat updates to help prevent overselling

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| SQLAlchemy | Database ORM |
| SQLite | Database |
| Pydantic | Request validation |
| bcrypt | Password hashing |
| JWT | Authentication |
| Pytest | API testing |

## Project Structure

```text
RailConnect/
│
├── main.py
├── models.py
├── database.py
├── create_tables.py
├── seed_stations.py
├── seed_trains.py
├── test_db.py
│
├── tests/
│   └── test_api.py
│
├── screenshots/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### 1. Clone the repository

```cmd
git clone YOUR_REPOSITORY_URL
cd RailConnect
```

### 2. Create a virtual environment

Python 3.12 is recommended.

```cmd
py -3.12 -m venv venv
```

### 3. Activate the environment

```cmd
venv\Scripts\activate
```

### 4. Install dependencies

```cmd
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create your local `.env` file:

```cmd
copy .env.example .env
```

Set a strong, random `SECRET_KEY` in `.env`.

### 6. Run the application

```cmd
python -m uvicorn main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### 7. Open API documentation

FastAPI Swagger UI:

`http://127.0.0.1:8000/docs`

## API Endpoints

| Feature | Method | Endpoint |
|---|---|---|
| Passenger signup | POST | `/auth/signup` |
| Passenger login | POST | `/auth/login` |
| Logout | POST | `/auth/logout` |
| Forgot password | POST | `/auth/forgot-password` |
| Reset password | POST | `/auth/reset-password` |
| Add station | POST | `/admin/stations` |
| Add train | POST | `/admin/trains` |
| Search trains | GET | `/trains/search` |
| Create booking | POST | `/bookings` |
| View bookings | GET | `/bookings` |
| Cancel booking | POST | `/bookings/{pnr}/cancel` |

For request parameters, schemas, and response examples, refer to the Swagger documentation.

## Running Tests

Run the automated API tests:

```cmd
python -m pytest -v
```

The tests cover:
- Booking lifecycle
- Invalid login rejection

Latest local test result: **2 passed**.

## Screenshots

The following screenshots demonstrate the tested application workflows.

### 1. Authentication

| Signup | Login |
|---|---|
| ![Signup](screenshots/Signup.png) | ![Login](screenshots/login.png) |

### 2. Authentication Security

![Failed Login](screenshots/WrongLogin.png)

### 3. Password Recovery

| Forgot Password | Reset Password |
|---|---|
| ![Forgot Password](screenshots/forgotpassword.png) | ![Reset Password](screenshots/resetpassword.png) |

### 4. Admin Train Management

![Admin Add Train](screenshots/posttrainadmin.png)

### 5. Train Search

![Train Search](screenshots/gettrains.png)

### 6. Ticket Booking and PNR

![Booking PNR](screenshots/bookingPNR.png)

### 7. Booking History and Cancellation

| Booking History | Cancellation |
|---|---|
| ![View Booking](screenshots/viewbooking.png) | ![Cancelled Booking](screenshots/deleteBooking.png) |

### 8. Automated Test Results

![All Tests Passed](screenshots/Allpassed.png)

## Development Notes

- The project uses SQLite for local development.
- The default development admin credentials are `admin@railconnect.example` and `AdminPass123`, if the development admin seed is enabled.
- Change or remove demo credentials before any production deployment.
- The development password-reset flow is a simulation, not a production email delivery system.
- Never commit `.env`, database files, access tokens, passwords, or reset tokens.

## Future Improvements

- PostgreSQL integration
- Frontend passenger booking interface
- Online payment gateway
- Email/SMS booking notifications
- Production password-reset delivery
- Deployment with production-grade configuration

---

**RailConnect — A Railway Reservation REST API built with FastAPI.**