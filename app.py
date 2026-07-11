from flask import Flask, jsonify, request, render_template, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError
import json
import os

from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)

# --- Configuration ---
DATA_FILE = 'data.json'

# REPLACE this with your actual MongoDB Atlas connection string.
# Best practice is to use environment variables for security.
MONGO_URI = os.environ.get('MONGO_URI')

# Initialize MongoDB Client
try:
    client = MongoClient(MONGO_URI)
    db = client['my_database']       # Replace with your desired database name
    collection = db['submissions']   # Replace with your desired collection name
except Exception as e:
    print(f"MongoDB Connection Error: {e}")

# --- Requirement: Submit To-Do Item ---
@app.route('/submittodoitem', methods=['POST'])
def submit_todo_item():
    # 1. Extract the data sent from the HTML form
    item_name = request.form.get('itemName')
    item_description = request.form.get('itemDescription')

    # 2. Package the data into a Python dictionary
    new_todo = {
        "itemName": item_name,
        "itemDescription": item_description
    }

    # 3. Insert the document into your MongoDB collection using your variable name
    collection.insert_one(new_todo)

    # 4. Send the user a success response 
    return "To-Do item successfully added to the database!"

# --- Requirement 1: The /api Route ---
@app.route('/api', methods=['GET'])
def get_api_data():
    """Reads from a local JSON file and returns a JSON list."""
    try:
        if not os.path.exists(DATA_FILE):
            return jsonify({"error": "Data file not found"}), 404
            
        with open(DATA_FILE, 'r') as file:
            data = json.load(file)
            
        return jsonify(data), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- Requirement 2: Frontend Form & MongoDB Atlas Insertion ---
@app.route('/', methods=['GET', 'POST'])
def index():
    """Renders the form and handles POST submissions to MongoDB."""
    error_message = None

    if request.method == 'POST':
        # Extract data from the submitted form
        name = request.form.get('name')
        email = request.form.get('email')

        # Basic validation
        if not name or not email:
            error_message = "All fields are required."
        else:
            try:
                # Attempt to insert the data into MongoDB Atlas
                collection.insert_one({
                    "name": name,
                    "email": email
                })
                # If successful, redirect to the success page
                return redirect(url_for('success'))
                
            except PyMongoError as e:
                # If MongoDB fails, capture the error to display on the same page
                error_message = f"Database Error: Could not submit data. ({str(e)})"
            except Exception as e:
                # Catch-all for any other unexpected errors
                error_message = f"An unexpected error occurred: {str(e)}"

    # Render the form page. If there's an error, it gets passed to the HTML template.
    return render_template('index.html', error=error_message)

@app.route('/success')
def success():
    """The redirection page upon successful submission."""
    return render_template('success.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)