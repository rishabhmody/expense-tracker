from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import json

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('expenses.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    # Added 'type' column for Income/Expense and 'date'
    conn.execute('''CREATE TABLE IF NOT EXISTS transactions
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  description TEXT, 
                  amount REAL, 
                  category TEXT,
                  type TEXT, 
                  date TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def dashboard():
    conn = get_db_connection()
    
    # Financial Summaries
    income = conn.execute("SELECT SUM(amount) FROM transactions WHERE type='Income'").fetchone()[0] or 0
    expense = conn.execute("SELECT SUM(amount) FROM transactions WHERE type='Expense'").fetchone()[0] or 0
    balance = income - expense

    # Recent Transactions
    recent = conn.execute("SELECT * FROM transactions ORDER BY date DESC, id DESC LIMIT 5").fetchall()

    # Chart Data (Expenses by Category)
    chart_data = conn.execute("SELECT category, SUM(amount) FROM transactions WHERE type='Expense' GROUP BY category").fetchall()
    
    # Process data for Chart.js
    labels = [row['category'] for row in chart_data]
    values = [row[1] for row in chart_data]
    
    conn.close()
    return render_template('dashboard.html', 
                           income=income, 
                           expense=expense, 
                           balance=balance, 
                           recent=recent,
                           chart_labels=json.dumps(labels),
                           chart_values=json.dumps(values))

@app.route('/add', methods=('GET', 'POST'))
def add_transaction():
    if request.method == 'POST':
        desc = request.form['description']
        amt = request.form['amount']
        cat = request.form['category']
        Type = request.form['type']
        date = request.form['date']

        conn = get_db_connection()
        conn.execute('INSERT INTO transactions (description, amount, category, type, date) VALUES (?, ?, ?, ?, ?)',
                     (desc, amt, cat, Type, date))
        conn.commit()
        conn.close()
        return redirect(url_for('dashboard'))
    
    return render_template('add.html')

@app.route('/history')
def history():
    conn = get_db_connection()
    transactions = conn.execute('SELECT * FROM transactions ORDER BY date DESC, id DESC').fetchall()
    conn.close()
    return render_template('history.html', transactions=transactions)

@app.route('/delete/<int:id>', methods=('POST',))
def delete_transaction(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM transactions WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(request.referrer)

if __name__ == '__main__':
    app.run(debug=True)