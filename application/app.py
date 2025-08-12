from flask import Flask, render_template, request, redirect, url_for, jsonify, send_from_directory
import sqlite3
import os
import fitz 
import json
import re
import pytesseract
from PIL import Image
from werkzeug.utils import secure_filename
from datetime import datetime


app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'database', 'database.db')

UPLOAD_FOLDER = os.path.join(os.getcwd(), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def get_required_fields(doc_type_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT required_fields FROM document_types WHERE id=?", (doc_type_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return list(json.loads(row[0]).keys())
    return []


def fetch_doc_types():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM document_types")
    data = [{"id": r[0], "name": r[1]} for r in cursor.fetchall()]
    conn.close()
    return data


def fetch_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM customers")
    data = [{"id": r[0], "name": r[1]} for r in cursor.fetchall()]
    conn.close()
    return data


def fetch_processes():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM processes")
    data = [{"id": r[0], "name": r[1]} for r in cursor.fetchall()]
    conn.close()
    return data


@app.route("/")
def home():
    return redirect(url_for("register_customer"))


@app.route("/register_customer", methods=["GET", "POST"])
def register_customer():
    conn = get_db_connection()
    processes = conn.execute("SELECT id, name FROM processes").fetchall()

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        phone = request.form.get("phone")
        process_id = request.form.get("process_id")

        if not name or not email or not phone or not process_id:
            error = "Please fill all fields"
            customers = conn.execute("SELECT name FROM customers").fetchall()
            conn.close()
            return render_template(
                "register_customer.html",
                processes=processes,
                customers=customers,
                error=error,
            )

        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO customers (name, email, phone) VALUES (?, ?, ?)",
            (name, email, phone),
        )
        customer_id = cursor.lastrowid
        cursor.execute(
            "INSERT INTO process_assignments (customer_id, process_id, status, completion_percentage) VALUES (?, ?, 'pending', 0)",
            (customer_id, process_id),
        )
        conn.commit()

    customers = conn.execute("SELECT name FROM customers").fetchall()
    conn.close()
    return render_template("register_customer.html", processes=processes, customers=customers)


@app.route("/upload", methods=["GET", "POST"])
def upload_page():
    if request.method == "POST":
        customers = fetch_customers()
        processes = fetch_processes()
        doc_type_id = request.form.get("doc_type")
        pdf_file = request.files.get("document")

        if not doc_type_id:
            return jsonify({"error": "Document type is required"}), 400
        if not pdf_file:
            return jsonify({"error": "Document file is required"}), 400

        filename = secure_filename(pdf_file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        pdf_file.save(save_path)

        required_fields = get_required_fields(doc_type_id)

        return jsonify({
            "required_fields": required_fields
        })

    # For GET request, fetch all dropdown data
    customers = fetch_customers()
    processes = fetch_processes()
    doc_types = fetch_doc_types()
    return render_template("upload.html", customers=customers, processes=processes, doc_types=doc_types)



from datetime import date

@app.route("/final_submit", methods=["POST"])
def final_submit():
    try:
        customer_id = request.form.get("customer_id")
        process_id = request.form.get("process_id")
        doc_type_id = request.form.get("doc_type_id")

        if not (customer_id and process_id and doc_type_id):
            return jsonify({"error": "Missing required IDs"}), 400

        # Lookup document_type_name by doc_type_id
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM document_types WHERE id=?", (doc_type_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return jsonify({"error": "Invalid document type ID"}), 400
        document_type_name = row["name"]

        # Extract OCR fields from form data (all other keys except IDs)
        ocr_data = {}
        for key in request.form:
            if key not in ("customer_id", "process_id", "doc_type_id"):
                ocr_data[key] = request.form.get(key)

        # Prepare insert
        today = date.today().isoformat()  # YYYY-MM-DD format

        # Save file_url as blank or you can pass it via hidden input if needed
        file_url = request.form.get("file_url", "")

        cursor.execute("""
            INSERT INTO document_submissions
            (customer_id, process_id, document_type_name, upload_date, file_url, ocr_data, validation_status)
            VALUES (?, ?, ?, ?, ?, ?, 'pending')
        """, (
            customer_id,
            process_id,
            document_type_name,
            today,
            file_url,
            json.dumps(ocr_data)
        ))

        conn.commit()
        conn.close()

        return jsonify({"success": True})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/dashboard")
def dashboard_page():
    conn = get_db_connection()
    cursor = conn.cursor()

    query = """
        SELECT pa.customer_id, c.name AS customer_name, 
               pa.process_id, p.name AS process_name,
               pa.status, pa.completion_percentage
        FROM process_assignments pa
        JOIN customers c ON pa.customer_id = c.id
        JOIN processes p ON pa.process_id = p.id
    """
    cursor.execute(query)
    assignments = cursor.fetchall()

    cursor.execute("SELECT name FROM document_types")
    required_docs = [row[0] for row in cursor.fetchall()]

    data = []
    for customer_id, customer_name, process_id, process_name, status, completion_percentage in assignments:
        cursor.execute(
            "SELECT document_type_name FROM document_submissions WHERE customer_id=? AND process_id=?",
            (customer_id, process_id),
        )
        submitted_docs = [row[0] for row in cursor.fetchall()]

        color = "red"
        if 1 <= completion_percentage < 100:
            color = "yellow"
        elif completion_percentage == 100:
            color = "green"

        data.append({
            "customer_name": customer_name,
            "process_name": process_name,
            "status": status,
            "completion_percentage": completion_percentage,
            "color": color,
            "submitted_docs": ", ".join(submitted_docs) if submitted_docs else "None"
        })

    conn.close()
    return render_template("dashboard.html", data=data)


if __name__ == "__main__":
    app.run(debug=True)
