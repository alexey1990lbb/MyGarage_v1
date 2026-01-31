from datetime import datetime
from flask_login import UserMixin
from .extensions import db



class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(80), nullable=False)
    cars = db.relationship('Car', backref='owner', lazy=True)


class Car(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    fuel_type = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


class CarHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    brand = db.Column(db.String(50), nullable=False)
    model = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    fuel_type = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)

    deleted_at = db.Column(db.DateTime, default=datetime.now)
    deleted_by_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    deleted_by = db.relationship('User', backref='deleted_cars')
