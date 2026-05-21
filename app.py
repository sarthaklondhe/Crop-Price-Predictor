from flask import Flask, render_template, request, redirect, session
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os

app = Flask(__name__)
app.secret_key = "secret123"

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.commit()
    conn.close()

init_db()

# -------- REGISTER --------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')

# -------- LOGIN --------
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user'] = username
            return redirect('/')
        else:
            return "Invalid login"

    return render_template('login.html')

# -------- LOGOUT --------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# -------- HOME --------
@app.route('/')
def home():
    if 'user' not in session:
        return redirect('/login')

    data = pd.read_csv("data.csv")

    return render_template(
        'index.html',
        crops=sorted(data['Crop'].unique()),
        cities=sorted(data['City'].unique()),

        # 🔥 SESSION MEMORY
        selected_crop=session.get('selected_crop'),
        selected_city=session.get('selected_city'),
        selected_sub=session.get('selected_sub'),
        selected_day=session.get('selected_day')
    )

# -------- PREDICT --------
@app.route('/predict', methods=['POST'])
def predict():
    if 'user' not in session:
        return redirect('/login')

    crop = request.form['crop']
    city = request.form['city']
    sub = request.form['submarket']
    day = int(request.form['day'])

    # 🔥 SAVE USER SELECTION
    session['selected_crop'] = crop
    session['selected_city'] = city
    session['selected_sub'] = sub
    session['selected_day'] = day

    data = pd.read_csv("data.csv")

    filtered = data[
        (data['Crop'] == crop) &
        (data['City'] == city) &
        (data['SubMarket'] == sub)
    ]

    prices = filtered['Price'].tail(7).tolist()

    # -------- SAFETY --------
    if len(prices) == 0:
        return render_template(
            'index.html',
            result="❌ No data available",
            crops=sorted(data['Crop'].unique()),
            cities=sorted(data['City'].unique()),
            selected_crop=crop,
            selected_city=city,
            selected_sub=sub,
            selected_day=day
        )

    # -------- CURRENT PRICE --------
    current_price = prices[-1]

    # -------- PREDICTION --------
    current = prices.copy()
    predictions = []

    for _ in range(day):
        next_val = sum(current) / len(current)
        predictions.append(round(next_val, 2))
        current.pop(0)
        current.append(next_val)

    predicted_price = predictions[-1]

    # -------- TREND --------
    if predicted_price > current_price:
        trend = "↑ Increasing"
    else:
        trend = "↓ Decreasing"

    # -------- BEST DAY --------
    max_price = max(predictions)
    best_day = predictions.index(max_price) + 1

    # -------- GRAPH --------
    if not os.path.exists("static"):
        os.makedirs("static")

    plt.figure()
    plt.plot(range(1, 8), prices, label="Past")
    plt.plot(range(8, 8+day), predictions, linestyle='dashed', label="Future")
    plt.legend()
    plt.savefig("static/graph.png")
    plt.close()

    return render_template(
        'index.html',
        result=f"{crop} in {sub}, {city} → ₹{predicted_price}",
        graph="graph.png",
        crops=sorted(data['Crop'].unique()),
        cities=sorted(data['City'].unique()),
        predictions=predictions,
        current_price=current_price,
        trend=trend,
        best_day=best_day,
        max_price=max_price,

        # 🔥 RETURN SELECTION
        selected_crop=crop,
        selected_city=city,
        selected_sub=sub,
        selected_day=day
    )

# -------- RUN --------
if __name__ == "__main__":
    app.run(debug=True)