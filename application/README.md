# Document Collection System with AI Query Interface

A simple document collection system for loan applications with an AI-powered natural language querying feature.

---

## 📌 Prerequisites

* Python 3.x
* Required Python packages (listed in requirements.txt)
* SQLite (alexcvzz) extension installed in VS Code for database management

---

## ⚙️ Setup Instructions

### 1. Create and Activate Virtual Environment

It is recommended to use a virtual environment to avoid dependency conflicts.

**Mac/Linux:**
python3 -m venv venv
source venv/bin/activate

**Windows (CMD):**
python -m venv venv
venv\Scripts\activate

**Windows (PowerShell):**
python -m venv venv
venv\Scripts\Activate.ps1

---

### 2. Set up the Database Schema

Install SQLite extension in VS Code. Open VS Code → Go to Extensions → Search for SQLite (by alexcvzz) → Install.

Create the database file. In your project folder, create a new file named database.db.

Load and apply the schema. Right-click database.db in VS Code → Open Database.

Use the SQL editor to run the provided schema file to create tables. Insert initial data. Run the provided INSERT statements to add sample document types and processes.

This ensures that the application pages display correctly in the next step.
---

### 3. Install Dependencies

pip install -r requirements.txt

---

### 4. Run the Application

Navigate to the application folder:
cd application

Run the app:
python app.py

Open your browser and go to URL displayed in the terminal to view the web pages.
You can register customers and assign processes to them, upload relevant files and also view them in dashboard
---

## 🤖 AI Query Interface

### 1. Set Gemini API Key

**Mac/Linux:**
export GEMINI\_API\_KEY=your\_api\_key\_here

**Windows (CMD):**
set GEMINI\_API\_KEY=your\_api\_key\_here

**Windows (PowerShell):**
\$env\:GEMINI\_API\_KEY="your\_api\_key\_here"

---

### 2. Run the Query Interface

python query\_interface.py

Access the interface via:
[http://localhost](http://localhost):<port>
(Check the terminal for the exact port number.)

---

## 🛠 Troubleshooting

* **Module Not Found** → Ensure `pip install -r requirements.txt` has been run inside the venv.
* **Database Connection Errors** → Double-check database schema setup and connection credentials.
* **API Key Errors** → Verify that the `GEMINI_API_KEY` is correctly set in your environment.

---

## 📄 License

This project is licensed under the MIT License.
