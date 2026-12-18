import os

from flask import Flask, jsonify, request
import mysql.connector

app = Flask(__name__)


def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "mysql"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "securetask"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "securetask"),
        connection_timeout=5
    )


@app.get("/api/health")
def health():
    return jsonify({
        "status": "UP",
        "service": "securetask-backend"
    })


@app.get("/api/tasks")
def get_tasks():
    connection = get_db()
    try:
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(
                "SELECT * FROM tasks ORDER BY id"
            )
            return jsonify(cursor.fetchall())
        finally:
            cursor.close()
    finally:
        connection.close()


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = data.get("title")

    if not isinstance(title, str):
        return jsonify({"error": "Invalid title"}), 400

    title = title.strip()

    if not title or len(title) > 255:
        return jsonify({"error": "Invalid title"}), 400

    connection = get_db()

    try:
        cursor = connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO tasks (title) VALUES (%s)",
                (title,)
            )
            connection.commit()

            return jsonify({
                "message": "Task created",
                "id": cursor.lastrowid
            }), 201
        finally:
            cursor.close()
    finally:
        connection.close()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)