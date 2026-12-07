import psycopg2
import os
import re
import random
from flask import Flask, request, render_template, session, redirect
from datetime import date
from dotenv import load_dotenv
from werkzeug.security import check_password_hash, generate_password_hash
from psycopg2.errors import UniqueViolation
from datetime import date, timedelta
import time
import requests

load_dotenv()

#Flask
app = Flask(__name__)

# flask session sign on cookie
app.secret_key = os.environ["Flask_secret_key"]

# session expiry and refresh conditions
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=15)
app.config["SESSION_REFRESH_EACH_REQUEST"] = True

# temporary storage for pass and otp
pending_passwords = {}
pending_otps ={}

# render landing page
@app.route("/")
def home():
    return render_template("landing.html")

# render register.html page and register logic
@app.route("/register", methods=["GET","POST"])
def register_page():
    if request.method == "GET":
        return render_template("register.html")

    if request.is_json:
        return {"error" : "This Endpoint only accepts form data, not json"}, 415
    
    username = request.form.get("username","").strip()
    password = request.form.get("password")
    email = request.form.get("email","").strip()

    pattern = r'^[a-zA-Z0-9_]{1,20}$'
    pattern1= r'^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}$'
    pattern2= r'^[a-zA-Z0-9._%+-]+@gmail[.]com$'

    if not re.fullmatch(pattern,username):
        return{"error" : "Username must be only 1-20 characters containing only letters,numbers and underscore"}, 400

    if not re.fullmatch(pattern1,password):
        return{"error" : "password must be atleast 8 characters long with atleast one lowercase, one uppercase, one number"}, 400
        
    if not re.fullmatch(pattern2,email):
        return{"error" : "Enter valid Gmail"}, 400

    if not username or not password or not email:
        return {"error" : "Username, email and password are required"}, 400

    session.clear()
    session.permanent = True
    session["pending_registration"] = {
        "username" : username,
        "email" : email
        }
    
    try:
        pending_passwords[email] = generate_password_hash(password)

        otp= send_otp(email)

        pending_otps[email] = {
                "otp" : otp,
                "created_at" : time.time()
            }
    except Exception:
        clean_up(email)
        return {"error" : "Couldn't send OTP to email, Try again"}, 500
    
    return {"message" : "OTP sent successfully"}, 200

# render doesnt allow port 25 to send mail
# def send_otp(to_email):
#     otp = str(random.randint(100000, 999999))
#     message = EmailMessage()

#     message["Subject"] = "Expense Tracker OTP"
#     message["From"] = os.environ["SMTP_EMAIL"]
#     message["To"] = to_email

#     message.set_content(
#         f"Your OTP is {otp}.\n"
#         "OTP is valid for 5 minutes.\n"
#         "Ignore if you did not request."
#     )

#     with smtplib.SMTP("smtp.gmail.com", 587) as server:
#         server.starttls()
#         server.login(
#             os.environ["SMTP_EMAIL"],
#             os.environ["SMTP_APP_PASSWORD"]
#         )
#         server.send_message(message)
#     return otp

# send otp logic via mail
def send_otp(to_email):
    otp = str(random.randint(100000, 999999))

    url = "https://api.resend.com/emails"

    headers = {
        "Authorization": f"Bearer {os.environ['RESEND_API_KEY']}",
        "Content-Type": "application/json"
    }

    payload = {
        "from": os.environ["RESEND_FROM_EMAIL"],
        "to": [to_email],
        "subject": "Expense Tracker OTP",
        "text": (
            f"Your OTP is {otp}.\n"
            "OTP is valid for 5 minutes.\n"
            "Ignore if you did not request."
        )
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=15
    )

    response.raise_for_status()

    return otp


# OTP verification logic
@app.route("/verifyOTP", methods=["GET","POST"])
def verfiyOTP():
    if request.method == "GET":
        return render_template("verifyOTP.html")

    if request.is_json:
        return {"error" : "This Endpoint only accepts form data, not json"}, 415

    otp = request.form.get("OTP")

    if not otp:
        return {"error" : "otp required"}, 400

    registration = session.get("pending_registration")

    if not registration:
        return {"error" : "Registration session expired. Please register again."}, 401

    email = registration["email"]

    otp_gen = pending_otps.get(email)

    if not otp_gen:
        clean_up(email)
        return {"error" : "OTP not found Register Again"}, 401

    if time.time() - otp_gen.get("created_at")>300:
        clean_up(email)
        return {"error" : "OTP Expired, Register again"}, 401
    
    if otp_gen.get("otp") != otp:
        return {"error" : "Invalid OTP Try Again"}, 400
    
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("INSERT INTO users (username, email, password_hash) VALUES (%s, %s, %s)", (registration["username"], email, pending_passwords[email]))
        conn.commit()

    except UniqueViolation:
        conn.rollback()
        clean_up(email)
        cursor.close()
        conn.close()
        return {"error" : "username or email already exist"}, 401
        
    finally:
        cursor.close()
        conn.close()
            
    clean_up(email)

    return {"message" : "Account created Successfully"}, 201

# clean-up function
def clean_up(email):
    pending_passwords.pop(email, None)
    pending_otps.pop(email, None)
    session.pop("pending_registration", None)
    
# render login.html page and login logic
@app.route("/login", methods=["GET","POST"])
def login_page():
    if request.method == "GET":
        return render_template("login.html")
    
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    pattern = r'^[a-zA-Z0-9_]{1,20}$'
    
    if not re.fullmatch(pattern,username):
        return{"error" : "Username must be only 1-20 characters at max and contain only letters, numbers and underscore"}, 400

    if not username or not password:
        return {"error" : "Username and password cannot be empty"}, 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT id, password_hash FROM users WHERE username=%s", (username,))

        user = cursor.fetchone()

    except Exception:
        return {"error" : "Unknown error occurred"}, 500

    finally:
        cursor.close()
        conn.close()
    
    if user is None or not check_password_hash(user[1], password):
        cursor.close()
        conn.close()
        return {"error" : "Invalid username or password"}, 400

    session.clear()
    session.permanent = True
    session["user_id"] = user[0]

    return {"message" : "User logged in successfully"}, 200

# forgot password logic
@app.route("/forgotpassword", methods = ["GET", "POST"])
def forgot_password():
    if request.method == "GET":
        return render_template("forgotpassword.html")

    email = request.form.get("email", "").strip()

    if not email:
        return {"error" : "email required"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
            
    except Exception:
        return {"error" : "Something went wrong"}

    finally:
        cursor.close()
        conn.close()

    if not user:
        return {"error" : "Email doesn't exist"}, 401
    try:
        otp = send_otp(email)

        pending_otps[email] = {
                    "otp" : otp,
                    "created_at" : time.time()
                }

    except Exception:
        return {"error" : "Unknown error occurred"}, 500
          
    session.clear()
    session["change_pass"] = email
    return {"message" : "OTP sent to mail"}, 200

#verify OTP for password change
@app.route("/verifyOTPpass", methods = ["GET","POST"])
def verifyOTP_pass():
    if request.method == "GET":
        return render_template("verifyOTPpass.html")
    
    if request.is_json:
        return {"error" : "This Endpoint only accepts form data, not json"}, 415

    otp = request.form.get("OTP")

    if not otp:
        return {"error" : "OTP cannot be empty"}, 400
    
    email = session.get("change_pass")
    
    if not email:
        return {"error" : "time expired try again"}, 401

    otp_gen = pending_otps.get(email)

    if not otp_gen:
        return {"error" : "OTP not found, Try again"}, 401
    
    if otp_gen.get("otp") != otp:
        return {"error" : "Invalid OTP, Try Again"}, 400

    if time.time() - otp_gen.get("created_at")> 300:
        pending_otps.pop(email, None)
        return {"error" : "OTP expired, Try Again"}, 401

    pending_otps.pop(email, None)
    session["otp_verified"] = True
    return {"message" : "verified successfully"}, 200

#change password logic
@app.route("/changepassword", methods = ["GET","POST"])
def change_password():
    if not session.get("change_pass") or not session.get("otp_verified"):
        return {"error" : "session expired, Try again"}, 401
    
    if request.method == "GET":
        return render_template("changepassword.html")
    
    if request.is_json:
        return {"error" : "This Endpoint only accepts form data, not json"}, 415

    password = request.form.get("new-password")

    pattern= r'^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}$'
    
    if not re.fullmatch(pattern, password):
        return{"error" : "password must be atleast 8 characters long with atleast one lowercase, one uppercase, one number"}, 400
    
    if not password:
        return {"error" : "password cannot be empty"}, 400

    new_password = generate_password_hash(password)

    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("UPDATE users SET password_hash = %s WHERE email = %s", (new_password, session["change_pass"]))
        conn.commit()

    except Exception:
        conn.rollback()
        return {"error" : "Unknown error occurred"}, 500

    finally:
        cursor.close()
        conn.close()

    session.clear()
    return {"message" : "password changed successfully"}, 200

# render home.html page
@app.route("/home")
def home_page():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("home.html")

# render account page and logic
@app.route("/account")
def account_page():
    if "user_id" not in session:
        return redirect("/login")

    return render_template("account.html")

# show initial details in account page
@app.route("/api/account", methods=["GET"])
def get_account():
    if "user_id" not in session:
        return {"error" : "user authentication required"}, 401
 
    conn = get_db_connection()
    cursor = conn.cursor()
 
    cursor.execute("SELECT username, email FROM users WHERE id = %s", (session["user_id"],)) 
 
    user = cursor.fetchone()
 
    cursor.close()
    conn.close()
 
    if not user:
        return {"error": "user not found"}, 404

    return {
        "username" : user[0],
        "email"  : user[1],
    }, 200

# edit username
@app.route("/api/account/username", methods = ["PUT"])
def edit_username():
    if "user_id" not in session:
        return {"error" : "user authentication required"}, 401

    username = request.form.get("username", "").strip()

    pattern = r'^[a-zA-Z0-9_]{1,20}$'
    
    if not re.fullmatch(pattern,username):
        return{"error" : "Username must be only 1-20 characters containing only letters,numbers and underscore"}, 400

    if not username:
        return {"error" : "username cannot be empty"}, 400
    
    conn = get_db_connection()
    cursor = conn.cursor()
    try:

        cursor.execute("UPDATE users SET username = %s WHERE id = %s", (username, session["user_id"]))

        if cursor.rowcount == 0:
            return {"error": "User not found"}, 404
    
        conn.commit()
        return {"message": "username updated successfully"}, 200
    
    except Exception:
        conn.rollback()
        return {"error": "Failed to update username"}, 500

    finally:
        cursor.close()
        conn.close()


# edit email
@app.route("/api/account/email", methods = ["PUT"])
def edit_email():
    if "user_id" not in session:
        return {"error" : "user authentication required"}, 401

    email = request.form.get("email", "").strip()

    pattern = r'^[a-zA-Z0-9._%+-]+@gmail[.]com$'
            
    if not re.fullmatch(pattern,email):
        return{"error" : "Enter valid Gmail"}, 400

    if not email:
        return {"error" : "email cannot be empty"}, 400
    
    conn = get_db_connection()
    cursor = conn.cursor()

    try:

        cursor.execute("UPDATE users SET email = %s WHERE id = %s", (email, session["user_id"],))

        if cursor.rowcount == 0:
            return {"error": "User not found"}, 404
    
        conn.commit()
        return {"message": "email updated successfully"}, 200
    
    except Exception:
        conn.rollback()
        return {"error": "Failed to update email"}

    finally:
        cursor.close()
        conn.close()

# edit password
@app.route("/api/account/password", methods = ["PUT"])
def edit_password():
    if "user_id" not in session:
        return {"error" : "user authentication required"}, 401

    current_password = request.form.get("current-password", "")
    new_password = request.form.get("new-password", "")

    pattern= r'^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}$'

    if not re.fullmatch(pattern, new_password):
        return{"error" : "password must be atleast 8 characters long with atleast one lowercase, one uppercase, one number"}, 400

    if not current_password:
        return {"error" : "Current password required"}, 400

    if not new_password:
            return {"error" : "New password required"}, 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:

        cursor.execute("SELECT password_hash FROM users WHERE id = %s", (session["user_id"],))
        user = cursor.fetchone()

        if user is None:
            return {"error" : "user not found"}, 404
        
        if not check_password_hash(user[0], current_password):
            return {"error" : "wrong current password"}, 400

        new_password = generate_password_hash(new_password)

        cursor.execute("UPDATE users SET password_hash = %s WHERE id = %s", (new_password, session["user_id"],))
        
        conn.commit()
        return {"message": "password updated successfully"}, 200
    
    except Exception:
        conn.rollback()
        return {"error": "Failed to update password"}, 500

    finally:
        cursor.close()
        conn.close()

# logout logic
@app.route("/logout", methods= ["POST"])
def logout():
    session.clear()
    return redirect("/")
    
# render transactions.html page
@app.route("/transactions")
def transactions_page():
    if "user_id" not in session:
        return redirect("/login")
    return render_template("transactions.html")

# get all api
@app.route("/expenses", methods=["GET"])
def get_expenses_api():
    if "user_id" not in session:
        return {"message": "Login required."}, 401
    from_date = request.args.get("from_date")
    to_date = request.args.get("to_date")
    category = request.args.get("filter_category")
    description = request.args.get("filter_description")
    min_amount = request.args.get("min_amount")
    max_amount = request.args.get("max_amount")
    month = request.args.get("filter_month")

    query = """
        SELECT id, amount, category, description, date
        FROM expenses
        WHERE 1 = 1
    """
    values = []

    if from_date:
        query += " AND date >= %s"
        values.append(from_date)

    if to_date:
        query += " AND date <= %s"
        values.append(to_date)

    if category:
        query += " AND category ILIKE %s"
        values.append(category)

    if description:
        query += " AND description ILIKE %s"
        values.append(description)

    if min_amount:
        query += " AND amount >= %s"
        values.append(min_amount)

    if max_amount:
        query += " AND amount <= %s"
        values.append(max_amount)

    if month:
        query += " AND EXTRACT(MONTH FROM date) = %s"
        values.append(month)

    query += " AND user_id = %s"
    values.append(session["user_id"])
    
    query += " ORDER BY date DESC, id DESC"

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(query, values)
    rows = cursor.fetchall()

    expenses = []
    for row in rows:
        expense = {
            "id": row[0],
            "amount": row[1],
            "category": row[2],
            "description": row[3],
            "date": row[4].isoformat() if row[4] else None
        }
        expenses.append(expense)

    cursor.close()
    conn.close()

    return {"expenses": expenses}

# get expense by id api
@app.route("/expenses/<int:expense_id>", methods=["GET"])
def get_expense_api(expense_id):
    if "user_id" not in session:
        return {"message": "Login required."}, 401
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses WHERE id = %s AND user_id = %s", (expense_id, session["user_id"]))
    row = cursor.fetchone()
    if row:
        expense = {
            "id": row[0],
            "amount": row[1],
            "category": row[2],
            "description": row[3],
            "date": row[4].isoformat() if row[4] else None
        }
        cursor.close()
        conn.close()
        return expense
    cursor.close()
    conn.close()
    return {"message": "Expense not found."}, 404

# add api
@app.route("/expenses", methods=["POST"])
def add_expense_api():
    if "user_id" not in session:
        return {"message": "Login required."}, 401
    data = request.get_json(silent=True)
    is_valid, message = validate_expense_data(data, required=True)
    if not is_valid:
        return {"message": message}, 400
    conn=get_db_connection()
    cursor=conn.cursor()
    cursor.execute("INSERT INTO expenses (amount, category, description, date, user_id) VALUES (%s, %s, %s, %s, %s)",
                    (data.get("amount"), data.get("category"), data.get("description", ""), data.get("date", None), (session["user_id"])))
    conn.commit()
    cursor.close()
    conn.close()
    return {"message": "Expense added successfully."}, 201

# update api
@app.route("/expenses/<int:expense_id>", methods=["PUT"])
def update_expense_api(expense_id):
    if "user_id" not in session:
        return {"message": "Login required."}, 401
    data = request.get_json(silent=True)
    is_valid, message = validate_expense_data(data)
    if not is_valid:
        return {"message": message}, 400
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses WHERE id = %s AND user_id = %s", (expense_id, session["user_id"],))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE expenses SET amount = %s, category = %s, description = %s, date = %s WHERE id = %s AND user_id = %s",
                        (data.get("amount", row[1]), data.get("category", row[2]), data.get("description", row[3]), data.get("date", row[4]), expense_id, session["user_id"],))
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Expense updated successfully."}, 200
    cursor.close()
    conn.close()
    return {"message": "Expense not found."}, 404

# Delete api
@app.route("/expenses/<int:expense_id>", methods=["DELETE"])
def delete_expense_api(expense_id):
    if "user_id" not in session:
        return {"message": "Login required."}, 401
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses WHERE id = %s AND user_id = %s", (expense_id, session["user_id"],))
    row = cursor.fetchone()
    if row:
        cursor.execute("DELETE FROM expenses WHERE id = %s AND user_id = %s", (expense_id, session["user_id"],))
        conn.commit()
        cursor.close()
        conn.close()
        return {"message": "Expense deleted successfully."}, 200
    cursor.close()
    conn.close()
    return {"message": "Expense not found."}, 404

# db connection
def get_db_connection():
    conn = psycopg2.connect(
        host= os.environ["Db_host"],
        port= os.environ["Db_port"],
        database= os.environ["Db_database"],
        user= os.environ["Db_user"],
        password= os.environ["Db_password"]
    )
    return conn

# validation function
def validate_expense_data(data, required=False):
    if not data:
        return False, "No data provided."
    if required and "amount" not in data:
        return False, "Amount is required."
    if "amount" in data and (not isinstance(data["amount"], (int, float)) or data["amount"] <= 0):
        return False, "Enter valid amount"
    if required and "category" not in data:
        return False, "Category is required."
    if "category" in data and (not isinstance(data["category"], str) or data["category"].strip() == ""):
        return False, "Enter valid category"
    if required and "date" not in data:
        return False, "date is required."
    if "date" in data:
        if (not isinstance(data["date"], str)):
            return False, "Enter valid date"
        try:
            v_date= date.fromisoformat(data["date"])
        except ValueError:
            return False, "Enter valid date"
        if v_date.isoformat() != data["date"]:
            return False, "Enter valid date"       
    return True, ""

# prevent caching
@app.after_request
def prevent_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

# run only when executed directly not when imported
if __name__ == "__main__":
    app.run(debug=False)