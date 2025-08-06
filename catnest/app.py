import os
os.makedirs(os.path.join('static', 'uploads'), exist_ok=True)


from flask import Flask, render_template, request, redirect, session, url_for
from flask_mysqldb import MySQL
import os
from werkzeug.utils import secure_filename
from config import Config

app = Flask(__name__)
app.config.from_object(Config)

mysql = MySQL(app)
app.config['UPLOAD_FOLDER'] = Config.UPLOAD_FOLDER

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        cur.close()
        if user:
            session['email'] = email
            session['role'] = user[4]
            session['username'] = user[1]
            if user[4] == 'seller':
                return redirect('/seller')
            else:
                return redirect('/buyer')
        else:
            return "Invalid login"
    return render_template('login.html')

@app.route('/choose')
def choose():
    return render_template('choose.html')

@app.route('/signup/buyer', methods=['GET', 'POST'])
def signup_buyer():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = 'buyer'
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users(username, email, password, role) VALUES (%s, %s, %s, %s)",
                    (username, email, password, role))
        mysql.connection.commit()
        cur.close()
        return redirect('/login')
    return render_template('signup_buyer.html')

@app.route('/signup/seller', methods=['GET', 'POST'])
def signup_seller():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        role = 'seller'
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO users(username, email, password, role) VALUES (%s, %s, %s, %s)",
                    (username, email, password, role))
        mysql.connection.commit()
        cur.close()
        return redirect('/login')
    return render_template('signup_seller.html')

@app.route('/seller', methods=['GET', 'POST'])
def seller():
    if session.get('role') != 'seller':
        return redirect('/login')
    if request.method == 'POST':
        age = request.form['age']
        gender = request.form['gender']
        price = request.form['price']
        photo = request.files['photo']
        filename = secure_filename(photo.filename)
        photo.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        cur = mysql.connection.cursor()
        cur.execute("INSERT INTO cats(photo, age, gender, price, seller_email) VALUES (%s, %s, %s, %s, %s)",
                    (filename, age, gender, price, session['email']))
        mysql.connection.commit()
        cur.close()
    return render_template('seller_dashboard.html')

@app.route('/buyer')
def buyer():
    if session.get('role') != 'buyer':
        return redirect('/login')
    cur = mysql.connection.cursor()
    cur.execute("SELECT photo, age, gender, price FROM cats")
    cats = cur.fetchall()
    cur.close()
    return render_template('buyer_dashboard.html', cats=[{'photo': c[0], 'age': c[1], 'gender': c[2], 'price': c[3]} for c in cats])

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    app.run(debug=True)
