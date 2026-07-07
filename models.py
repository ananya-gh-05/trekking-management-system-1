from datetime import datetime

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Users(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(300), nullable=False)
    phone = db.Column(db.String(20), nullable=True)
    emergency_contact = db.Column(db.String(100), nullable=True)  # For Trekkers
    experience_yrs = db.Column(db.Integer, nullable=True)  # For Staff
    # Roles: 'admin', 'staff', 'user'
    role = db.Column(db.String(20), nullable=False, default="user")
    # Status: 'Active' (Approved), 'Pending' (for new staff), 'Blacklisted'
    status = db.Column(db.String(20), nullable=False, default="Active")

    bookings = db.relationship("Booking", backref="user", lazy=True)
    assigned_treks = db.relationship("Trek", backref="staff", lazy=True)


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    # Difficulty: 'Easy', 'Moderate', 'Hard'
    difficulty = db.Column(db.String(50), nullable=False)
    duration_days = db.Column(db.Integer, nullable=False)
    available_slots = db.Column(db.Integer, nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    meeting_point = db.Column(db.String(200), nullable=True)
    cost = db.Column(db.Float, nullable=True)
    staff_notes = db.Column(db.Text, nullable=True)

    # Status: 'Pending', 'Approved', 'Open', 'Closed', 'Completed'
    status = db.Column(db.String(50), default="Pending")
    staff_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)

    bookings = db.relationship("Booking", backref="trek", lazy=True)


class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    booking_date = db.Column(db.DateTime, default=datetime.utcnow)

    # Amount taken from the Booking Confirmation screen
    amount = db.Column(db.Float, nullable=True)

    # Status: 'Booked', 'Cancelled', 'Completed'
    status = db.Column(db.String(50), default="Booked")

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"), nullable=False)
