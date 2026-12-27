from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime



db = SQLAlchemy()

class Farmer(db.Model, UserMixin):
    __tablename__ = 'farmer'
    
    farmer_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(50), nullable=False)
    state = db.Column(db.String(50), nullable=False)
    land_area = db.Column((db.Float),nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    bank_accounts = db.relationship('BankAccount', backref='farmer', lazy=True, cascade='all, delete-orphan')
    procurements = db.relationship('Procurement', backref='farmer', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
       self.password_hash = password

    def check_password(self, password):
       return self.password_hash == password

    def get_id(self):
        return f"farmer-{self.farmer_id}"
    @property
    def is_officer(self):
        return False

class Officer(db.Model, UserMixin):
    __tablename__ = 'officer'
    
    officer_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    procurements = db.relationship('Procurement', backref='officer', lazy=True)
    def set_password(self, password):
        self.password_hash = password

    def check_password(self, password):
        return self.password_hash == password
    def get_id(self):
        return f"officer-{self.officer_id}"
    @property
    def is_officer(self):
        return True

    

    
   
    
    # Relationships
   

class BankAccount(db.Model):
    __tablename__ = 'bank_account'
    
    account_id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('farmer.farmer_id'), nullable=False)
    bank_name = db.Column(db.String(100), nullable=False)
    account_number = db.Column(db.String(20), nullable=False)
    ifsc_code = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Crop(db.Model):
    __tablename__ = 'crop'
    
    crop_id = db.Column(db.Integer, primary_key=True)
    crop_name = db.Column(db.String(100), nullable=False)
    crop_category = db.Column(db.String(50))
    unit = db.Column(db.String(20), default='Quintal')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    msp_prices = db.relationship('MSP', backref='crop', lazy=True, cascade='all, delete-orphan')
    procurements = db.relationship('Procurement', backref='crop', lazy=True)

class MSP(db.Model):
    __tablename__ = 'msp'
    
    msp_id = db.Column(db.Integer, primary_key=True)
    crop_id = db.Column(db.Integer, db.ForeignKey('crop.crop_id'), nullable=False)
    price_per_unit = db.Column(db.Float, nullable=False)
    effective_date = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class Procurement(db.Model):
    __tablename__ = 'procurement'
    
    procurement_id = db.Column(db.Integer, primary_key=True)
    farmer_id = db.Column(db.Integer, db.ForeignKey('farmer.farmer_id'), nullable=False)
    officer_id = db.Column(db.Integer, db.ForeignKey('officer.officer_id'))
    crop_id = db.Column(db.Integer, db.ForeignKey('crop.crop_id'), nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='Pending')  # Pending, Approved, Rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationship
    payment = db.relationship('Payment', backref='procurement', uselist=False, cascade='all, delete-orphan')

class Payment(db.Model):
    __tablename__ = 'payment'
    
    payment_id = db.Column(db.Integer, primary_key=True)
    procurement_id = db.Column(db.Integer, db.ForeignKey('procurement.procurement_id'), nullable=False, unique=True)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Pending')  # Pending, Processed, Failed
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)