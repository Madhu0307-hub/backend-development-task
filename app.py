
from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Connect to MongoDB Atlas
client = MongoClient(os.getenv("MONGODB_URI"))

db = client[os.getenv("DB_NAME")]

students = db["students"]


def convert_student(student):
    """Convert ObjectId to string."""
    student["_id"] = str(student["_id"])
    return student


@app.route("/")
def home():
    return jsonify({"message": "Student API is running"}), 200


# New POST API
@app.route("/students", methods=["POST"])
def add_student():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Student data is required"}), 400

    result = students.insert_one(data)

    return jsonify({
        "message": "Student added successfully",
        "student_id": str(result.inserted_id)
    }), 201

@app.route("/students", methods=["GET"])
def get_students():
    all_students = students.find()

    student_list = []

    for student in all_students:
        student_list.append(convert_student(student))

    return jsonify(student_list), 200

# ---------- READ ONE ----------
@app.route("/students/<id>", methods=["GET"])
def get_student(id):
    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid student ID"}), 400

    student = students.find_one({"_id": ObjectId(id)})

    if student:
        return jsonify(convert_student(student)), 200

    return jsonify({"error": "Student not found"}), 404

@app.route("/students/<student_id>", methods=["PUT"])
def update_student(student_id):
    data = request.json

    students.update_one(
        {"_id": ObjectId(student_id)},
        {"$set": data}
    )

    return jsonify({"message": "Student updated successfully!"}), 200

@app.route("/students/<student_id>", methods=["DELETE"])
def delete_student(student_id):
    result = students.delete_one(
        {"_id": ObjectId(student_id)}
    )

    if result.deleted_count == 1:
        return jsonify({
            "message": "Student deleted successfully!"
        }), 200
    else:
        return jsonify({
            "message": "Student not found!"
        }), 404
    

if __name__ == "__main__":
    app.run(debug=True)

