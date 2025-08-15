from src.models.user import db
from datetime import datetime

class StorageUnit(db.Model):
    __tablename__ = 'storage_units'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    capacity = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # متر مكعب، طن، إلخ
    location = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(20), nullable=False, default='متاح')  # متاح، مشغول، صيانة
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # علاقة مع طلبات العملاء
    customer_requests = db.relationship('CustomerRequest', backref='assigned_unit', lazy=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'capacity': self.capacity,
            'unit': self.unit,
            'location': self.location,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<StorageUnit {self.name}>'

