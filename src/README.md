# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Sign up for activities
- View active announcements and, when signed in, manage all announcements

## Getting Started

1. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

2. Run the application:

   ```
   uvicorn src.app:app --reload
   ```

3. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

Run these commands from the repository root with MongoDB running on `localhost:27017`.
The first initialization adds an example announcement if none exist. Deleting all
announcements does not recreate it on subsequent starts.

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities with their details and current participant count |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up for an activity                                             |
| POST   | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Remove a student from an activity |
| GET    | `/activities/days` | List days with activities |
| POST   | `/auth/login` | Sign in with JSON `{"username": "...", "password": "..."}` and receive an HTTP-only session cookie |
| GET    | `/auth/check-session` | Get the current signed-in user from the session cookie |
| POST   | `/auth/logout` | Revoke the current session |
| GET    | `/announcements` | List currently visible announcements |
| GET    | `/announcements/manage` | List all announcements (sign-in required) |
| POST   | `/announcements` | Create an announcement (sign-in required) |
| PUT    | `/announcements/{id}` | Replace an announcement (sign-in required) |
| DELETE | `/announcements/{id}` | Delete an announcement (sign-in required) |

Activity signup and unregister requests also require a `teacher_username` query
parameter.

Announcement writes accept JSON with `message` (1–500 characters, not just whitespace),
`expiration_date` (required, `YYYY-MM-DD`), and `start_date` (optional,
`YYYY-MM-DD` or `null`). The start date cannot be after the expiration date.
Dates are UTC calendar days; both boundaries are inclusive. Management lists
include scheduled and expired announcements. Login and session checking now use
the session cookie rather than a username supplied in the query string; clients
using the former login query parameters must send JSON instead.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Announcements** - Uses a MongoDB-generated identifier:
   - Message
   - Optional start date and required expiration date

3. **Teachers and sessions** - Teacher accounts authenticate management actions
   with a server-validated, expiring session.

Data is stored in MongoDB.
