from flask import Flask, render_template, request, jsonify
import csv
import os
from datetime import datetime
import uuid

app = Flask(__name__)

CSV_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "expenses.csv")

# ===== CSV HELPERS =====

def init_csv():
    """Initialize CSV file with headers if it doesn't exist."""
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'date', 'category', 'description', 'amount'])

def read_expenses():
    """Read all expenses from CSV."""
    init_csv()
    expenses = []
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            expenses.append(row)
    return expenses

def write_expenses(expenses):
    """Write all expenses back to CSV."""
    with open(CSV_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'date', 'category', 'description', 'amount'])
        writer.writeheader()
        writer.writerows(expenses)

# ===== ROUTES =====

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

@app.route('/api/expenses', methods=['GET'])
def get_expenses():
    """Get all expenses."""
    expenses = read_expenses()
    return jsonify(expenses)

@app.route('/api/expenses', methods=['POST'])
def add_expense():
    """Add a new expense."""
    data = request.get_json()

    # Validation
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    date = data.get('date', '').strip()
    category = data.get('category', '').strip()
    description = data.get('description', '').strip()
    amount = data.get('amount', '').strip()

    if not date or not category or not description or not amount:
        return jsonify({'error': 'All fields are required'}), 400

    try:
        float(amount)
    except ValueError:
        return jsonify({'error': 'Amount must be a number'}), 400

    if float(amount) <= 0:
        return jsonify({'error': 'Amount must be a positive number'}), 400

    # Generate unique ID
    expense_id = uuid.uuid4().hex[:10]

    # Append to CSV
    expenses = read_expenses()
    new_expense = {
        'id': expense_id,
        'date': date,
        'category': category,
        'description': description,
        'amount': f"{float(amount):.2f}"
    }
    expenses.append(new_expense)
    write_expenses(expenses)

    return jsonify(new_expense), 201

@app.route('/api/expenses/<expense_id>', methods=['DELETE'])
def delete_expense(expense_id):
    """Delete an expense by ID."""
    expenses = read_expenses()
    filtered = [e for e in expenses if e['id'] != expense_id]

    if len(filtered) == len(expenses):
        return jsonify({'error': 'Expense not found'}), 404

    write_expenses(filtered)
    return jsonify({'message': 'Expense deleted successfully'}), 200

# ===== START =====

if __name__ == '__main__':
    init_csv()
    app.run(debug=True, port=5000)
