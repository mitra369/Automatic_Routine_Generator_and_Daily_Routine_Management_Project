from flask import *
import re
import os
from werkzeug.utils import secure_filename
# from passlib.hash import sha256_crypt
from flask_mail import Mail, Message
from itsdangerous import URLSafeTimedSerializer
from werkzeug.security import generate_password_hash, check_password_hash
import mysql.connector
import secrets
from datetime import datetime, timedelta
from flask_mysqldb import MySQL
import uuid
import random
import datetime


app = Flask(__name__)
app.secret_key = secrets.token_hex(16)


app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = 'sdpprojects22@gmail.com'  
app.config['MAIL_PASSWORD'] = 'nzxw duws rilh prpz'
mail = Mail(app)

app.config['SECURITY_PASSWORD_SALT'] = 'your_salt_here'
serializer = URLSafeTimedSerializer(app.secret_key)



app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

app.config['MAX_CONTENT_LENGTH'] = 1 * 1024 * 1024  



DEFAULT_IMAGE = 'static/uploads/default.jpg'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


mydb = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="sample2"
)


def execute_query(query, params=(), fetch=False):
    cursor = mydb.cursor(dictionary=True)
    cursor.execute(query, params)
    if fetch:
        result = cursor.fetchall()
        cursor.close()
        return result
    mydb.commit()
    cursor.close()


def send_email(subject, recipients, body):
    """
    Send an email to one or multiple recipients using BCC (Blind Carbon Copy).
    :param subject: Subject of the email
    :param recipients: A single email or a list of emails
    :param body: Email body text
    """
    if isinstance(recipients, str):
        recipients = [recipients]  

    msg = Message(subject, sender=app.config['MAIL_USERNAME'], recipients=[]) 
    msg.bcc = recipients  
    msg.body = body
    mail.send(msg)




@app.route('/')
def index():
    return render_template('home.html')





@app.route('/student_register', methods=['POST', 'GET'])
def student_register():
    if request.method == 'POST':
        user_type = "student"
        department = request.form.get('department')
        session = request.form.get('session')
        designation = request.form.get('designation')
        email = request.form.get('email')
        password = request.form.get('password')
        confirmPassword = request.form.get('confirmPassword')

        if password != confirmPassword:
            flash("Passwords do not match!", "error")
            return render_template('student_register.html', department=department, session=session, designation=designation, email=email)

        cursor = mydb.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            flash("Email is already registered!", "error")
            return render_template('student_register.html', department=department, session=session, designation=designation)

        cursor.execute("""
            INSERT INTO users (user_type, department, session, designation, email, password)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_type, department, session, designation, email, password))

        mydb.commit()
        flash("Registration successful!", "success")
        return redirect(url_for('login'))

    return render_template('student_register.html')


@app.route('/teacher_register',  methods=['POST', 'GET'])
def teacher_register():
    if request.method == 'POST':
        user_type = "teacher"
        department = request.form.get('department')
        designation = request.form.get('designation')
        email = request.form.get('email')
        password = request.form.get('password')
        confirmPassword = request.form.get('confirmPassword')

        if password != confirmPassword:
            flash("Passwords do not match!", "error")
            return render_template('teacher_register.html', department=department, designation=designation, email=email)

        cursor = mydb.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            flash("Email is already registered!", "error")
            return render_template('teacher_register.html', department=department, designation=designation)

        cursor.execute("""
            INSERT INTO users (user_type, department, designation, email, password)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_type, department, designation, email, password))

        mydb.commit()
        flash("Registration successful!", "success")
        return redirect(url_for('login'))

    return render_template('teacher_register.html')


@app.route('/staff_register',  methods=['POST', 'GET'])
def staff_register():
    if request.method == 'POST':
        user_type = "staff"
        department = request.form.get('department')
        email = request.form.get('email')
        password = request.form.get('password')
        confirmPassword = request.form.get('confirmPassword')

        if password != confirmPassword:
            flash("Passwords do not match!", "error")
            return render_template('staff_register.html', department=department, email=email)

        cursor = mydb.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        if cursor.fetchone():
            flash("Email is already registered!", "error")
            return render_template('staff_register.html', department=department, session=session)

        cursor.execute("""
            INSERT INTO users (user_type, department, email, password)
            VALUES (%s, %s, %s, %s)
        """, (user_type, department, email, password))

        mydb.commit()
        flash("Registration successful!", "success")
        return redirect(url_for('login'))

    return render_template('staff_register.html')


@app.route('/login', methods=['POST', 'GET'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        query = "SELECT * FROM users WHERE email = %s"
        result = execute_query(query, (email,), fetch=True)

        if result:
            user = result[0]
            if password == user['password']:
                if user['confirmed'] == 1:
                    session['loggedin'] = True
                    session['id'] = user['id']
                    session['email'] = user['email']
                    session['user_type'] = user['user_type']
                    session['designation'] = user['designation']
                    session['name'] = user['name']
                    session['session'] = user['session']
                    session['photo'] = user['photo']

                    if session['user_type'] == "staff":
                        return redirect(url_for('staff_view_routine'))
                    elif session['user_type'] == "teacher":
                        return redirect(url_for('teacher_view_routine'))

                    elif session['user_type'] == "admin":
                        return redirect(url_for('admin_view_routine'))
                    elif session['user_type'] == "student":
                        if session['designation'] == "cr_acr":
                            return redirect(url_for('student_cr_acr_view_routine'))
                        elif session['designation'] == "general":
                            return redirect(url_for('student_general_view_routine'))
                else:
                    flash('Account not confirmed! Please try again later!', 'error')
            else:
                flash('Invalid password!', 'error')
        else:
            flash('Invalid email!', 'error')

    return render_template('login.html')



































# student_cr_acr

# @app.route('/student_cr_acr_dashbord')
# def student_cr_acr_dashbord():
#     if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":
#         return render_template('student_cr_acr_dashbord.html')


@app.route('/student_cr_acr_view_routine')
def student_cr_acr_view_routine():
    if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":

        routines = execute_query(
            "SELECT * FROM routine ORDER BY session, day, period", fetch=True)

        lab_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM lab", fetch=True)
        theory_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM theory", fetch=True)

        unique_sessions = sorted(set([row['assign_session'] for row in lab_sessions] +
                                     [row['assign_session'] for row in theory_sessions]))

        return render_template("student_cr_acr_view_routine.html", routines=routines,
                               unique_sessions=unique_sessions, student_session=session['session'], photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/student_cancel_class')
def student_cancel_class():
    if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":
        return render_template('student_cancel_class.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))




@app.route('/student_cr_acr_edit_profile')
def student_cr_acr_edit_profile():
    if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":
        return render_template('student_cr_acr_edit_profile.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))

@app.route('/student_cr_acr_view_routine_by_date')
def student_cr_acr_view_routine_by_date():
    if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":
        return render_template('student_cr_acr_view_routine_by_date.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))

@app.route('/student_cr_acr_notice')
def student_cr_acr_notice():
    if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":
        query = "SELECT * FROM notifications WHERE session = %s AND status = 0 ORDER BY updated_at DESC;"
        notifications = execute_query(query, (session['session'],), fetch=True)
        return render_template('student_cr_acr_notice.html',notifications=notifications, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))























# student_general


# @app.route('/student_general_dashbord')
# def student_general_dashbord():
#     if 'loggedin' in session and session['designation'] == "general" and session['user_type'] == "student":
#         return render_template('student_general_dashbord.html')


@app.route('/student_general_view_routine')
def student_general_view_routine():
    if 'loggedin' in session and session['designation'] == "general" and session['user_type'] == "student":

        routines = execute_query(
            "SELECT * FROM routine ORDER BY session, day, period", fetch=True)

        lab_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM lab", fetch=True)
        theory_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM theory", fetch=True)

        unique_sessions = sorted(set([row['assign_session'] for row in lab_sessions] +
                                     [row['assign_session'] for row in theory_sessions]))

        return render_template("student_general_view_routine.html", routines=routines,
                               unique_sessions=unique_sessions, student_session=session['session'], photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))




@app.route('/student_general_view_routine_by_date')
def student_general_view_routine_by_date():
    if 'loggedin' in session and session['designation'] == "general" and session['user_type'] == "student":
        return render_template('student_general_view_routine_by_date.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))

@app.route('/student_general_notice')
def student_general_notice():
    if 'loggedin' in session and session['designation'] == "general" and session['user_type'] == "student":
        query = "SELECT * FROM notifications WHERE session = %s AND status = 0  ORDER BY updated_at DESC;"
        notifications = execute_query(query, (session['session'],), fetch=True)
        return render_template('student_general_notice.html',notifications=notifications, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))





















# teacher


# @app.route('/teacher_dashbord')
# def teacher_dashbord():
#     if 'loggedin' in session and session['user_type'] == "teacher":
#         return render_template('teacher_dashbord.html')


@app.route('/teacher_view_routine')
def teacher_view_routine():
    if 'loggedin' in session and session['user_type'] == "teacher":

        routines = execute_query(
            "SELECT * FROM routine ORDER BY session, day, period", fetch=True)

        lab_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM lab", fetch=True)
        theory_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM theory", fetch=True)

        unique_sessions = sorted(set([row['assign_session'] for row in lab_sessions] +
                                     [row['assign_session'] for row in theory_sessions]))

        return render_template("teacher_view_routine.html", routines=routines,
                               unique_sessions=unique_sessions, teacher_name=session['name'], photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/teacher_reschedul_class')
def teacher_reschedul_class():
    if 'loggedin' in session and session['user_type'] == "teacher":
        return render_template('teacher_reschedul_class.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/teacher_cancel_class')
def teacher_cancel_class():
    if 'loggedin' in session and session['user_type'] == "teacher":
        return render_template('teacher_cancel_class.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/teacher_notice')
def teacher_notice():
    if 'loggedin' in session and session['user_type'] == "teacher":
        notifications = execute_query(
            "SELECT * FROM notifications WHERE status = 0  ORDER BY updated_at DESC", fetch=True)
        return render_template('teacher_notice.html', notifications=notifications, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/teacher_update_status')
def teacher_update_status():
    if 'loggedin' in session and session['user_type'] == "teacher":
        query = "SELECT * FROM notifications WHERE posted_by = %s  ORDER BY updated_at DESC;"
        notifications = execute_query(query, (session['name'],), fetch=True)
        return render_template('teacher_update_status.html', notifications=notifications, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))



@app.route('/teacher_accept_requested', methods=['GET', 'POST'])
def teacher_accept_requested():
    if 'loggedin' in session and session['user_type'] == "teacher":
        if request.method == 'POST':
            notification_id = request.form.get('notification_id')
            action = request.form.get('action')
          
            if action == 'add':
                query = "UPDATE notifications SET status = 0 WHERE id = %s"
                execute_query(query, (notification_id,))
                
                query_2 = """
                    SELECT * FROM notifications where id = %s
                """
                result = execute_query(query_2, (notification_id,), fetch=True)

                result = result[0]

                old_date = result['old_date']
                new_date = result['new_date']



                old_date = result['old_date']
                new_date = result['new_date']


                old_date_obj = datetime.datetime.strptime(old_date, "%d/%m/%Y")
                new_date_obj = datetime.datetime.strptime(new_date, "%d/%m/%Y")


                formatted_old_date = old_date_obj.strftime("%Y-%m-%d")
                formatted_new_date = new_date_obj.strftime("%Y-%m-%d")

                old_day = old_date_obj.strftime("%A")
                new_day = new_date_obj.strftime("%A")

                time_slots = {
                    1: "9:20 - 10:20",
                    2: "10:20 - 11:20",
                    3: "11:20 - 12:20",
                    4: "12:20 - 1:20",
                    5: "2:00 - 3:00",
                    6: "3:00 - 4:00",
                    7: "4:00 - 5:00",
                }
                old_time_slot = time_slots.get(result['old_period'])
                new_time_slot = time_slots.get(result['new_period'])


                query = """
                    INSERT INTO routine_updates 
                        (session, date, day, period, time_slot, course_code, course_name, teacher, class_room, status, description, updated_by)
                    VALUES 
                        (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'swaped', %s, %s),
                        (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'swaped', %s, %s)
                    """
                
                execute_query(query, (
                    result['session'], formatted_old_date, old_day, result['old_period'], old_time_slot, result['new_course_code'], result['new_course_title'], result['posted_to'], result['new_class_room'], result['description'], result['posted_to'],
                    result['session'], formatted_new_date, new_day, result['new_period'], new_time_slot, result['course_code'], result['course_title'], result['posted_by'], result['class_room'], result['description'], result['posted_by']
                ))

                query5 = """SELECT email FROM users WHERE name = %s"""
                users = execute_query(query5, (result['posted_by'],), fetch=True)
                recipients5 = [user['email'] for user in users]

                if recipients5:
                    send_email(
                        subject="Request Accepted" ,
                        recipients = recipients5, 
                        body=f"""
Your request has been accepted.

By {result['posted_to']}.

Thank You.
"""
                    )


                query2 = """SELECT email FROM users WHERE session = %s"""
                users = execute_query(query2, (result['session'],), fetch=True)
                recipients = [user['email'] for user in users]

                if recipients:
                    send_email(
                        subject="Important Notice: Class Swaped",
                        recipients=recipients,
                        body=f"""
Dear Students,

This is an announcement for all students in session {result['session']}. 

Your class has been Swaped:

Course Details:

1.
- Course Code: {result['course_code']}
- Course Title: {result['course_title']}
Schedule:
- Date: {formatted_old_date} ({old_day})
- Period: {result['old_period']}

2.
- Course Code: {result['new_course_code']}
- Course Title: {result['new_course_title']}
Schedule:
- Date: {formatted_new_date} ({new_day})
- Period: {result['new_period']}


This change was updated by {result['posted_by']}.

Thank you.
"""
                    )


              
            elif action == 'reject':
                query = "UPDATE notifications SET status = -1 WHERE id = %s"
                execute_query(query, (notification_id,))

                query5 = """SELECT email FROM users WHERE name = %s"""
                users = execute_query(query5, (result['posted_by'],), fetch=True)
                recipients5 = [user['email'] for user in users]

                if recipients5:
                    send_email(
                    subject="Request Rejected" ,
                    recipients = recipients5 , 
                    body=f"""
Your request has been rejected.

By {result['posted_to']}.

Thank You.
"""
                )


            
            flash("Notification updated successfully", "success")
            return redirect(url_for('teacher_accept_requested'))
        
        # Handle GET request as before
        query = "SELECT * FROM notifications WHERE posted_to = %s AND status = 1 ORDER BY updated_at DESC;"
        notifications = execute_query(query, (session['name'],), fetch=True)
        return render_template('teacher_accept_requested.html', notifications=notifications, photo=session['photo'])
    
    flash("Please login first.", "error")
    return redirect(url_for('login'))











@app.route('/teacher_reschedule_class_function', methods=['POST'])
def teacher_reschedule_class_function():
    if 'loggedin' in session and session['user_type'] == "teacher":
        session_name = request.form.get('session')
        old_date = request.form.get('old_date')
        old_period = int(request.form.get('old_period'))
        new_date = request.form.get('new_date')
        new_period = int(request.form.get('new_period'))
        reschedule_description = request.form.get('reschedule_description')

        old_date_obj = datetime.datetime.strptime(old_date, "%Y-%m-%d")
        new_date_obj = datetime.datetime.strptime(new_date, "%Y-%m-%d")

        old_date_formatted = old_date_obj.strftime("%d/%m/%Y")
        new_date_formatted = new_date_obj.strftime("%d/%m/%Y")

        old_day = old_date_obj.strftime("%A")
        new_day = new_date_obj.strftime("%A")

        deadline_old = old_date_obj - datetime.timedelta(days=1)
        deadline_new = new_date_obj - datetime.timedelta(days=1)

        current_time = datetime.datetime.now()

        if current_time > deadline_old or current_time > deadline_new:
            flash("Rescheduling must be requested at least 1 day in advance for both old and new dates.", "error")
            return redirect(url_for('teacher_reschedul_class'))

        
        query1 = """
            SELECT course_code, course_name, teacher, class_room 
            FROM routine
            WHERE day = %s AND session = %s AND period = %s
        """
        result = execute_query(query1, (old_day, session_name, old_period), fetch=True)

        if not result:
            flash("No class found for the specified session, date, and period.", "error")
            return redirect(url_for('teacher_reschedul_class'))

        result = result[0]

        time_slots = {
            1: "9:20 - 10:20",
            2: "10:20 - 11:20",
            3: "11:20 - 12:20",
            4: "12:20 - 1:20",
            5: "2:00 - 3:00",
            6: "3:00 - 4:00",
            7: "4:00 - 5:00",
        }
        old_time_slot = time_slots.get(old_period)
        new_time_slot = time_slots.get(new_period)

        if session['name'] != result['teacher']:
            flash("This selected period is not your period.", "error")
            return redirect(url_for('teacher_reschedul_class'))
        
        updated_by = session['name']
        # NEW DATE

        if new_day in ['Thursday', 'Friday']:
            flash("You cannot reschedule a class to a weekend.", "error")
            return redirect(url_for('teacher_reschedul_class'))


        query_check_main = """
        SELECT * FROM routine
        WHERE day = %s AND session = %s AND period = %s
        """
        existing_class_main = execute_query(query_check_main, (new_day, session_name, new_period), fetch=True)

        if existing_class_main:
            query_check_updates = """
            SELECT * FROM routine_updates
            WHERE day = %s AND session = %s AND period = %s AND date = %s AND status IN ('rescheduled', 'canceled')
            """
            existing_override = execute_query(query_check_updates, (new_day, session_name, new_period, new_date), fetch=True)
            existing_class_main = existing_class_main[0]
            if not existing_override:
                if existing_class_main['teacher'] == 'EX':
                    flash("A class already exists in this period. You can only reschedule if it's marked as rescheduled or canceled.", "error")
                    return redirect(url_for('teacher_reschedul_class'))
                else:

                    query_check_class = """
                        SELECT * FROM routine 
                        WHERE teacher = %s AND day = %s AND period = %s;
                    """
                    check_new = execute_query(query_check_class, (existing_class_main['teacher'], old_day, old_period), fetch=True)

                    if check_new :
                        flash(f"The teacher {existing_class_main['teacher']} has already a class on your period", "error")
                        return redirect(url_for('teacher_reschedul_class'))
                    
                    else :

                        query3 = """
                            INSERT INTO notifications 
                                (current_date2, session, type, course_code, course_title, old_date, old_period, new_date, new_period, class_room, posted_by, posted_to, description, status, new_course_code, new_course_title, new_class_room )
                            VALUES 
                                (%s, %s, 'swaped', %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 1, %s, %s, %s)
                            """
                        execute_query(query3, (
                                datetime.datetime.now().strftime("%d/%m/%Y"), session_name,  result['course_code'], result['course_name'], old_date_formatted, old_period, new_date_formatted, new_period, result['class_room'], updated_by, existing_class_main['teacher'], reschedule_description, existing_class_main['course_code'], existing_class_main['course_name'], existing_class_main['class_room']
                            ))

                        flash(f"Request sent to the teacher {existing_class_main['teacher']}", "success")
                        return redirect(url_for('teacher_reschedul_class'))

        else:

            query_check_added = """
            SELECT * FROM routine_updates
            WHERE day = %s AND session = %s AND period = %s AND date = %s AND status = 'added'
            """
            already_added = execute_query(query_check_added, (new_day, session_name, new_period, new_date), fetch=True)

            if already_added:
                flash("A class has already been added to this period. Choose a different time.", "error")
                return redirect(url_for('teacher_reschedul_class'))





        query = """
        INSERT INTO routine_updates 
            (session, date, day, period, time_slot, course_code, course_name, teacher, class_room, status, description, updated_by)
        VALUES 
            (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'rescheduled', %s, %s),
            (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'added', %s, %s)
        """
        execute_query(query, (
            session_name, old_date, old_day, old_period, old_time_slot, result['course_code'], result['course_name'], result['teacher'], result['class_room'], reschedule_description, updated_by,
            session_name, new_date, new_day, new_period, new_time_slot, result['course_code'], result['course_name'], result['teacher'], result['class_room'], reschedule_description, updated_by
        ))



        query2 = """SELECT email FROM users WHERE session = %s"""
        users = execute_query(query2, (session_name,), fetch=True)
        recipients = [user['email'] for user in users]

        if recipients:
            send_email(
                subject="Important Notice: Class Rescheduled",
                recipients=recipients,
                body=f"""
Dear Students,

This is an announcement for all students in session {session_name}. 

Your class has been rescheduled:

Course Details:
- Course Code: {result.get('course_code', 'N/A')}
- Course Title: {result.get('course_name', 'N/A')}

Old Schedule:
- Date: {old_date_formatted} ({old_day})
- Period: {old_period}

New Schedule:
- Date: {new_date_formatted} ({new_day})
- Period: {new_period}

This change was updated by {session.get('name', 'the administration')}.

Thank you.
"""
            )

        query3 = """
        INSERT INTO notifications 
            (current_date2, session, type, course_code, course_title, old_date, old_period, new_date, new_period, class_room, posted_by, description, status)
        VALUES 
            (%s, %s, 'Rescheduled', %s, %s, %s, %s, %s, %s, %s, %s, %s, 0)
        """
        execute_query(query3, (
            datetime.datetime.now().strftime("%d/%m/%Y"), session_name,  result['course_code'], result['course_name'], old_date_formatted, old_period, new_date_formatted, new_period, result['class_room'], updated_by, reschedule_description
        ))

        flash("Class rescheduled successfully!", "success")
        return redirect(url_for('teacher_reschedul_class'))

    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/teacher_cancel_class_function', methods=['POST'])
def teacher_cancel_class_function():
    if 'loggedin' in session and session['user_type'] == "teacher":
        session_name = request.form.get('session')
        old_date = request.form.get('old_date')
        old_period = int(request.form.get('old_period'))
        cancel_description = request.form.get('cancel_description')

        old_date_obj = datetime.datetime.strptime(old_date, "%Y-%m-%d")
        old_date_formatted = old_date_obj.strftime("%d/%m/%Y")

        deadline = old_date_obj - datetime.timedelta(days=1)
        deadline = deadline.replace(hour=23, minute=59, second=59)

        current_time = datetime.datetime.now()

        if current_time > deadline:
            flash("Cancellation must be requested at least 1 day in advance.", "error")
            return redirect(url_for('teacher_cancel_class'))

        old_day = old_date_obj.strftime("%A")

        query1 = """
            SELECT course_code, course_name, teacher, class_room 
            FROM routine
            WHERE day = %s AND session = %s AND period = %s
        """
        result = execute_query(query1, (old_day, session_name, old_period), fetch=True)

        if not result:
            flash("No class found for the specified session, date, and period.", "error")
            return redirect(url_for('teacher_cancel_class'))

        result = result[0]

        time_slots = {
            1: "9:20 - 10:20",
            2: "10:20 - 11:20",
            3: "11:20 - 12:20",
            4: "12:20 - 1:20",
            5: "2:00 - 3:00",
            6: "3:00 - 4:00",
            7: "4:00 - 5:00",
        }
        old_time_slot = time_slots.get(old_period)

        if session['name'] != result['teacher']:
            flash("This selected period is not your period.", "error")
            return redirect(url_for('teacher_cancel_class'))

        updated_by = session['name']

        query = """
        INSERT INTO routine_updates 
            (session, date, day, period, time_slot, course_code, course_name, teacher, class_room, status,  description, updated_by)
        VALUES 
            (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'canceled', %s, %s)
        """
        execute_query(query, (
            session_name, old_date, old_day, old_period, old_time_slot,
            result['course_code'], result['course_name'], result['teacher'],
            result['class_room'], cancel_description, updated_by
        ))

        query2 = """SELECT email FROM users WHERE session = %s"""
        users = execute_query(query2, (session_name,), fetch=True)

        recipients = [user['email'] for user in users]

        if recipients:
            send_email(
                subject="Important Notice: Class Canceled",
                recipients=recipients,
                body=f"""
Dear Students,

This is an announcement for all students in session {session_name}. 

Your class has been canceled:

Course Details:
- Course Code: {result.get('course_code', 'N/A')}
- Course Title: {result.get('course_name', 'N/A')}

Canceled Schedule:
- Date: {old_date_formatted} ({old_day})
- Period: {old_period}

This cancellation was updated by {session.get('name', 'the administration')}.

Thank you.
"""
            )

        query3 = """
        INSERT INTO notifications 
            (current_date2, session, type, course_code, course_title, old_date, old_period, new_date, new_period, class_room, posted_by,  description, status)
        VALUES 
            (%s, %s, 'Canceled', %s, %s, %s, %s, NULL, NULL, %s, %s , %s, 0)
        """
        execute_query(query3, (
            datetime.datetime.now().strftime("%d/%m/%Y"), session_name, result['course_code'], result['course_name'], old_date_formatted, old_period,result['class_room'], updated_by , cancel_description
        ))

        flash("Class canceled successfully!", "success")
        return redirect(url_for('teacher_cancel_class'))

    flash("Please login first.", "error")
    return redirect(url_for('login'))





@app.route('/teacher_view_routine_by_date')
def teacher_view_routine_by_date():
    if 'loggedin' in session and session['user_type'] == "teacher":
        return render_template('teacher_view_routine_by_date.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))







































# staff




@app.route('/staff_view_routine')
def staff_view_routine():
    if 'loggedin' in session and session['user_type'] == "staff":

        routines = execute_query(
            "SELECT * FROM routine ORDER BY session, day, period", fetch=True)

        lab_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM lab", fetch=True)
        theory_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM theory", fetch=True)

        unique_sessions = sorted(set([row['assign_session'] for row in lab_sessions] +
                                     [row['assign_session'] for row in theory_sessions]))

        return render_template("staff_view_routine.html", routines=routines, unique_sessions=unique_sessions, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))

@app.route('/staff_view_routine_by_date')
def staff_view_routine_by_date():    
    if 'loggedin' in session and session['user_type'] == "staff":
        return render_template('staff_view_routine_by_date.html', photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))

@app.route('/staff_notice')
def staff_notice():
    if 'loggedin' in session and session['user_type'] == "staff":
        notifications = execute_query(
            "SELECT * FROM notifications WHERE status = 0 ORDER BY updated_at DESC", fetch=True)
        return render_template('staff_notice.html',notifications=notifications, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))















# admin


# @app.route('/admin_dashbord')
# def admin_dashbord():
#     if 'loggedin' in session and session['user_type'] == "admin":
#         return render_template('admin_dashbord.html', photo = session['photo'])


@app.route('/admin_view_routine')
def admin_view_routine():
    if 'loggedin' in session and session['user_type'] == "admin":

        routines = execute_query(
            "SELECT * FROM routine ORDER BY session, day, period", fetch=True)

        lab_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM lab", fetch=True)
        theory_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM theory", fetch=True)

        unique_sessions = sorted(set([row['assign_session'] for row in lab_sessions] +
                                     [row['assign_session'] for row in theory_sessions]))

        return render_template("admin_view_routine.html", routines=routines, unique_sessions=unique_sessions, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))





@app.route('/admin_edit_routine')
def admin_edit_routine():
    if 'loggedin' in session and session['user_type'] == "admin":

        routines = execute_query(
            "SELECT * FROM routine ORDER BY session, day, period", fetch=True)

        lab_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM lab", fetch=True)
        theory_sessions = execute_query(
            "SELECT DISTINCT assign_session FROM theory", fetch=True)

        unique_sessions = sorted(set([row['assign_session'] for row in lab_sessions] +
                                     [row['assign_session'] for row in theory_sessions]))

        return render_template("admin_edit_routine.html", routines=routines, unique_sessions=unique_sessions, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/admin_edit_routine_value/<int:routine_id>', methods=['GET', 'POST'])
def admin_edit_routine_value(routine_id):
    if 'loggedin' in session and session['user_type'] == "admin":
        routine = execute_query("SELECT * FROM routine WHERE id = %s", (routine_id,), fetch=True)
        if not routine:
            flash("Routine entry not found!", "error")
            return redirect(url_for('admin_edit_routine'))

        routine = routine[0]
        days = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday"]
        periods = [1, 2, 3, 4, 5, 6, 7]

        if request.method == "POST":
            new_day = request.form.get("new_day")
            new_period = int(request.form.get("new_period"))

            session_val = routine['session']
            teacher = routine['teacher']

            # Check if same session has class at that time
            same_session = execute_query("""
                SELECT * FROM routine 
                WHERE session = %s AND day = %s AND period = %s AND id != %s
            """, (session_val, new_day, new_period, routine_id), fetch=True)

            if same_session:
                flash("This session already has a class at the selected day and period.", "error")
                return redirect(url_for('admin_edit_routine_value', routine_id=routine_id))

            # Check if same teacher (excluding 'EX') has class at that time
            if teacher != "EX":
                same_teacher = execute_query("""
                    SELECT * FROM routine 
                    WHERE teacher = %s AND day = %s AND period = %s AND id != %s
                """, (teacher, new_day, new_period, routine_id), fetch=True)

                if same_teacher:
                    flash("This teacher already has a class at the selected day and period.", "error")
                    return redirect(url_for('admin_edit_routine_value', routine_id=routine_id))

            # Update routine
            update_query = """
                UPDATE routine SET day = %s, period = %s
                WHERE id = %s
            """
            execute_query(update_query, (new_day, new_period, routine_id))
            flash("Routine updated successfully!", "success")
            return redirect(url_for('admin_edit_routine'))

        return render_template("admin_edit_routine_value.html", routine=routine, days=days, periods=periods, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))




@app.route('/admin_teacher_id', methods=['GET'])
def admin_teacher_id():
    if 'loggedin' in session and session['user_type'] == "admin":
        query = """
            SELECT id, email, designation, name
            FROM users
            WHERE confirmed = 1 AND user_type = 'teacher'
        """
        users = execute_query(query, fetch=True)


        return render_template('admin_teacher_id.html', users=users, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/assign_teacher_id/<int:user_id>', methods=['POST'])
def assign_teacher_id(user_id):
    if 'loggedin' not in session or session['user_type'] != "admin":
        flash("Unauthorized Access!", "error")
        return redirect(url_for('login')) 

    teacher_name = request.form.get('teacher')

    if teacher_name:
        update_query = """
            UPDATE users
            SET name = %s
            WHERE id = %s
        """
        execute_query(update_query, (teacher_name, user_id))

        flash(
            f'Teacher "{teacher_name}" successfully set as the name!', 'success')
    else:
        flash('Please select a teacher.', 'error')

    return redirect(url_for('admin_teacher_id'))


@app.route('/admin_account_confirmation')
def admin_account_confirmation():
    if 'loggedin' in session and session['user_type'] == "admin":

        user = execute_query(
            "SELECT * FROM users WHERE confirmed = -1", fetch=True)

        return render_template('admin_account_confirmation.html', user=user, photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/update_confirmed/<u_email>', methods=['POST'])
def update_confirmed(u_email):
    if 'loggedin' in session and session['user_type'] == "admin":
        query = "UPDATE users SET confirmed = 1 WHERE email = %s"
        execute_query(query, (u_email,))
        send_email(
            subject="🎉 Your Account is Confirmed! Welcome to Our Platform",
            recipients=u_email,
            body=f"""Dear {u_email},

We are excited to inform you that your account has been successfully confirmed!

Thank you for joining our community. We're thrilled to have you with us.

Here are your account details:
- Email: {u_email}

Get started by logging in to your account, exploring the platform, and taking advantage of all the features available.

[Log in now](http://127.0.0.1:5000/) and enjoy!

If you have any questions or need assistance, feel free to reach out to our support team.

Thank you for being a part of our journey. We're here to help you succeed!

 
"""
        )
        flash(f'User with email {u_email} confirmed successfully!', 'success')
        return redirect(url_for('admin_account_confirmation'))
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/delete_user/<string:u_email>', methods=['POST'])
def delete_user(u_email):
    if 'loggedin' in session and session['user_type'] == "admin":
        query = "DELETE FROM users WHERE email = %s"
        execute_query(query, (u_email,))
        flash(f'User with email {u_email} deleted successfully!', 'success')
        return redirect(url_for('admin_account_confirmation'))
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/delete_lab/<string:lab_code>', methods=['POST'])
def delete_lab(lab_code):
    if 'loggedin' in session and session['user_type'] == "admin":
        query = "DELETE FROM lab WHERE course_code = %s"
        execute_query(query, (lab_code,))
        flash(f'User with email {lab_code} deleted successfully!', 'success')
        return redirect(url_for('admin_generate_routine'))
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/delete_theory/<string:theory_code>', methods=['POST'])
def delete_theory(theory_code):
    if 'loggedin' in session and session['user_type'] == "admin":
        query = "DELETE FROM theory WHERE course_code = %s"
        execute_query(query, (theory_code,))
        flash(
            f'User with email {theory_code} deleted successfully!', 'success')
        return redirect(url_for('admin_generate_routine'))
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/edit_theory/<int:theory_id>', methods=['GET', 'POST'])
def edit_theory(theory_id):
    if 'loggedin' in session and session['user_type'] == "admin":
        if request.method == 'POST':
            
            course_code = request.form.get('course_code')
            course_name = request.form.get('course_name')
            course_credit = request.form.get('course_credit')  
            assign_session = request.form.get('assign_session')
            assign_teacher = request.form.get('assign_teacher')
            class_room = request.form.get('class_room')

            
            query = """
                UPDATE theory 
                SET course_code=%s, course_name=%s, course_credit=%s, 
                    assign_session=%s, assign_teacher=%s, class_room=%s 
                WHERE id=%s
            """
            execute_query(query, (course_code, course_name, course_credit,
                          assign_session, assign_teacher, class_room, theory_id))

            flash("Theory Course updated successfully!", "success")
            return redirect(url_for('admin_generate_routine'))

        
        theory = execute_query(
            "SELECT * FROM theory WHERE id = %s", (theory_id,), fetch=True)
        if not theory:
            flash("Theory Course not found!", "error")
            return redirect(url_for('admin_generate_routine'))

        return render_template('edit_theory.html', theory=theory[0], photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/edit_lab/<int:lab_id>', methods=['GET', 'POST'])
def edit_lab(lab_id):
    if 'loggedin' in session and session['user_type'] == "admin":
        if request.method == 'POST':
            
            course_code = request.form.get('course_code')
            course_name = request.form.get('course_name')
            course_credit = 1.5
            assign_session = request.form.get('assign_session')
            assign_teacher = request.form.get('assign_teacher')
            class_room = request.form.get('class_room')

            
            query = """
                UPDATE lab 
                SET course_code=%s, course_name=%s, course_credit=%s, 
                    assign_session=%s, assign_teacher=%s, class_room=%s 
                WHERE id=%s
            """
            execute_query(query, (course_code, course_name, course_credit,
                          assign_session, assign_teacher, class_room, lab_id))

            flash("Lab updated successfully!", "success")
            return redirect(url_for('admin_generate_routine'))

        # Fetch lab details
        lab = execute_query(
            "SELECT * FROM lab WHERE id = %s", (lab_id,), fetch=True)
        if not lab:
            flash("Lab not found!", "error")
            return redirect(url_for('admin_generate_routine'))

        return render_template('edit_lab.html', lab=lab[0], photo = session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))



days = ["Saturday", "Sunday", "Monday", "Tuesday", "Wednesday"]
periods = [1, 2, 3, 4, 5, 6, 7]

time_slots = {
    1: "9:20 - 10:20",
    2: "10:20 - 11:20",
    3: "11:20 - 12:20",
    4: "12:20 - 1:20",
    5: "2:00 - 3:00",
    6: "3:00 - 4:00",
    7: "4:00 - 5:00"
}


def get_expected_total_periods():
    """Dynamically calculate the expected number of periods."""
    total_theory_credits = execute_query(
        "SELECT SUM(course_credit) AS total_credits FROM theory", fetch=True)[0]['total_credits'] or 0
    total_lab_courses = execute_query(
        "SELECT COUNT(*) AS total_labs FROM lab", fetch=True)[0]['total_labs'] or 0
    return total_theory_credits + (total_lab_courses * 3)


def is_valid_assignment(day, period, teacher, room, session, assigned_periods):
    """Check if the slot is available for both teacher and room, except when teacher is 'EX'."""
    teacher_check = (day, period) not in assigned_periods.get(
        teacher, []) if teacher != "EX" else True
    room_check = (day, period) not in assigned_periods.get(room, [])
    session_check = (day, period) not in assigned_periods.get(session, [])

    return teacher_check and room_check and session_check


def backtrack_assign_lab(lab_courses, assigned_periods, session_lab_tracker):
    """Assign lab classes while ensuring only one lab per session per day, prioritizing labs after lunch."""
    for lab in lab_courses:
        assigned = False
        for day in days:
            if day in session_lab_tracker.get(lab['assign_session'], set()):
                continue

            for period_block in [(5, 6, 7), (2, 3, 4)]:
                teacher, session, room = lab['assign_teacher'], lab['assign_session'], lab['class_room']

                if all(is_valid_assignment(day, p, teacher, room, session, assigned_periods) for p in period_block):
                    for p in period_block:
                        execute_query("""
                            INSERT INTO routine (session, day, period, time_slot, course_code, course_name, teacher, class_room) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """, (session, day, p, time_slots[p], lab['course_code'], lab['course_name'], teacher, room))

                        assigned_periods.setdefault(
                            teacher, []).append((day, p))
                        assigned_periods.setdefault(room, []).append((day, p))
                        assigned_periods.setdefault(
                            session, []).append((day, p))

                    session_lab_tracker.setdefault(session, set()).add(day)
                    assigned = True
                    break

            if assigned:
                break

        if not assigned:
            print("WARNING: Unable to assign lab", lab['course_code'])


def backtrack_assign_theory(theory_courses, assigned_periods, session_lab_tracker, expected_periods):
    """Assign theory classes ensuring different days and avoiding lab periods."""
    unassigned_courses = []
    total_periods_used = execute_query(
        "SELECT COUNT(*) AS count FROM routine", fetch=True)[0]['count']

    period_priority = [ 
        [1, 2, 3, 4],
        [5],
        [6],
        [7]
    ]

    for course in theory_courses:
        credit = int(course['course_credit'])
        teacher, session, room = course['assign_teacher'], course['assign_session'], course['class_room']
        assigned_days = set()

        for _ in range(credit):
            assigned = False

            for priority_periods in period_priority:
                if assigned:
                    break

                for day in days:
                    if assigned:
                        break

                    for period in priority_periods:
                        if (day, period) in assigned_periods.get(session, []):
                            continue

                        if is_valid_assignment(day, period, teacher, room, session, assigned_periods) and day not in assigned_days:
                            execute_query("""
                                INSERT INTO routine (session, day, period, time_slot, course_code, course_name, teacher, class_room) 
                                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                            """, (session, day, period, time_slots[period], course['course_code'], course['course_name'], teacher, room))

                            if teacher != "EX":
                                assigned_periods.setdefault(
                                    teacher, []).append((day, period))

                            assigned_periods.setdefault(
                                room, []).append((day, period))
                            assigned_periods.setdefault(
                                session, []).append((day, period))

                            assigned_days.add(day)
                            assigned = True
                            total_periods_used += 1
                            break

            if not assigned:
                unassigned_courses.append(course)

    for course in unassigned_courses:
        credit = int(course['course_credit'])
        teacher, session, room = course['assign_teacher'], course['assign_session'], course['class_room']
        assigned_days = set()

        for _ in range(credit):
            for day in days:
                for period in periods:
                    if total_periods_used >= expected_periods:
                        return

                    if (day, period) in assigned_periods.get(session, []):
                        continue

                    if is_valid_assignment(day, period, teacher, room, session, assigned_periods) and day not in assigned_days:
                        execute_query("""
                            INSERT INTO routine (session, day, period, time_slot, course_code, course_name, teacher, class_room) 
                            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        """, (session, day, period, time_slots[period], course['course_code'], course['course_name'], teacher, room))

                        if teacher != "EX":
                            assigned_periods.setdefault(
                                teacher, []).append((day, period))

                        assigned_periods.setdefault(
                            room, []).append((day, period))
                        assigned_periods.setdefault(
                            session, []).append((day, period))

                        assigned_days.add(day)
                        total_periods_used += 1
                        break


def fgenerate_routine():
    """Generate the complete routine using backtracking."""
    execute_query("DELETE FROM routine")

    assigned_periods = {}
    session_lab_tracker = {}

    expected_periods = get_expected_total_periods()
    print("Expected Total Periods:", expected_periods)

    lab_courses = execute_query("SELECT * FROM lab", fetch=True)
    backtrack_assign_lab(lab_courses, assigned_periods, session_lab_tracker)

    lab_periods_used = execute_query(
        "SELECT COUNT(*) AS count FROM routine", fetch=True)[0]['count']
    print("Lab Classes Assigned:", lab_periods_used)

    theory_courses = execute_query(
        "SELECT * FROM theory ORDER BY course_credit DESC", fetch=True)
    backtrack_assign_theory(theory_courses, assigned_periods,
                            session_lab_tracker, expected_periods)

    total_count = execute_query(
        "SELECT COUNT(*) AS count FROM routine", fetch=True)[0]['count']
    print("Total Periods Assigned:", total_count,
          "(Expected:", expected_periods, ")")

    mydb.commit()
    print("Routine generation completed successfully.")


@app.route('/admin_generate_routine', methods=['POST', 'GET'])
def admin_generate_routine():
    if 'loggedin' in session and session['user_type'] == "admin":
        # Fetch lab data ordered by session
        lab = execute_query(
            "SELECT * FROM lab ORDER BY assign_session ASC", fetch=True)

        
        theory = execute_query(
            "SELECT * FROM theory ORDER BY assign_session ASC", fetch=True)

        return render_template('admin_generate_routine.html', theory=theory, lab=lab,photo= session['photo'])
    flash("Please login first.", "error")
    return redirect(url_for('login'))


@app.route('/generate_routine', methods=['GET'])
def generate_routine():
    if 'loggedin' in session and session['user_type'] == "admin":
        fgenerate_routine()
        flash("Routine generated successfully!", "success")
        return redirect(url_for("admin_view_routine"))
    flash("Please login first.", "error")
    return redirect(url_for('login'))
    
@app.route('/delete_routine', methods=['POST'])
def delete_routine():
    if 'loggedin' in session and session['user_type'] == "admin":
        execute_query("DELETE FROM routine")
        flash("All routines deleted successfully!", "success")
        return redirect(url_for("admin_generate_routine"))
    flash("Please login first.", "error")
    return redirect(url_for('login'))



@app.route('/admin_add_theory', methods=['POST', 'GET'])
def admin_add_theory():
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        course_credit = request.form.get('course_credit')
        assign_session = request.form.get('assign_session')
        assign_teacher = request.form.get('assign_teacher')
        class_room = request.form.get('class_room')
        cursor = mydb.cursor()

        cursor.execute("""
            INSERT INTO theory (course_code, course_name, course_credit, assign_teacher, assign_session, class_room)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (course_code, course_name, course_credit, assign_teacher, assign_session, class_room))

        mydb.commit()
        flash("course added successful!", "success")
        return redirect(url_for('admin_add_theory'))
    else:
        return render_template('admin_add_theory.html', photo = session['photo'])


@app.route('/admin_add_lab', methods=['POST', 'GET'])
def admin_add_lab():
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        assign_session = request.form.get('assign_session')
        assign_teacher = request.form.get('assign_teacher')
        class_room = request.form.get('class_room')
        cursor = mydb.cursor()

        cursor.execute("""
            INSERT INTO lab (course_code, course_name,  assign_teacher, assign_session, class_room)
            VALUES (%s, %s, %s, %s,  %s)
        """, (course_code, course_name, assign_teacher, assign_session, class_room))

        mydb.commit()
        flash("course added successful!", "success")
        return redirect(url_for('admin_add_lab'))
    else:
        return render_template('admin_add_lab.html', photo = session['photo'])




@app.route('/admin_view_routine_by_date')
def admin_view_routine_by_date():
    if 'loggedin' in session and session['user_type'] == "admin":
        return render_template('admin_view_routine_by_date.html', photo = session['photo'])



@app.route('/admin_notice')
def admin_notice():
    if 'loggedin' in session and session['user_type'] == "admin":

        notifications = execute_query(
            "SELECT * FROM notifications WHERE status = 0 ORDER BY updated_at DESC", fetch=True)

        return render_template('admin_notice.html', notifications=notifications, photo = session['photo'])
    else:
        return redirect(url_for('login'))



























@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    user_id = session.get('id')
    
    if not user_id:
        flash("You must be logged in to access this page!", "error")
        return redirect(url_for('login'))

    # Query the database for the current user data
    user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
    
    if not user:
        flash("User not found!", "error")
        return redirect(url_for('login'))

    user = user[0]  # Since execute_query returns a list, get the first user


    if session['user_type'] == "staff":
        return render_template('staff_edit_profile.html', user=user, photo = session['photo'])
    elif session['user_type'] == "teacher":
        return render_template('teacher_edit_profile.html', user=user, photo = session['photo'])
    elif session['user_type'] == "admin":
        return render_template('admin_edit_profile.html', user=user, photo = session['photo'])
    elif session['user_type'] == "student":
        if session['designation'] == "cr_acr":
            return render_template('student_cr_acr_edit_profile.html', user=user, photo = session['photo'])
        elif session['designation'] == "general":
            return render_template('student_general_edit_profile.html', user=user, photo = session['photo'])



@app.route('/upload_photo', methods=['POST'])
def upload_photo():
    if 'photo' not in request.files:
        flash("No file part", "error")
        return redirect(url_for('edit_profile'))
    
    file = request.files['photo']
    
    if file.filename == '':
        flash("No selected file", "error")
        return redirect(url_for('edit_profile'))
    
    if file and allowed_file(file.filename):
        filename = str(uuid.uuid4()) + '.' + file.filename.rsplit('.', 1)[1].lower()
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Update photo filename in the user's record
        user_id = session['id']
        query = "UPDATE users SET photo = %s WHERE id = %s"
        execute_query(query, (filename, user_id))

        flash("Profile photo updated successfully", "success")
        return redirect(url_for('edit_profile'))





@app.route('/edit_cr_acr_profile', methods=['GET', 'POST'])
def edit_cr_acr_profile():
    if 'loggedin' in session and session['designation'] == "cr_acr" and session['user_type'] == "student":
        user_id = session.get('id')  

        user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
        
        if not user:
            flash("User not found!", "error")
            return redirect(url_for('login'))
        
        user = user[0]  


        if request.method == 'POST':
            name = request.form['name']
            mobile_number = request.form['mobile_number']
            present_address = request.form['present_address']
            permanent_address = request.form['permanent_address']
            father_name = request.form['father_name']
            mother_name = request.form['mother_name']
            dob = request.form['dob']
            session = request.form['session']  

            query = """
                UPDATE users 
                SET name=%s, mobile_number=%s, present_address=%s, permanent_address=%s, 
                    father_name=%s, mother_name=%s, dob=%s, session=%s 
                WHERE id=%s
            """
            execute_query(query, (name, mobile_number, present_address, permanent_address, 
                                  father_name, mother_name, dob, session, user_id))

            flash("Profile updated successfully", "success")
            return redirect(url_for('edit_cr_acr_profile'))  
        
        return render_template('student_cr_acr_edit_profile.html', user=user, photo = session['photo'])

    return redirect(url_for('login'))


@app.route('/edit_general_profile', methods=['GET', 'POST'])
def edit_general_profile():
    if 'loggedin' in session and session['designation'] == "general" and session['user_type'] == "student":
        user_id = session.get('id')  

        user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
        
        if not user:
            flash("User not found!", "error")
            return redirect(url_for('login'))
        
        user = user[0]  


        if request.method == 'POST':
            name = request.form['name']
            mobile_number = request.form['mobile_number']
            present_address = request.form['present_address']
            permanent_address = request.form['permanent_address']
            father_name = request.form['father_name']
            mother_name = request.form['mother_name']
            dob = request.form['dob']
            session = request.form['session']  

            query = """
                UPDATE users 
                SET name=%s, mobile_number=%s, present_address=%s, permanent_address=%s, 
                    father_name=%s, mother_name=%s, dob=%s, session=%s 
                WHERE id=%s
            """
            execute_query(query, (name, mobile_number, present_address, permanent_address, 
                                  father_name, mother_name, dob, session, user_id))

            flash("Profile updated successfully", "success")
            return redirect(url_for('edit_general_profile'))  
        
        return render_template('student_general_edit_profile.html', user=user, photo = session['photo'])

    return redirect(url_for('login'))


@app.route('/edit_teacher_profile', methods=['GET', 'POST'])
def edit_teacher_profile():
    if 'loggedin' in session and session['user_type'] == "teacher":
        user_id = session.get('id')  

        user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
        
        if not user:
            flash("User not found!", "error")
            return redirect(url_for('login'))
        
        user = user[0]  


        if request.method == 'POST':
            name = request.form['name']
            mobile_number = request.form['mobile_number']
            present_address = request.form['present_address']
            permanent_address = request.form['permanent_address']
            father_name = request.form['father_name']
            mother_name = request.form['mother_name']
            dob = request.form['dob']
              

            query = """
                UPDATE users 
                SET name=%s, mobile_number=%s, present_address=%s, permanent_address=%s, 
                    father_name=%s, mother_name=%s, dob=%s 
                WHERE id=%s
            """
            execute_query(query, (name, mobile_number, present_address, permanent_address, 
                                  father_name, mother_name, dob,  user_id))

            flash("Profile updated successfully", "success")
            return redirect(url_for('edit_teacher_profile'))  
        
        return render_template('teacher_edit_profile.html', user=user, photo = session['photo'])
    
    return redirect(url_for('login'))





@app.route('/edit_staff_profile', methods=['GET', 'POST'])
def edit_staff_profile():
    if 'loggedin' in session and session['user_type'] == "staff":
        user_id = session.get('id')  

        user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
        
        if not user:
            flash("User not found!", "error")
            return redirect(url_for('login'))
        
        user = user[0]  


        if request.method == 'POST':
            name = request.form['name']
            mobile_number = request.form['mobile_number']
            present_address = request.form['present_address']
            permanent_address = request.form['permanent_address']
            father_name = request.form['father_name']
            mother_name = request.form['mother_name']
            dob = request.form['dob']
              

            query = """
                UPDATE users 
                SET name=%s, mobile_number=%s, present_address=%s, permanent_address=%s, 
                    father_name=%s, mother_name=%s, dob=%s 
                WHERE id=%s
            """
            execute_query(query, (name, mobile_number, present_address, permanent_address, 
                                  father_name, mother_name, dob,  user_id))

            flash("Profile updated successfully", "success")
            return redirect(url_for('edit_staff_profile'))  
        
        return render_template('staff_edit_profile.html', user=user, photo = session['photo'])

    return redirect(url_for('login'))





@app.route('/edit_admin_profile', methods=['GET', 'POST'])
def edit_admin_profile():
    if 'loggedin' in session and session['user_type'] == "admin":
        user_id = session.get('id')  

        user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
        
        if not user:
            flash("User not found!", "error")
            return redirect(url_for('login'))
        
        user = user[0]  


        if request.method == 'POST':
            name = request.form['name']
            mobile_number = request.form['mobile_number']
            present_address = request.form['present_address']
            permanent_address = request.form['permanent_address']
            father_name = request.form['father_name']
            mother_name = request.form['mother_name']
            dob = request.form['dob']
              

            query = """
                UPDATE users 
                SET name=%s, mobile_number=%s, present_address=%s, permanent_address=%s, 
                    father_name=%s, mother_name=%s, dob=%s 
                WHERE id=%s
            """
            execute_query(query, (name, mobile_number, present_address, permanent_address, 
                                  father_name, mother_name, dob,  user_id))

            flash("Profile updated successfully", "success")
            return redirect(url_for('edit_admin_profile'))  
        
        return render_template('admin_edit_profile.html', user=user, photo = session['photo'])

    return redirect(url_for('login'))





@app.route('/update_pass', methods=['GET', 'POST'])
def update_pass():
    if 'loggedin' not in session:
        flash("You must be logged in to update your password.", "error")
        return redirect(url_for('login'))
    
    user_id = session['id']

    user = execute_query("SELECT * FROM users WHERE id = %s", (user_id,), fetch=True)
    
    if not user:
        flash("User not found!", "error")
        return redirect(url_for('login'))

    user = user[0]  
    
    if request.method == 'POST':
        old_pass = request.form['OldPass']
        new_pass = request.form['NewPass']
        confirm_pass = request.form['ConfirmPass']

        if old_pass != user['password']:
            flash("Old password is incorrect", "error")
            return redirect(url_for('update_pass'))


        if new_pass != confirm_pass:
            flash("New password and confirm password do not match", "error")
            return redirect(url_for('update_pass'))


        query = "UPDATE users SET password = %s WHERE id = %s"
        execute_query(query, (new_pass, user_id))

        flash("Password updated successfully", "success")
        return redirect(url_for('edit_profile'))  

    return redirect(url_for('edit_profile')) 






@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for('login'))











# Route for forgot password
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form['email']

        cursor = mydb.cursor()
        cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
        user = cursor.fetchone()
        cursor.close()

        if user:
            token = serializer.dumps(
                email, salt=app.config['SECURITY_PASSWORD_SALT'])

            reset_url = url_for('reset_password', token=token, _external=True)
            msg = Message('Password Reset Request',
                          sender='sdpprojects22@gmail.com', recipients=[email])
            msg.body = f'To reset your password, click the following link: {reset_url}'
            mail.send(msg)

            flash('A password reset link has been sent to your email.', 'success')
        else:
            flash('Email not found.', 'danger')
    return render_template('forgot_password.html')


# Route for reset password
@app.route('/reset_password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    try:
        email = serializer.loads(
            token, salt=app.config['SECURITY_PASSWORD_SALT'], max_age=3600)
    except:
        flash('The reset link is invalid or has expired.', 'danger')
        return redirect('/forgot_password')

    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password == confirm_password:
            cursor = mydb.cursor()
            cursor.execute(
                "UPDATE users SET password = %s WHERE email = %s", (new_password, email))
            mydb.commit()
            cursor.close()

            flash('Your password has been reset successfully.', 'success')
            return redirect('/login')
        else:
            flash('Passwords do not match.', 'danger')
    return render_template('reset_password.html')





@app.errorhandler(413)
def request_entity_too_large(error):
    return "File Too Large. Maximum file size is 1MB.", 413









@app.route('/x')
def select_routine():
    return render_template('select_routine.html')


@app.route('/get_routine_by_date', methods=['GET'])
def get_routine_by_date():
    selected_date = request.args.get('date')

    if not selected_date:
        return jsonify([])

    weekday = datetime.datetime.strptime(
        selected_date, "%Y-%m-%d").strftime("%A")

    routine_query = """
        SELECT r.session, r.period, r.course_code, r.course_name, r.teacher, r.class_room
        FROM routine r
        WHERE r.day = %s
        ORDER BY r.session, r.period
    """
    routine_data = execute_query(routine_query, (weekday,), fetch=True)

    updates_query = """
        SELECT u.session, u.period, u.course_code, u.course_name, u.teacher, u.class_room, u.status
        FROM routine_updates u
        WHERE u.date = %s
    """
    updates_data = execute_query(updates_query, (selected_date,), fetch=True)

    updates_map = {}
    for update in updates_data:
        key = (update['session'], update['period'])
        updates_map[key] = update

    formatted_data = {}
    for row in routine_data:
        session = row['session']
        period = row['period']
        key = (session, period)

        status = ""

        if key in updates_map:
            update = updates_map[key]
            status = update['status']

            if status in ['canceled', 'rescheduled']:
                row = {
                    "session": session,
                    "period": period,
                    "course_code": "",
                    "course_name": "",
                    "teacher": "",
                    "class_room": ""
                }

            elif status in ['added', 'swaped']:
                row = update

        if session not in formatted_data:
            formatted_data[session] = {
                "day": weekday, "session": session, "periods": {}, "statuses": {}
            }

        class_text = "" if status in ['canceled', 'rescheduled'] else f"{row['course_code']}<br>{row['course_name']}<br>{row['teacher']}<br>Room: {row['class_room']}"

        formatted_data[session]["periods"][period] = class_text
        formatted_data[session]["statuses"][period] = status  

    for key, update in updates_map.items():
        if update['status'] in ['added', 'swaped']:  # Same combined condition here
            session = update['session']
            period = update['period']
            if session not in formatted_data:
                formatted_data[session] = {
                    "day": weekday, "session": session, "periods": {}, "statuses": {}
                }
            formatted_data[session]["periods"][period] = (
                f"{update['course_code']}<br>{update['course_name']}<br>{update['teacher']}<br>Room: {update['class_room']}"
            )
            formatted_data[session]["statuses"][period] = update['status']

    return jsonify(list(formatted_data.values()))



if __name__ == '__main__':
    app.run(debug=True)
