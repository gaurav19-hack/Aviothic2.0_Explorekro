from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_migrate import Migrate
import os

# ===============================
# Flask App Configuration
# ===============================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///explorekro.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ===============================
# Initialize Extensions
# ===============================
db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
migrate = Migrate(app, db)

# ===============================
# Database Models
# ===============================
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(200))
    bookings = db.relationship('Booking', backref='user', lazy=True)
    orders = db.relationship('Order', backref='user', lazy=True)

class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50), nullable=False)
    details = db.Column(db.String(200))
    date = db.Column(db.String(100))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='Pending')
    date = db.Column(db.String(100))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.Text)
    image_url = db.Column(db.String(255))
    items = db.relationship('Item', backref='category', lazy=True)

class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)
    price = db.Column(db.Float)
    location = db.Column(db.String(200))
    image_url = db.Column(db.String(255))
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)

# ===============================
# Helper Function: Default Categories
# ===============================
def insert_default_categories():
    default_categories = [
        ("Stays", "Find hotels, hostels, and resorts.", "/static/images/stayp.jpg"),
        ("Food", "Order from local restaurants and cafes.", "/static/images/foodp.jpg"),
        ("Bikes", "Rent or explore different bikes.", "/static/images/bikep.jpg"),
        ("Cars", "Explore car rentals for trips.", "/static/images/carp.jpg"),
    ]
    for name, desc, img in default_categories:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name, description=desc, image_url=img))
    db.session.commit()

# ===============================
# User Session Helper
# ===============================
def get_current_user():
    if 'user_id' in session:
        return User.query.get(session['user_id'])
    return None

# ===============================
# Routes
# ===============================

# ---------- Home ----------
@app.route('/')
def home():
    categories = Category.query.all()
    return render_template('rental1.html', categories=categories, user=get_current_user())

# ---------- Authentication ----------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm = request.form['confirm']
        phone = request.form.get('phone')
        address = request.form.get('address')

        if password != confirm:
            flash("Passwords do not match!", "danger")
            return redirect(url_for('register'))

        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("User already exists!", "danger")
            return redirect(url_for('register'))

        hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
        new_user = User(username=username, email=email, password=hashed_password, phone=phone, address=address)
        db.session.add(new_user)
        db.session.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            session['user_id'] = user.id
            flash("Logged in successfully!", "success")
            return redirect(url_for('home'))
        else:
            flash("Invalid credentials", "danger")

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully!", "info")
    return redirect(url_for('home'))

# ---------- Account ----------
@app.route('/account')
def account():
    user = get_current_user()
    if not user:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    return render_template('account.html', user=user)

@app.route('/my_account')
def my_account():
    user = get_current_user()
    if not user:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    return render_template('my_account.html', user=user)

# ---------- Bookings & Orders ----------
@app.route('/bookings')
def bookings():
    user = get_current_user()
    if not user:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    user_bookings = user.bookings
    return render_template('bookings.html', bookings=user_bookings, user=user)

@app.route('/orders')
def orders():
    user = get_current_user()
    if not user:
        flash("Please login first!", "warning")
        return redirect(url_for('login'))
    user_orders = user.orders
    return render_template('orders.html', orders=user_orders, user=user)

# ---------- Payment & Settings ----------
@app.route('/payment')
def payment():
    user = get_current_user()
    return render_template('payment.html', user=user)

@app.route('/setting')
def setting():
    user = get_current_user()
    return render_template('setting.html', user=user)

# ---------- Search ----------
@app.route('/search')
def search():
    query = request.args.get('q')
    items = []
    if query:
        items = Item.query.filter(Item.name.ilike(f'%{query}%')).all()
    return render_template('search.html', items=items, query=query, user=get_current_user())

# ---------- Rent Now ----------
@app.route('/rentnow/<int:item_id>')
def rentnow(item_id):
    user = get_current_user()
    item = Item.query.get(item_id)
    if not item:
        flash("Item not found!", "danger")
        return redirect(url_for('home'))
    return render_template('rentnow.html', item=item, user=user)

# ---------- Category Pages ----------
@app.route('/stays')
def stays():
    category = Category.query.filter_by(name="Stays").first()
    items = category.items if category else []
    return render_template('stays.html', items=items, user=get_current_user())

@app.route('/foods')
def foods():
    category = Category.query.filter_by(name="Food").first()
    items = category.items if category else []
    return render_template('foods.html', items=items, user=get_current_user())

@app.route('/bikes')
def bikes():
    category = Category.query.filter_by(name="Bikes").first()
    items = category.items if category else []
    return render_template('bike.html', items=items, user=get_current_user())

@app.route('/cars')
def cars():
    category = Category.query.filter_by(name="Cars").first()
    items = category.items if category else []
    return render_template('cars.html', items=items, user=get_current_user())

# ---------- Misc Pages ----------
@app.route('/pp')
def pp():
    return render_template('pp.html', user=get_current_user())

@app.route('/stays')  # already defined above
def stays_page():
    return render_template('stays.html', user=get_current_user())

@app.route('/t&s')
def terms():
    return render_template('t&s.html', user=get_current_user())

# ===============================
# Run the App
# ===============================
if __name__ == '__main__':
    if not os.path.exists('explorekro.db'):
        with app.app_context():
            db.create_all()
            insert_default_categories()
    app.run(debug=True)
