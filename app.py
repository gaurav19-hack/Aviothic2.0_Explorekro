from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Models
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
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(50), default='Pending')
    date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))

with app.app_context():
    db.create_all()

# Helpers
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

# Routes
@app.route('/')
def home():
    return render_template('rental1.html')

@app.route('/<page>')
def static_pages(page):
    valid_pages = ['stay', 'foods', 'bikes', 'cars', 'payment', 'setting', 'pp', 'terms', 'rentnow']
    templates = {'stay': 'stays.html', 'foods': 'foods.html', 'bikes': 'bike.html', 'cars': 'cars.html',
                 'payment': 'payment.html', 'setting': 'setting.html', 'pp': 'pp.html', 'terms': 't&s.html', 'rentnow': 'rentnow.html'}
    if page in valid_pages:
        return render_template(templates[page])
    return redirect(url_for('home'))

@app.route('/account')
@login_required
def account():
    user = User.query.get(session['user_id'])
    return render_template('account.html', user=user)

@app.route('/orders')
@login_required
def orders():
    user = User.query.get(session['user_id'])
    return render_template('orders.html', orders=user.orders)

@app.route('/bookings')
@login_required
def bookings():
    user = User.query.get(session['user_id'])
    return render_template('bookings.html', bookings=user.bookings)

@app.route('/api/bookings', methods=['GET', 'POST'])
@login_required
def api_bookings():
    user = User.query.get(session['user_id'])
    if request.method == 'GET':
        return jsonify({'success': True, 'bookings': [{'id': b.id, 'type': b.type, 'details': b.details, 'date': b.date.strftime('%Y-%m-%d')} for b in user.bookings]})
    data = request.get_json()
    new_booking = Booking(type=data['type'], details=data.get('details', ''), user_id=user.id)
    db.session.add(new_booking)
    db.session.commit()
    return jsonify({'success': True, 'booking_id': new_booking.id})

@app.route('/api/bookings/<int:id>', methods=['GET', 'PUT', 'DELETE'])
@login_required
def single_booking(id):
    booking = Booking.query.filter_by(id=id, user_id=session['user_id']).first()
    if not booking:
        return jsonify({'success': False, 'message': 'Booking not found'}), 404
    if request.method == 'GET':
        return jsonify({'success': True, 'booking': {'id': booking.id, 'type': booking.type, 'details': booking.details, 'date': booking.date.strftime('%Y-%m-%d')}})
    data = request.get_json()
    booking.type = data.get('type', booking.type)
    booking.details = data.get('details', booking.details)
    if request.method == 'DELETE': db.session.delete(booking)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Updated' if request.method == 'PUT' else 'Deleted'})

@app.route('/api/orders', methods=['GET', 'POST'])
@login_required
def api_orders():
    user = User.query.get(session['user_id'])
    if request.method == 'GET':
        return jsonify({'success': True, 'orders': [{'id': o.id, 'item': o.item, 'status': o.status, 'date': o.date.strftime('%Y-%m-%d')} for o in user.orders]})
    data = request.get_json()
    new_order = Order(item=data['item'], user_id=user.id)
    db.session.add(new_order)
    db.session.commit()
    return jsonify({'success': True, 'order_id': new_order.id})

# Auth Routes
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username, email = request.form['username'], request.form['email']
        password, confirm = request.form['password'], request.form['confirm']
        if password != confirm:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        if User.query.filter((User.email == email) | (User.username == username)).first():
            flash('User already exists!', 'danger')
            return redirect(url_for('register'))
        new_user = User(username=username, email=email, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        flash('Registration successful!', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email, password = request.form['email'], request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            flash('Logged in successfully!', 'success')
            return redirect(url_for('account'))
        flash('Invalid email or password!', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully!', 'info')
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
