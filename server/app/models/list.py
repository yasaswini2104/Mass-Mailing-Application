from app.extensions import db
from datetime import datetime

class ContactList(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    user = db.relationship('User', backref=db.backref('contact_lists', lazy=True))
    contacts = db.relationship('Contact', backref='list', lazy='dynamic', cascade="all, delete-orphan")