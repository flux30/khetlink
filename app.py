from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_mail import Mail, Message as MailMessage
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models import db, User, Product, Message, OTPVerification, Booking
from config import Config
from datetime import datetime, timedelta
import secrets
import os
import json
from functools import wraps
from PIL import Image
import io
from datetime import datetime
import pytz
IST = pytz.timezone('Asia/Kolkata')

# Create instance folder if it doesn't exist
os.makedirs('instance', exist_ok=True)

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
mail = Mail(app)

@app.template_filter('from_json')
def from_json_filter(value):
    """Parse JSON string to Python object"""
    import json
    try:
        return json.loads(value)
    except:
        return []

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.template_filter('ist_time')
def ist_time_filter(utc_dt):
    """Convert UTC datetime to IST and format"""
    if utc_dt is None:
        return ''
    
    # If datetime is naive (no timezone), assume it's UTC
    if utc_dt.tzinfo is None:
        utc_dt = pytz.utc.localize(utc_dt)
    
    # Convert to IST
    ist = pytz.timezone('Asia/Kolkata')
    ist_dt = utc_dt.astimezone(ist)
    
    return ist_dt.strftime('%I:%M %p')


os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ===== HELPER FUNCTIONS =====

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login first', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def send_otp_email(email, otp):
    try:
        msg = MailMessage(
            subject='KhetLink - Email Verification',
            recipients=[email],
            html=f"""
            <!DOCTYPE html>
            <html>
                <head>
                    <meta charset="UTF-8">
                    <meta name="viewport" content="width=device-width, initial-scale=1.0">
                    <style>
                        body {{
                            font-family: 'Lexend', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                            background: #0c0d0c;
                            color: #f2f2f2;
                            margin: 0;
                            padding: 0;
                        }}
                        .container {{
                            max-width: 500px;
                            margin: 0 auto;
                            padding: 40px 20px;
                        }}
                        .email-wrapper {{
                            background: #161616;
                            border: 1px solid #1e1e1e;
                            border-radius: 8px;
                            padding: 40px;
                            text-align: center;
                        }}
                        .logo {{
                            font-size: 28px;
                            font-weight: 700;
                            color: #6bce8c;
                            margin-bottom: 24px;
                        }}
                        .email-header {{
                            margin-bottom: 32px;
                        }}
                        .email-header h2 {{
                            font-size: 24px;
                            font-weight: 700;
                            color: #f2f2f2;
                            margin: 0 0 8px 0;
                        }}
                        .email-header p {{
                            font-size: 14px;
                            color: #a8a8a8;
                            margin: 0;
                        }}
                        .otp-section {{
                            margin: 32px 0;
                            padding: 24px;
                            background: #0c0d0c;
                            border: 1px solid #1e1e1e;
                            border-radius: 8px;
                        }}
                        .otp-code {{
                            font-size: 36px;
                            font-weight: 700;
                            color: #6bce8c;
                            letter-spacing: 8px;
                            margin: 16px 0;
                            font-family: 'Lexend', monospace;
                        }}
                        .otp-note {{
                            font-size: 13px;
                            color: #a8a8a8;
                            margin-top: 12px;
                        }}
                        .email-footer {{
                            margin-top: 32px;
                            padding-top: 24px;
                            border-top: 1px solid #1e1e1e;
                        }}
                        .footer-text {{
                            font-size: 12px;
                            color: #a8a8a8;
                            margin: 0;
                        }}
                        .footer-text a {{
                            color: #6bce8c;
                            text-decoration: none;
                        }}
                        .button {{
                            display: inline-block;
                            background: #6bce8c;
                            color: #0c0d0c;
                            padding: 12px 32px;
                            border-radius: 8px;
                            text-decoration: none;
                            font-weight: 600;
                            font-size: 14px;
                            margin: 24px 0;
                        }}
                        .warning {{
                            background: rgba(239, 68, 68, 0.1);
                            border: 1px solid rgba(239, 68, 68, 0.3);
                            color: #ef4444;
                            padding: 12px;
                            border-radius: 6px;
                            font-size: 12px;
                            margin-top: 16px;
                        }}
                    </style>
                </head>
                <body>
                    <div class="container">
                        <div class="email-wrapper">
                            <div class="logo">🌾 KhetLink</div>
                            
                            <div class="email-header">
                                <h2>Verify Your Email</h2>
                                <p>Welcome to KhetLink! Confirm your email to get started.</p>
                            </div>

                            <div class="otp-section">
                                <p style="font-size: 14px; color: #a8a8a8; margin: 0 0 16px 0;">Your verification code:</p>
                                <div class="otp-code">{otp}</div>
                                <p class="otp-note">This code will expire in 10 minutes</p>
                            </div>

                            <p style="font-size: 14px; color: #f2f2f2; margin: 24px 0;">Don't share this code with anyone. KhetLink staff will never ask for it.</p>

                            <div class="warning">
                                ⚠️ If you didn't request this verification, please ignore this email or contact support immediately.
                            </div>

                            <div class="email-footer">
                                <p class="footer-text">© 2025 KhetLink. All rights reserved. | <a href="#">Privacy Policy</a> | <a href="#">Terms of Service</a></p>
                            </div>
                        </div>
                    </div>
                </body>
            </html>
            """
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def save_uploaded_images(files):
    image_paths = []
    for file in files:
        if file and file.filename and allowed_file(file.filename):
            try:
                img = Image.open(file)
                img.thumbnail((1200, 1200))
                filename = f"{secrets.token_hex(8)}.jpg"
                img.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_paths.append(f"static/uploads/{filename}")
            except Exception as e:
                print(f"Error processing image: {e}")
    return image_paths

# ===== ROUTES =====

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = request.get_json()
        
        # Validate required fields
        if not data.get('email') or not data.get('password') or not data.get('first_name') or not data.get('role'):
            return jsonify({'error': 'Missing required fields'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already exists'}), 400
        
        # Send OTP
        otp = str(secrets.randbelow(999999)).zfill(6)
        expires_at = datetime.utcnow() + timedelta(minutes=10)
        
        otp_record = OTPVerification.query.filter_by(email=data['email']).first()
        if otp_record:
            otp_record.otp = otp
            otp_record.expires_at = expires_at
            otp_record.is_verified = False
        else:
            otp_record = OTPVerification(email=data['email'], otp=otp, expires_at=expires_at)
            db.session.add(otp_record)
        
        db.session.commit()
        
        if send_otp_email(data['email'], otp):
            session['signup_data'] = {
                'first_name': data['first_name'],
                'last_name': data.get('last_name', ''),
                'email': data['email'],
                'password': data['password'],
                'role': data['role']
            }
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Failed to send OTP'}), 500
    
    return render_template('signup.html')

@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    data = request.json
    email = data.get('email')
    otp = data.get('otp')
    
    otp_record = OTPVerification.query.filter_by(email=email).first()
    
    if not otp_record:
        return jsonify({'error': 'OTP not found'}), 400
    
    if datetime.utcnow() > otp_record.expires_at:
        return jsonify({'error': 'OTP expired'}), 400
    
    if otp_record.otp != otp:
        return jsonify({'error': 'Invalid OTP'}), 400
    
    # Create user
    signup_data = session.get('signup_data')
    user = User(
        first_name=signup_data['first_name'],
        last_name=signup_data['last_name'],
        email=email,
        password=generate_password_hash(signup_data['password']),
        role=signup_data['role']
    )
    db.session.add(user)
    otp_record.is_verified = True
    db.session.commit()
    session.pop('signup_data', None)
    
    return jsonify({'success': True})

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        
        if not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if user and check_password_hash(user.password, data['password']):
            session['user_id'] = user.id
            session['user_email'] = user.email
            session['user_role'] = user.role
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    category = request.args.get('category', '')
    
    # Base query - only show active products
    query = Product.query.filter_by(status='active')
    
    # Apply search filter
    if search:
        query = query.filter(
            db.or_(
                Product.title.ilike(f'%{search}%'),
                Product.description.ilike(f'%{search}%'),
                Product.location.ilike(f'%{search}%')
            )
        )
    
    # Apply category filter
    if category:
        query = query.filter_by(category=category)
    
    # Paginate results
    products = query.order_by(Product.created_at.desc()).paginate(page=page, per_page=12)
    
    # Get all unique categories for filter dropdown
    categories = db.session.query(Product.category).filter_by(status='active').distinct().all()
    
    return render_template(
        'dashboard.html',
        products=products,
        categories=categories,
        search=search,
        category=category
    )
@app.route('/create-ad', methods=['GET', 'POST'])
@login_required
def create_ad():
    user = User.query.get(session.get('user_id'))
    
    if not user or user.role == 'Buyer':
        flash('Only equipment owners can create listings.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        files = request.files.getlist('images')
        image_paths = []
        
        # Save each uploaded file
        for file in files[:3]:  # Max 3 images
            if file and file.filename:
                filename = secure_filename(file.filename)
                # Use timestamp to make filename unique
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                unique_filename = f"{timestamp}_{filename}"
                
                # Save to uploads folder
                filepath = os.path.join('static', 'uploads', unique_filename)
                file.save(filepath)
                
                # Store relative path for templates
                image_paths.append(f'uploads/{unique_filename}')
        
        product = Product(
            title=request.form['title'],
            description=request.form['description'],
            category=request.form['category'],
            price_per_day=float(request.form['price_per_day']),
            location=request.form['location'],
            owner_id=session['user_id'],
            images=json.dumps(image_paths) if image_paths else json.dumps([]),
            available_from=datetime.fromisoformat(request.form['available_from']) if request.form.get('available_from') else None,
            available_to=datetime.fromisoformat(request.form['available_to']) if request.form.get('available_to') else None
        )
        db.session.add(product)
        db.session.commit()
        
        flash('Product created successfully', 'success')
        return redirect(url_for('my_ads'))
    
    return render_template('create_ad.html')

@app.route('/product/<int:product_id>')
@login_required
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product_detail.html', product=product)

@app.route('/chat/<int:product_id>', methods=['GET', 'POST'])
@login_required
def chat(product_id):
    product = Product.query.get_or_404(product_id)
    
    if request.method == 'POST':
        content = request.form.get('message')
        if content:
            message = Message(
                content=content,
                sender_id=session['user_id'],
                product_id=product_id,
                created_at=datetime.now(pytz.utc)  # Store UTC time
            )
            db.session.add(message)
            db.session.commit()
            flash('Message sent!', 'success')
        return redirect(url_for('chat', product_id=product_id))
    
    messages = Message.query.filter_by(product_id=product_id).order_by(Message.created_at).all()
    return render_template('chat.html', product=product, messages=messages)

@app.route('/my-ads')
@login_required
def my_ads():
    user = User.query.get(session.get('user_id'))
    
    # Check if user exists
    if not user:
        flash('User not found. Please login again.', 'error')
        return redirect(url_for('login'))
    
    # Block buyers from accessing my_ads
    if user.role == 'Buyer':
        flash('Buyers cannot access this page. This page is for equipment owners only.', 'error')
        return redirect(url_for('dashboard'))
    
    if user.role not in ['Owner', 'Both']:
        flash('You are not authorized to access this page.', 'error')
        return redirect(url_for('dashboard'))
    
    products = Product.query.filter_by(owner_id=session['user_id']).all()
    return render_template('my_ads.html', products=products)

@app.route('/delete-ad/<int:product_id>', methods=['POST'])
@login_required
def delete_ad(product_id):
    product = Product.query.get_or_404(product_id)
    if product.owner_id != session['user_id']:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(product)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/profile')
@login_required
def profile():
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/user/<int:user_id>')
def view_user_profile(user_id):
    """View another user's public profile"""
    user = User.query.get_or_404(user_id)
    
    if session.get('user_id') == user_id:
        # If it's your own profile, redirect to profile page
        return redirect(url_for('profile'))
    
    # For other users, show a read-only public profile
    return render_template('public_profile.html', user=user)


@app.route('/update-profile', methods=['POST'])
@login_required
def update_profile():
    user = User.query.get(session['user_id'])
    user.first_name = request.form.get('first_name', user.first_name)
    user.last_name = request.form.get('last_name', user.last_name)
    user.phone = request.form.get('phone', user.phone)
    user.location = request.form.get('location', user.location)
    user.bio = request.form.get('bio', user.bio)
    
    if 'profile_picture' in request.files:
        file = request.files['profile_picture']
        if file and allowed_file(file.filename):
            img = Image.open(file)
            img.thumbnail((300, 300))
            filename = f"avatar_{user.id}.jpg"
            img.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            user.profile_picture = f"static/uploads/{filename}"
    
    db.session.commit()
    flash('Profile updated successfully', 'success')
    return redirect(url_for('profile'))

@app.errorhandler(404)
def not_found(error):
    return render_template('index.html'), 404


# ===== SEED DEMO DATA =====

def create_thumbnail(image_path, thumbnail_size=(300, 300)):
    """Create a thumbnail for the image"""
    try:
        img = Image.open(image_path)
        img.thumbnail(thumbnail_size, Image.Resampling.LANCZOS)
        
        # Save thumbnail with _thumb suffix
        thumb_path = image_path.rsplit('.', 1)[0] + '_thumb.jpg'
        img.save(thumb_path, quality=85)
        
        return thumb_path
    except Exception as e:
        print(f"Error creating thumbnail: {e}")
        return image_path
    
def seed_demo_data():
    """Create demo products if none exist"""
    # Check if demo user already exists
    demo_owner = User.query.filter_by(email='owner@demo.com').first()
    
    if demo_owner and Product.query.filter_by(owner_id=demo_owner.id).first():
        return  # Demo data already exists, skip
    
    # If demo user doesn't exist, create it
    if not demo_owner:
        demo_owner = User(
            first_name='Demo',
            last_name='Owner',
            email='owner@demo.com',
            password=generate_password_hash('password123'),
            role='Both',
            location='Haryana',
            bio='Providing quality agricultural equipment for rent'
        )
        db.session.add(demo_owner)
        db.session.commit()
    
    # Create demo products with local image paths
    demo_products = [
        {
            'title': 'John Deere Tractor',
            'description': 'Powerful John Deere tractor suitable for ploughing, tilling, and general farm work. Well-maintained and recently serviced. Perfect for small to medium farms.',
            'category': 'Tractor',
            'price_per_day': 1500,
            'location': 'Gurgaon, Haryana',
            'images': json.dumps(['images/demo_tractor.jpeg']),  # Updated path
            'owner_id': demo_owner.id
        },
        {
            'title': 'Swaraj Harvester',
            'description': 'Latest model Swaraj combine harvester for efficient grain harvesting. Fuel-efficient and easy to operate. Ideal for wheat and rice harvesting during season.',
            'category': 'Harvester',
            'price_per_day': 2000,
            'location': 'Panipat, Haryana',
            'images': json.dumps(['images/demo_harvester.jpg']),  # Updated path
            'owner_id': demo_owner.id
        },
        {
            'title': 'Jyoti Plough',
            'description': 'Traditional yet effective Jyoti plough for primary and secondary tillage. Perfect for breaking new ground or preparing soil for seeding. Heavy-duty construction.',
            'category': 'Plough',
            'price_per_day': 800,
            'location': 'Hisar, Haryana',
            'images': json.dumps(['images/demo_plough.jpg']),  # Updated path
            'owner_id': demo_owner.id
        },
        {
            'title': 'Mahindra Cultivator',
            'description': 'Versatile Mahindra cultivator for soil preparation and weed control. Suitable for various crops and soil types. Easy to operate and maintain.',
            'category': 'Cultivator',
            'price_per_day': 1200,
            'location': 'Faridabad, Haryana',
            'images': json.dumps(['images/demo_cultivator.jpg']),  # Updated path
            'owner_id': demo_owner.id
        }
    ]
    
    for prod_data in demo_products:
        product = Product(**prod_data, status='active')
        db.session.add(product)
    
    db.session.commit()
    print("✅ Demo data created successfully with local images!")

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_demo_data()
    app.run(debug=True)