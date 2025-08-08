Mass Mailing System - Backend API
This repository contains the backend API for a robust, scalable, and secure Mass Mailing System. The API is built with Python and Flask, following industry-standard practices for security, performance, and maintainability.

Project Status (as of August 8, 2025): The backend API is complete and fully functional. All core features, from user authentication to asynchronous email sending, have been implemented and hardened. The project is now ready for the development of the frontend client application.

Features Implemented
The backend provides a comprehensive set of features through a secure REST API:

Secure User Authentication:

JWT-based authentication with short-lived access tokens and long-lived refresh tokens.

Strong password policies and secure password hashing (werkzeug).

Server-side JWT blocklisting using Redis for immediate and secure logout.

Core API for Resource Management:

Full CRUD (Create, Read, Update, Delete) functionality for:

Contact Lists

Contacts within lists

Email Templates

Campaigns

Strict ownership checks on every endpoint to ensure users can only access their own data.

Asynchronous Task Processing:

Integration with Celery and Redis to handle long-running tasks without blocking the API.

Asynchronous sending of bulk email campaigns.

Background processing for bulk contact imports from CSV files.

Security Hardening:

Rate Limiting on sensitive endpoints (like login and registration) to prevent brute-force and denial-of-service attacks.

Input Validation on all incoming data using Marshmallow schemas to prevent injection and malformed data errors.

CORS configured to allow requests from the future frontend application.

Email Compliance & Reputation Management:

Automatic injection of CAN-SPAM compliant footers into every email, including the sender's physical address.

Generation of unique, one-click unsubscribe links for every recipient.

A dedicated webhook endpoint to handle bounce and complaint notifications from Email Service Providers (ESPs), allowing for automatic list hygiene.

Technology Stack
Backend Framework: Flask

Database: MySQL

ORM: Flask-SQLAlchemy

Database Migrations: Flask-Migrate

Asynchronous Tasks: Celery

Message Broker / Cache: Redis

Authentication: Flask-JWT-Extended

API Validation: Flask-Marshmallow

Security: Flask-Limiter, Flask-Cors

Prerequisites
Before you begin, ensure you have the following installed on your local machine:

Python (3.8+)

MySQL Server

Redis Server

Setup and Installation
Follow these steps to get the backend server running locally.

1. Clone the Repository:

git clone <your-repository-url>
cd mass-mailing-system/server

2. Create and Activate Virtual Environment:

# Create the virtual environment
python3 -m venv venv

# Activate it (macOS/Linux)
source venv/bin/activate

# Activate it (Windows)
# venv\Scripts\activate

3. Install Dependencies:

pip install -r requirements.txt

4. Configure Environment Variables:

Create a file named .env in the server/ directory.

Copy the contents of .env.example (if provided) or create it from scratch.

Fill in your actual credentials for DATABASE_URL, JWT_SECRET_KEY, and REDIS_URL.

Example .env file:

DATABASE_URL="mysql+mysqlconnector://user:password@localhost/dbname"
JWT_SECRET_KEY="a-very-long-and-random-secret-key"
REDIS_URL="redis://localhost:6379/0"

5. Set Up the Database:

Ensure your MySQL and Redis servers are running.

Create a new database in MySQL that matches the name in your DATABASE_URL.

Run the database migrations to create all the necessary tables:

# Set the Flask app environment variable
export FLASK_APP=run.py

# Initialize the migration folder (only run once)
flask db init

# Create the migration script
flask db migrate -m "Initial models setup"

# Apply the migration to the database
flask db upgrade

Running the Application
The application requires two separate processes to run concurrently. Open two terminals in the server/ directory and activate the virtual environment in both.

Terminal 1: Start the Flask API Server

python run.py

The API server will be running on http://127.0.0.1:5001.

Terminal 2: Start the Celery Worker

# Note: We run this from the parent directory to ensure correct module resolution
cd .. 
celery -A server.celery_worker.celery worker --loglevel=info

The Celery worker will connect to Redis and wait for background tasks.

API Usage and Testing
The API is now live and ready to be tested.

Use an API client like Postman or Insomnia to interact with the endpoints.

For detailed information on all available endpoints, request bodies, and responses, please refer to the docs/API_SPEC.md file.

Remember to first /auth/register a user and then /auth/login to get a JWT. All subsequent requests to the /api/v1/* endpoints must include this token in the Authorization: Bearer <token> header.

Next Steps
With the backend complete, the next phase of the project is to build the frontend React application in the client/ directory. The frontend will consume this API to provide a rich user interface for managing and sending mass email campaigns.