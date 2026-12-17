import os
import time
from flask import Flask, jsonify, request
import mysql.connector
from mysql.connector import Error, IntegrityError

app = Flask(__name__)

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "database": os.getenv("DB_NAME", "studentdb"),
    "user": os.getenv("DB_USER", "studentuser"),
    "password": os.getenv("DB_PASSWORD", "student_db_password_change_me"),
    "connection_timeout": 5,
}


def get_connection(retries=10, delay=2):
    """Connect to MySQL, retrying briefly while the database starts up."""
    last_error = None
    for _ in range(retries):
        try:
            return mysql.connector.connect(**DB_CONFIG)
        except Error as exc:
            last_error = exc
            time.sleep(delay)
    raise last_error


def valid_student_payload(data):
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object."

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    course = str(data.get("course", "")).strip()

    if not name or not email or not course:
        return None, "Name, email and course are all required."
    if len(name) > 100 or len(email) > 150 or len(course) > 100:
        return None, "One or more fields are too long."
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        return None, "Please enter a valid email address."

    return {"name": name, "email": email, "course": course}, None


@app.get("/api/health")
def health():
    connection = None
    try:
        connection = get_connection(retries=1)
        return jsonify({"status": "ok", "database": "connected"}), 200
    except Error:
        return jsonify({"status": "error", "database": "unavailable"}), 503
    finally:
        if connection and connection.is_connected():
            connection.close()


@app.get("/api/students")
def list_students():
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, name, email, course, created_at "
            "FROM students ORDER BY id DESC"
        )
        students = cursor.fetchall()
        for student in students:
            if student.get("created_at"):
                student["created_at"] = student["created_at"].isoformat()
        return jsonify(students)
    except Error:
        app.logger.exception("Could not fetch students")
        return jsonify({"error": "Could not retrieve students."}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.post("/api/students")
def create_student():
    payload, error = valid_student_payload(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO students (name, email, course) VALUES (%s, %s, %s)",
            (payload["name"], payload["email"], payload["course"]),
        )
        connection.commit()
        student_id = cursor.lastrowid
        return jsonify({"message": "Student added successfully.", "id": student_id}), 201
    except IntegrityError:
        return jsonify({"error": "A student with this email already exists."}), 409
    except Error:
        app.logger.exception("Could not create student")
        return jsonify({"error": "Could not save student."}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.put("/api/students/<int:student_id>")
def update_student(student_id):
    payload, error = valid_student_payload(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400

    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "UPDATE students SET name=%s, email=%s, course=%s WHERE id=%s",
            (payload["name"], payload["email"], payload["course"], student_id),
        )
        connection.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Student not found."}), 404
        return jsonify({"message": "Student updated successfully."})
    except IntegrityError:
        return jsonify({"error": "Another student already uses this email."}), 409
    except Error:
        app.logger.exception("Could not update student")
        return jsonify({"error": "Could not update student."}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.delete("/api/students/<int:student_id>")
def delete_student(student_id):
    connection = cursor = None
    try:
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute("DELETE FROM students WHERE id=%s", (student_id,))
        connection.commit()
        if cursor.rowcount == 0:
            return jsonify({"error": "Student not found."}), 404
        return jsonify({"message": "Student deleted successfully."})
    except Error:
        app.logger.exception("Could not delete student")
        return jsonify({"error": "Could not delete student."}), 500
    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


@app.get("/")
def root():
    return jsonify({"service": "Student Management API", "docs": "/api/health"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
