from flask import Flask,request,render_template,redirect,session

from db_config import get_database_connection

# Create flask Application
app= Flask(__name__)

app.secret_key = 'student_task_manager'

# Login page
@app.route('/login', methods=['GET' , 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        # Create database connection
        connection = get_database_connection()

        # Cursor cursor object
        cursor = connection.cursor(dictionary=True, buffered=True)
        # query

        query = """
            SELECT * FROM users
            WHERE username = %s AND password = %s

        """

        cursor.execute(query, (username , password))

        user = cursor.fetchone()

        cursor.close()

        connection.close()

        # Check if user is authenticated

        if user:

            session['user_id'] = user['user_id']
            session['full_name'] = user['full_name']

            # If user present in session redirect to the dashboard
            return redirect('/')

        else:

            return render_template(
                'login.html',
                error='Invalid username or password'
            )
    
    return render_template(
        'login.html',
        error=None
    )


# Logout route

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')


# Dashboard (Home Page)
@app.route('/')
def home():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')


    connection = get_database_connection()

    cursor = connection.cursor()


    #---------------------------------------
    # Total Students
    #---------------------------------------


    cursor.execute("SELECT COUNT(*)FROM student")

    total_student = cursor.fetchone()[0]


    #---------------------------------------
    # Total Tasks
    #---------------------------------------


    cursor.execute("SELECT COUNT(*) FROM tasks")

    total_tasks = cursor.fetchone()[0]


    #---------------------------------------
    # Total Attendance
    #---------------------------------------


    cursor.execute("SELECT COUNT(*) FROM attendance")

    total_attendance = cursor.fetchone()[0]


    #---------------------------------------
    # Total Assignments
    #---------------------------------------


    cursor.execute("SELECT COUNT(*) FROM student_tasks")

    total_assignements = cursor.fetchone()[0]


    # Close connenction
    cursor.close()
    connection.close()


    # Load dashboard page
    return render_template(
        'index.html',
        total_student=total_student,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignements
    )


# Add Student Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    #Create Database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)
    if request.method == 'POST':

        #Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        #SQL insert query to add student
        query = """  
            INSERT INTO student
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            ) 
            VALUES
            (%s,%s,%s,%s,%s,%s, CURDATE())
        """

        #EXECUTE query (RUN)
        cursor.execute(
                query,
                (
                    first_name,
                    last_name,
                    gender,
                    mobile_number,
                    email,
                    course_name
                )
            )

        #save changes 
        connection.commit()

        #close connection
        cursor.close()
        connection.close()

        # Redirect to student list page
        return redirect('/student')

    # Load page
    return render_template('add_student.html')


#students List Page
@app.route('/student')

def students():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    #Create database object 
    connection = get_database_connection()

    # Create cursor  object
    cursor = connection.cursor(dictionary=True)

    #SQL query to fetch all students
    query = """
        SELECT * FROM student
        ORDER BY student_id DESC
    """
    # Execute query
    cursor.execute(query)

    # Fetch All Students
    student_list = cursor.fetchall()

    # Close connection
    cursor.close()

    connection.close()

   # Send data to HTML page
    return render_template(
    'student.html',
    student=student_list
 )  


 # Edit Student Page
@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST']) 
def edit_student(student_id):

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    #Check form submission
    if request.method == 'POST':

        # Get form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        # SQL update query
        query = """
            UPDATE student
            SET 
                first_name=%s, 
                last_name=%s, 
                gender=%s, 
                mobile_number=%s, 
                email=%s, 
                course_name=%s
            WHERE student_id=%s
        """

        # Execute query
        cursor.execute(
            query, 
            (
                first_name, 
                last_name, 
                gender, 
                mobile_number, 
                email, 
                course_name, 
                student_id
            )
        )

        # Save changes
        connection.commit()

        # Close connection
        cursor.close()
        connection.close()

        # Redirect to student list
        return redirect('/student')

    # Fetch existing student data
    query = """
        SELECT * FROM student 
        WHERE student_id = %s
    """

    cursor.execute(query, (student_id,))

    # Fetch single student 
    student = cursor.fetchone()

    # Close connection
    cursor.close()
    connection.close()

    return render_template(
        'edit_student.html',
        student=student
    )

   #Delete Student route
@app.route('/delete_student/<int:student_id>/')
def delete_student(student_id):

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    #Create a Database Connection
    connection = get_database_connection()

    #Create a Cursor Object
    cursor = connection.cursor()

    #SQL query to delete student
    query = """
        DELETE FROM student
        WHERE student_id = %s
    """

    #Execute query
    cursor.execute(query, (student_id,))

    #Save changes
    connection.commit()

    #Close connection
    cursor.close()
    connection.close()

    #Redirect to student list page
    return redirect('/student')


# Attendance Page
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remark = request.form['remark']

        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
            VALUES (%s, %s, %s, %s);
        """
        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
        )
        connection.commit()
        cursor.close()
        connection.close()

        return redirect('/attendance')

    query = """
        SELECT *
        FROM student
        ORDER BY first_name ASC
    """
    cursor.execute(query)
    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance.html',
        student=student_list
    )


# Attendance report page
@app.route('/attendance_report')
def attendance_report():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark,

            student.first_name,
            student.last_name,
            student.course_name
        FROM attendance
        INNER JOIN student
            ON attendance.student_id = student.student_id
        ORDER BY attendance.attendance_id DESC
    """
    cursor.execute(query)
    attendance_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )



@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)
    if request.method == 'POST':
        #Get form data
        task_name = request.form['task_name']
        due_date = request.form['due_date']
        maximum_marks = request.form['maximum_marks']
        task_description = request.form['task_description']

        #SQl INSERT query
        query = """
            INSERT INTO tasks
            (task_name,
              due_date, 
              maximum_marks, 
              task_description
            )
            VALUES
            (%s, %s, %s, %s)
        """
        #Execute query

        cursor.execute(
            query, 
            ( 
                task_name,
                due_date, 
                maximum_marks, 
                task_description
            )
                
          )
        # save changes

        connection.commit()

        #close connection
        
        cursor.close()

        connection.close()

        return redirect('/tasks')
    cursor.close()
    connection.close()
    return render_template('add_task.html')

@app.route('/tasks')
def tasks():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    # Create database connection

    connection = get_database_connection()

    #create cursor object

    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks ORDER BY task_id DESC")

    #fetch tasks list

    task_list = cursor.fetchall()

    #close connection

    cursor.close()

    connection.close()

    return render_template(
        'tasks.html',    
        tasks=task_list
    )



# Assign task to student
@app.route("/assign_task", methods=["GET", "POST"])
def assign_task():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    # Create Database Connection
    connection = get_database_connection()

    # Cursor Object
    cursor = connection.cursor(dictionary=True)

    # Save Assignment
    if request.method == "POST":

        # Get form data
        student_id = request.form["student_id"]
        task_id = request.form["task_id"]
        submission_status = request.form["submission_status"]
        marks_obtained = request.form["marks_obtained"]
        remark = request.form["remark"]

        # SQL INSERT query
        query = """
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remark,
                submission_date
            )
            VALUES 
            (%s, %s, %s, %s, %s, CURDATE())
        """ 

        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remark
            )
        )

        # Save changes
        connection.commit()

        # Redirect Page to the Student Tasks Report Page
        return redirect("/student_tasks")

    # Fetch students list
    cursor.execute("""
        SELECT * FROM student 
        ORDER BY first_name ASC
        """)

    student_list = cursor.fetchall()

    # Fetch tasks list
    cursor.execute("""
        SELECT * FROM tasks 
        ORDER BY task_name ASC
    """)

    task_list = cursor.fetchall()

    # Close connection
    cursor.close()

    connection.close()

    # Load page
    return render_template(
        'assign_task.html',
        student=student_list,
        tasks=task_list
    )


# Student Task Report Page
@app.route("/student_tasks")
def student_tasks():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    # cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with multiple joins
    query = """
        SELECT
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remark,

            student.first_name,
            student.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN student
            ON student_tasks.student_id = student.student_id

        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id

        ORDER BY student_tasks.student_task_id DESC
    """

    cursor.execute(query)

    # Fetch Records
    task_records = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load page
    return render_template(
        'student_tasks.html',
        task_records=task_records
    )



# Attendance Summary Report 
@app.route("/attendance_summary")
def attendance_summary():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    # Create Database Connection
    connection = get_database_connection()

    # Cursor Object
    cursor = connection.cursor(dictionary=True)

    # SQL query with condition statement and aggregate function
    query = """
        SELECT

            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE 
                    WHEN attendance_status = 'Present' 
                    THEN 1 
                    ELSE 0 
                END
            ) AS total_present,

            SUM(
                CASE 
                    WHEN attendance_status = 'Absent' 
                    THEN 1 
                    ELSE 0 
                END
            ) AS total_absent,

            SUM(
                CASE 
                    WHEN attendance_status = 'Leave' 
                    THEN 1 
                    ELSE 0 
                END
            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC
    """

    # Run the query
    cursor.execute(query)

    # Fetch Attendance Summary Records
    attendance_summary_records = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )


# Performance Report Page
@app.route("/performance_report")
def performance_report():

    # Check user login
    if 'user_id' not in session:

        return redirect('/login')

    # Create Database Connection
    connection = get_database_connection()

    # Cursor Object
    cursor = connection.cursor(dictionary=True)

    # SQL query with GROUP BY and aggregate functions
    query = """
        SELECT

            student.student_id,
            student.first_name,
            student.last_name,
            student.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_mark,

            AVG(student_tasks.marks_obtained) AS average_mark,

            SUM(
                CASE
                    WHEN student_tasks.submission_status = 'Submitted'
                    THEN 1
                    ELSE 0
                END
            ) AS submitted_tasks
        
        FROM student

        LEFT JOIN student_tasks 
            ON student.student_id = student_tasks.student_id

        GROUP BY 
            student.student_id, 
            student.first_name, 
            student.last_name,
            student.course_name

        ORDER BY total_mark DESC
    """

    # Run the query
    cursor.execute(query)

    # Fetch Attendance Summary Records
    attendance_summary_records = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load report page
    return render_template(
        'performance_report.html',
        performance_report_records=attendance_summary_records
    )


if __name__ =='__main__':

      # Run the Flask application
      app.run(debug=True)