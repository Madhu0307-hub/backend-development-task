
from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Create Flask application
app = Flask(__name__)

# Connect to MongoDB
client = MongoClient(os.getenv("MONGODB_URI"))

# Select employee database and collection
db = client[os.getenv("DB_NAME")]
employees = db["employees"]

# Test database connection
@app.route("/")
def home():
    try:
        client.admin.command("ping")
        return jsonify({"message": "Employee API is running and MongoDB connected successfully!"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------- CREATE EMPLOYEE ----------
@app.route("/employees", methods=["POST"])
def create_employee():
    data = request.get_json()

    required = ["name", "email", "role", "salary", "department"]

    if not data or not all(data.get(field) for field in required):
        return jsonify({
            "error": "All employee details are required"
        }), 400

    employee = {
        "name": data["name"],
        "email": data["email"],
        "role": data["role"],
        "salary": data["salary"],
        "department": data["department"]
    }

    result = employees.insert_one(employee)

    return jsonify({
        "message": "Employee added successfully",
        "employee_id": str(result.inserted_id)
    }), 201

# GET - Retrieve all employees

@app.route("/employees", methods=["GET"])
def get_employees():
    try:
        employee_list = []

        for employee in employees.find():
            employee["_id"] = str(employee["_id"])
            employee_list.append(employee)

        return jsonify(employee_list), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# GET - Retrieve employee by ID

@app.route("/employees/<id>", methods=["GET"])
def get_employee_by_id(id):
    try:
        employee = employees.find_one({"_id": ObjectId(id)})

        if employee:
            employee["_id"] = str(employee["_id"])
            return jsonify(employee), 200

        return jsonify({"error": "Employee not found"}), 404

    except Exception:
        return jsonify({"error": "Invalid Employee ID"}), 400

 
# PUT - Update Employee Details

@app.route("/employees/<id>", methods=["PUT"])
def update_employee(id):
    try:
        if not ObjectId.is_valid(id):
            return jsonify({"error": "Invalid Employee ID"}), 400

        data = request.get_json()

        if not data:
            return jsonify({"error": "No data provided"}), 400

        allowed_fields = ["name", "email", "role", "salary", "department"]

        update_data = {
            key: data[key]
            for key in allowed_fields
            if key in data
        }

        if not update_data:
            return jsonify({"error": "No valid fields to update"}), 400

        result = employees.update_one(
            {"_id": ObjectId(id)},
            {"$set": update_data}
        )

        if result.matched_count == 0:
            return jsonify({"error": "Employee not found"}), 404

        return jsonify({
            "message": "Employee updated successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# DELETE - Delete Employee
@app.route("/employees/<id>", methods=["DELETE"])
def delete_employee(id):
    try:
        if not ObjectId.is_valid(id):
            return jsonify({"error": "Invalid Employee ID"}), 400

        result = employees.delete_one({
            "_id": ObjectId(id)
        })

        if result.deleted_count == 0:
            return jsonify({"error": "Employee not found"}), 404

        return jsonify({
            "message": "Employee deleted successfully"
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500
    
if __name__ == "__main__":
    app.run(debug=True, port=5001)
