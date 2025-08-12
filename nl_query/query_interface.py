import os
import sqlite3
from flask import Flask, request, render_template_string
import google.generativeai as genai

# Configure Gemini API
genai.configure(api_key=os.getenv("your-api-key-here")) # add your api key here - simple approach
model = genai.GenerativeModel("gemini-2.5-flash")

schema_description = """
processes(id, name, description, status['active','inactive'], created_date)
document_types(id, name, description, required_fields(JSON))
customers(id, name, email, phone, registration_date)
process_assignments(id, customer_id->customers.id, process_id->processes.id, assignment_date, status['pending','completed'], completion_percentage)
document_submissions(id, customer_id->customers.id, process_id->processes.id, document_type_name->document_types.name, upload_date, file_url, ocr_data(JSON), validation_status['pending','approved','rejected'])
"""

def natural_language_to_sql(nl_query: str) -> str:
    """
    Converts a natural language query into SQL using Gemini API.
    """
    prompt = f"""
    You are an expert SQL query generator.
    Convert the natural language request into a syntactically correct,well-formatted SQL query that can be executed directly on the database.
    The database schema is given in table(column,...) format. 
    Schema:
    {schema_description}

    Rules:
    1. Use only table and column names from the schema, correcting any typos or misspellings in the request. 
    2. Ensure correct SQL syntax and indentation with capitalized SQL keywords.
    3. Include all required JOINs, WHERE clauses, GROUP BY, ORDER BY, or LIMIT statements to fully satisfy the request.
    4. If the request is ambiguous, make the most logical assumption using the schema as the source of truth.
    5. Return only the SQL query with no additional text, backticks, comments, or formatting symbols.

    Natural Language Request:
    "{nl_query}"
    """


    try:
        response = model.generate_content(prompt)
        sql_query = response.text.strip()
        return sql_query
    except Exception as e:
        return f"-- Error generating SQL: {str(e)}"

def execute_sql(query: str):
    """
    Executes the given SQL query on the SQLite database.
    Database is located in ../database/database.db
    """
    db_path = os.path.join(os.path.dirname(__file__), "..", "database", "database.db")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description] if cursor.description else []
        conn.close()
        return columns, rows
    except Exception as e:
        conn.close()
        return [], f"Error executing SQL: {str(e)}"
    
app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Natural Language to SQL</title>
</head>
<body>
    <h2>Enter your query</h2>
    <form method="POST">
        <input type="text" name="nl_query" placeholder="Type here..." style="width:300px;">
        <button type="submit">Run</button>
    </form>

    {% if nl_query %}
        <h3>Natural Language Query:</h3>
        <pre>{{ nl_query }}</pre>
    {% endif %}

    {% if sql_query %}
        <h3>Generated SQL:</h3>
        <pre>{{ sql_query }}</pre>
    {% endif %}
        

    {% if error %}
        <p style="color:red;">{{ error }}</p>
    {% endif %}

    {% if results %}
        <h3>Results:</h3>
        <table border="1" cellpadding="5">
            <tr>
                {% for col in columns %}
                    <th>{{ col }}</th>
                {% endfor %}
            </tr>
            {% for row in results %}
                <tr>
                    {% for cell in row %}
                        <td>{{ cell }}</td>
                    {% endfor %}
                </tr>
            {% endfor %}
        </table>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    sql_query = ""
    results = []
    columns = []
    error = ""
    if request.method == "POST":
        nl_query = request.form["nl_query"]
        sql_query = natural_language_to_sql(nl_query)
        if not sql_query.lower().startswith("-- error"):
            columns, results = execute_sql(sql_query)
            if isinstance(results, str):  # error returned
                error = results
                results = []
        else:
            error = sql_query
    return render_template_string(HTML_TEMPLATE, nl_query=nl_query if request.method == "POST" else "", sql_query=sql_query, results=results, columns=columns, error=error)

if __name__ == "__main__":
    app.run(debug=True)
