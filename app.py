from flask import Flask, render_template, request, flash, redirect, url_for, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FloatField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, InputRequired, NumberRange
from models import db, Farmer, Officer, BankAccount, Crop, MSP, Procurement, Payment
from config import Config
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Login required!'


# USER LOADER
@login_manager.user_loader
def load_user(user_id):

    if not user_id:
        return None

    try:
        user_type, id_str = user_id.split("-")
        uid = int(id_str)
    except:
        return None

    if user_type == "farmer":
        return db.session.get(Farmer, uid)

    if user_type == "officer":
        return db.session.get(Officer, uid)

    return None
   


# CREATE TABLES
with app.app_context():

    db.create_all()

    if not Farmer.query.first():

        farmer = Farmer(
            name='Test Farmer',
            email='farmer@test.com',
            address='Sample Village',
            city='Delhi',
            state='Delhi',
            land_area=10.5
        )

        farmer.set_password('123456')
        db.session.add(farmer)
        db.session.commit()

        bank = BankAccount(
            farmer_id=farmer.farmer_id,
            bank_name='SBI',
            account_number='123456789012',
            ifsc_code='SBIN0001234'
        )

        db.session.add(bank)

        officer = Officer(
            name='Procurement Officer',
            email='officer@test.com'
        )

        officer.set_password('123456')
        db.session.add(officer)

        crops = [
            ('Wheat', 'Cereal'),
            ('Rice', 'Cereal'),
            ('Cotton', 'Cash Crop'),
            ('Sugarcane', 'Cash Crop')
        ]

        for crop_name, category in crops:

            crop = Crop(
                crop_name=crop_name,
                crop_category=category
            )

            db.session.add(crop)
            db.session.flush()

            if crop_name == 'Wheat':
                price = 2200
            elif crop_name == 'Rice':
                price = 2100
            elif crop_name == 'Cotton':
                price = 6200
            else:
                price = 3200

            msp = MSP(
                crop_id=crop.crop_id,
                price_per_unit=price
            )

            db.session.add(msp)

        db.session.commit()

        print("Sample data created!")


# FORMS

class LoginForm(FlaskForm):

    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


class RegisterForm(FlaskForm):

    name = StringField('Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password_confirm = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    address = TextAreaField('Address',validators=[DataRequired()])
    city = StringField('City',validators=[DataRequired()])
    state = StringField('State',validators=[DataRequired()])
    land_area = FloatField('Land Area', validators=[InputRequired(), NumberRange(min=0.1)])
    submit = SubmitField('Register')


@app.route('/')
def index():
    return render_template('index.html')


# LOGIN

@app.route('/login', methods=['GET', 'POST'])
def login():

    form = LoginForm()

    if request.method == "POST":
        print("Form submitted")
        print(form.errors)   # ADD THIS LINE

    if form.validate_on_submit():

        farmer = Farmer.query.filter_by(email=form.email.data).first()

        if farmer and farmer.check_password(form.password.data):
            login_user(farmer)
            print("Logged in farmer:", farmer.get_id())
            return redirect(url_for('farmer_dashboard'))

        officer = Officer.query.filter_by(email=form.email.data).first()

        if officer and officer.check_password(form.password.data):
            login_user(officer)
            print("Logged in officer:", officer.get_id())
            return redirect(url_for('officer_dashboard'))

        flash('Invalid email or password')

    return render_template('login.html', form=form)
#register
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    
    # DEBUG: Print when form is submitted
    if request.method == 'POST':
        print("\n=== REGISTRATION ATTEMPT ===")
        print(f"Form submitted: {form.is_submitted()}")
        print(f"Form valid: {form.validate_on_submit()}")
        print(f"Form errors: {form.errors}")
        print(f"CSRF token in request: {request.form.get('csrf_token')}")
        print("=" * 30 + "\n")

    if form.validate_on_submit():
        # Check if email already exists
        if Farmer.query.filter_by(email=form.email.data).first():
            flash('Email already registered!', 'danger')
            return render_template('register.html', form=form)

        try:
            farmer = Farmer(
                name=form.name.data,
                email=form.email.data,
                address=form.address.data,
                city=form.city.data,
                state=form.state.data,
                land_area=form.land_area.data
            )
            farmer.set_password(form.password.data)

            db.session.add(farmer)
            db.session.commit()
            
            print("✓ Farmer registered successfully:", farmer.email)
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            db.session.rollback()
            print(f"✗ Registration error: {str(e)}")
            flash(f'Error: {str(e)}', 'danger')
    
    return render_template('register.html', form=form)

# LOGOUT

@app.route('/logout')
@login_required
def logout():

    logout_user()
    flash('Logged out')

    return redirect(url_for('index'))


# FARMER DASHBOARD

@app.route('/farmer/dashboard')
@login_required
def farmer_dashboard():

    if current_user.get_id().startswith("officer"):
        return redirect(url_for('officer_dashboard'))

    procurements = Procurement.query.filter_by(
        farmer_id=current_user.farmer_id
    ).all()

    bank_accounts = BankAccount.query.filter_by(
        farmer_id=current_user.farmer_id
    ).all()

    msp_prices = db.session.query(Crop, MSP).join(MSP).all()

    return render_template(
        'farmer_dashboard.html',
        procurements=procurements,
        bank_accounts=bank_accounts,
        msp_prices=msp_prices
    )


# SUBMIT PROCUREMENT

@app.route('/farmer/procurement', methods=['POST'])
@login_required
def submit_procurement():

    if current_user.get_id().startswith("officer"):
      return redirect(url_for('officer_dashboard'))

    crop_id = request.form['crop_id']
    quantity = float(request.form['quantity'])

    procurement = Procurement(
        farmer_id=current_user.farmer_id,
        crop_id=crop_id,
        quantity=quantity,
        status='Pending'
    )

    db.session.add(procurement)
    db.session.commit()

    flash('Procurement submitted')

    return redirect(url_for('farmer_dashboard'))


# OFFICER DASHBOARD
@app.route('/officer/dashboard')
@login_required
def officer_dashboard():
    if not current_user.get_id().startswith("officer"):
        return redirect(url_for('farmer_dashboard'))

    # Load procurements with related farmer, crop, and payment
    procurements = Procurement.query.options(
        db.joinedload(Procurement.farmer),
        db.joinedload(Procurement.crop),
        db.joinedload(Procurement.payment)
    ).all()

    # MSP prices for update table
    msp_prices = db.session.query(Crop, MSP).join(MSP).all()

    # Statistics
    stats = {
        "total": Procurement.query.count(),
        "approved": Procurement.query.filter_by(status="Approved").count(),
        "rejected": Procurement.query.filter_by(status="Rejected").count(),
        "pending": Procurement.query.filter_by(status="Pending").count(),
    }

    return render_template(
        'officer_dashboard.html',
        procurements=procurements,
        msp_prices=msp_prices,
        stats=stats
    )


# APPROVE PROCUREMENT

@app.route('/officer/approve/<int:proc_id>')
@login_required
def approve_procurement(proc_id):

    if not current_user.get_id().startswith("officer"):
     return redirect(url_for('farmer_dashboard'))

    procurement = Procurement.query.get_or_404(proc_id)

    procurement.status = 'Approved'
    procurement.officer_id = current_user.officer_id

    msp = MSP.query.filter_by(crop_id=procurement.crop_id).first()

    if msp:

        amount = procurement.quantity * msp.price_per_unit

        payment = Payment(
            procurement_id=procurement.procurement_id,
            amount=amount,
            status='Processed'
        )

        db.session.add(payment)

    db.session.commit()

    flash('Procurement approved')

    return redirect(url_for('officer_dashboard'))


# REJECT PROCUREMENT

@app.route('/officer/reject/<int:proc_id>')
@login_required
def reject_procurement(proc_id):

    if not current_user.get_id().startswith("officer"):
     return redirect(url_for('farmer_dashboard'))
    procurement = Procurement.query.get_or_404(proc_id)

    procurement.status = 'Rejected'
    procurement.officer_id = current_user.officer_id

    db.session.commit()

    flash('Procurement rejected')

    return redirect(url_for('officer_dashboard'))


# UPDATE MSP

@app.route('/officer/update_msp', methods=['POST'])
@login_required
def update_msp():

    if not current_user.get_id().startswith("officer"):
        return redirect(url_for('farmer_dashboard'))

    crop_id = request.form['crop_id']
    price = float(request.form['price_per_unit'])

    MSP.query.filter_by(crop_id=crop_id).delete()

    msp = MSP(
        crop_id=crop_id,
        price_per_unit=price
    )

    db.session.add(msp)
    db.session.commit()

    flash('MSP updated')

    return redirect(url_for('officer_dashboard'))
    
@app.route('/farmer/add_bank_account', methods=['POST'])
@login_required
def add_bank_account():

    bank_name = request.form['bank_name']
    account_number = request.form['account_number']
    ifsc_code = request.form['ifsc_code']

    bank = BankAccount(
        farmer_id=current_user.farmer_id,
        bank_name=bank_name,
        account_number=account_number,
        ifsc_code=ifsc_code
    )

    db.session.add(bank)
    db.session.commit()

    flash("Bank account added successfully")

    return redirect(url_for('farmer_dashboard'))

if __name__ == '__main__':
    app.run(debug=True)