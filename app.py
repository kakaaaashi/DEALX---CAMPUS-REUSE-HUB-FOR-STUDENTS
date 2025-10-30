# DealX - Campus Reuse Hub (Flask)
from flask import Flask, render_template, request, redirect, url_for
import sqlite3, os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['APP_NAME'] = 'DealX'

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
DB_NAME = "items.db"

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def init_db():
    if not os.path.exists(DB_NAME):
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute('''CREATE TABLE items
                    (id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT, price TEXT, description TEXT, contact TEXT, image TEXT, stars REAL)''')
        conn.commit()
        conn.close()

@app.route('/')
def home():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM items ORDER BY id DESC LIMIT 6")
    items = c.fetchall()
    conn.close()
    return render_template("home.html", items=items, config=app.config)

@app.route('/items')
def items():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM items ORDER BY id DESC")
    items = c.fetchall()
    conn.close()
    return render_template("items.html", items=items, config=app.config)

@app.route('/about')
def about():
    return render_template("about.html", config=app.config)

@app.route('/add', methods=['GET', 'POST'])
def add_item():
    if request.method == 'POST':
        name = request.form['name'].strip()
        price = request.form['price'].strip()
        desc = request.form['desc'].strip()
        contact = request.form['contact'].strip()
        stars = float(request.form.get('stars', 0)) if request.form.get('stars') else 0.0
        image_file = request.files.get('image')

        image_path = None
        if image_file and allowed_file(image_file.filename):
            filename = secure_filename(image_file.filename)
            import time
            filename = f"{int(time.time())}_{filename}"
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            image_file.save(save_path)
            image_path = os.path.join('uploads', filename)

        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO items (name, price, description, contact, image, stars) VALUES (?, ?, ?, ?, ?, ?)",
                  (name, price, desc, contact, image_path, stars))
        conn.commit()
        conn.close()
        return redirect(url_for('items'))
    return render_template('add_item.html', config=app.config)

@app.route('/item/<int:item_id>')
def item(item_id):
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute("SELECT * FROM items WHERE id=?", (item_id,))
    item = c.fetchone()
    conn.close()
    if not item:
        return redirect(url_for('items'))
    return render_template("item.html", item=item, config=app.config)

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
