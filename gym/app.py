from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="1234",  # Update as per your MySQL credentials
    database="gymmanagement"
)

# General fetch function
def fetch_all(table):
    cursor = db.cursor(dictionary=True)
    cursor.execute(f"SELECT * FROM {table}")
    return cursor.fetchall()

@app.route('/')
def dashboard():
    nav_items = [
        {'title': 'Members', 'link': '/members', 'description': 'View and manage gym members'},
        {'title': 'Trainers', 'link': '/trainers', 'description': 'Trainer profiles and assignments'},
        {'title': 'Attendance', 'link': '/attendance', 'description': 'Daily member attendance'},
        {'title': 'Workout Plans', 'link': '/workouts', 'description': 'Custom workout schedules'},
        {'title': 'Diet Plans', 'link': '/diets', 'description': 'Assigned nutritional plans'},
        {'title': 'Payments', 'link': '/payments', 'description': 'Member payment history'},
        {'title': 'Equipment', 'link': '/equipment', 'description': 'Gym equipment details'},
        {'title': 'Health Assessments', 'link': '/health', 'description': 'BMI and health metrics'}
    ]
    return render_template("index.html", nav_items=nav_items)

@app.route('/<table_name>')
def show_table(table_name):
    table_map = {
        'members': 'member',
        'trainers': 'trainer',
        'attendance': 'attendance',
        'workouts': 'workoutplan',
        'diets': 'dietplan',
        'payments': 'payment',
        'equipment': 'equipment',
        'health': 'healthassessment'
    }
    db_table = table_map.get(table_name)
    if not db_table:
        return "Table not found", 404
    rows = fetch_all(db_table)
    return render_template("table.html", title=table_name.capitalize(), rows=rows, db_table=db_table)

@app.route('/add/<table>', methods=['GET', 'POST'])
def add_record(table):
    cursor = db.cursor(dictionary=True)
    if request.method == 'POST':
        form_data = request.form.to_dict()
        columns = ', '.join(form_data.keys())
        placeholders = ', '.join(['%s'] * len(form_data))
        values = list(form_data.values())
        cursor.execute(f"INSERT INTO {table} ({columns}) VALUES ({placeholders})", values)
        db.commit()
        return redirect(url_for('show_table', table_name=table))
    cursor.execute(f"DESCRIBE {table}")
    columns = cursor.fetchall()
    return render_template("form.html", table=table, columns=columns)

@app.route('/delete/<table>/<int:id>')
def delete_record(table, id):
    cursor = db.cursor()
    cursor.execute(f"DELETE FROM {table} WHERE id = %s", (id,))
    db.commit()

    # Map database table back to route name
    reverse_map = {
        'member': 'members',
        'trainer': 'trainers',
        'attendance': 'attendance',
        'workoutplan': 'workouts',
        'dietplan': 'diets',
        'payment': 'payments',
        'equipment': 'equipment',
        'healthassessment': 'health'
    }
    route = reverse_map.get(table, table)

    return redirect(url_for('show_table', table_name=route))


if __name__ == "__main__":
    app.run(debug=True)
