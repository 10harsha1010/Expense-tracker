# Expense Tracker

A web-based expense tracking application that allows users to manage, monitor, and analyze their personal expenses.

## Overview

Expense Tracker is a Flask-based web application backed by PostgreSQL. It provides user authentication and expense management features, allowing users to record expenses, organize them by category, and monitor their spending.

The application is containerized using Docker and deployed on Render.

### Landing Page

![alt text](screenshots/landing_page.png)

The landing page provides an introduction to the Expense Tracker application, highlighting the purpose of the application and allowing users to navigate to the login or registration pages.

### Registration Page

![alt text](screenshots/register.png)

The registration page allows new users to create an account by providing their username, email address, and password. Email verification through a one-time password (OTP) is used to complete the registration process. It also has a redirect to login page for users already having an account. 

### Login Page

![alt text](screenshots/login.png)

The login page allows registered users to securely access their accounts using their email address and password. User sessions are maintained to provide authenticated access to expense management features.
A forgot password page redirect is available if a user forgets their password.

### Forgot password Page

![alt text](screenshots/forgot_password.png)

The forgot password feature allows users to reset their account password by verifying their registered email address through a one-time password (OTP). Once verified, users can securely set a new password.

### OTP Page

![alt text](screenshots/otp.png)

The OTP verification page allows users to verify their email address by entering a six-digit one-time password sent to their registered email. The OTP is valid for five minutes.

### Home /Add Expense page

![alt text](screenshots/home.png)

The Add Expense page allows users to record new expenses by entering the amount, category, description, and date. Each expense is associated with the logged-in user's account. AN update and delete option is rendered for each record to modify the existing transaction records.

### Transactions Page

![alt text](screenshots/transactions.png)

The Transactions page displays the user's recorded expenses, providing an overview of their spending history. Users can review individual transactions and keep track of their expenses.

### Filter Expenses

![alt text](screenshots/filter.png)

The Filter Expenses feature allows users to narrow down their transaction history based on selected criteria(Amount, Category, Date, Description....), making it easier to find and review specific expenses.

### Update Expense

![alt text](screenshots/update_expense.png)

The Update Expense feature allows users to modify existing expense details, including the amount, category, description, and date, ensuring their transaction records remain accurate.

### Account Page

![alt text](screenshots/account.png)

The Account page displays the user's account information and provides access to account-related options, allowing users to manage their profile and account settings like Username, Password, Email. A logout option is provided for users to logout of their accounts when they are done using the application.

### Update Account info

![alt text](screenshots/update_account.png)

The Update Account Information feature allows users to modify their account details while keeping their profile information up to date.


## Features

- **User Authentication:** Secure user registration and login with password hashing.
- **Email Verification:** OTP-based email verification during registration.
- **Password Recovery:** Reset forgotten passwords through email-based OTP verification.
- **Expense Management:** Add, update, and delete expense records.
- **Transaction History:** View previously recorded expenses.
- **Expense Filtering:** Filter transactions based on amount, category, date, and description.
- **Account Management:** Update username, email, and password.
- **Session Management:** Maintain authenticated user sessions with session expiration and refresh functionality.
- **Data Persistence:** Store user and expense information in a PostgreSQL database.
- **Containerization:** Package the application using Docker for consistent deployment.
- **Cloud Deployment:** Deploy the application on Render.


## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application programming language |
| Flask | Backend web framework |
| PostgreSQL | Relational database |
| HTML | Web page structure |
| CSS | Styling and responsive layouts |
| JavaScript | Client-side interactions |
| Docker | Application containerization |
| Gunicorn | WSGI HTTP server |
| Render | Cloud deployment |
| Resend API | OTP email delivery |
| Git & GitHub | Version control and source code management |



## Application Architecture

The application follows a three-layer architecture:

1. **Frontend:** HTML, CSS, and JavaScript provide the user interface and handle client-side interactions.
2. **Backend:** Flask handles HTTP requests, user authentication, expense management, and application logic. Gunicorn serves the Flask application in production.
3. **Database:** PostgreSQL stores user account information and expense records.

The frontend communicates with the backend through HTTP requests. The backend interacts with PostgreSQL using SQL queries through psycopg2.

Resend API is integrated with the backend to deliver OTP emails for user verification and password recovery.



## Local Installation and Setup

### Prerequisites

Make sure the following are installed:

- Python 3.12 or later
- PostgreSQL
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/10harsha1010/Expense-tracker.git
cd Expense-tracker
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory and configure the following variables:

```env
Db_host=localhost
Db_port=5432
Db_database=expense_tracker
Db_user=your_postgres_username
Db_password=your_postgres_password

Flask_secret_key=your_secret_key

RESEND_API_KEY=your_resend_api_key
RESEND_FROM_EMAIL=Expense Tracker <onboarding@resend.dev>
```

Replace the placeholder values with your local PostgreSQL credentials and Resend API credentials.

### 5. Set Up the Database

Create a PostgreSQL database named `expense_tracker` and configure the required tables.

### 6. Run the Application

```bash
python app.py
```

Open the application in your browser at:

http://localhost:5000



## Docker

The application is containerized using Docker to ensure a consistent runtime environment across development and deployment.

### Build Docker Image

```bash
docker build -t expense-tracker .
```

### Run Docker Container

```bash
docker run -p 5000:5000 --env-file .env expense-tracker
```

The application will be accessible at:

http://localhost:5000

## Deployment

The application is deployed on Render using Docker.

- **Application Hosting:** Render Web Service
- **Database Hosting:** Render PostgreSQL
- **Email Service:** Resend API

Environment variables are configured through the Render dashboard to securely manage database credentials, application secrets, and API keys.



## Live Demo

The application is deployed on Render.

[Expense Tracker – Live Application](https://expense-tracker-app-6n0e.onrender.com/)

## Source Code

[GitHub Repository](https://github.com/10harsha1010/Expense-tracker)
