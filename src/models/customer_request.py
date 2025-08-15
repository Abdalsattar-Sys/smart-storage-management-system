from src.models.user import db
from datetime import datetime

class CustomerRequest(db.Model):
    __tablename__ = 'customer_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_name = db.Column(db.String(100), nullable=False)
    storage_type = db.Column(db.String(50), nullable=False)  # جاف، مبرد، مجمد، إلخ
    size_required = db.Column(db.Float, nullable=False)
    unit = db.Column(db.String(20), nullable=False)  # متر مكعب، طن، إلخ
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    initial_priority = db.Column(db.Integer, nullable=False, default=3)  # 1-5، 1 هي الأعلى
    ai_priority = db.Column(db.Integer, nullable=True)  # الأولوية المحددة بواسطة الذكاء الاصطناعي
    assigned_unit_id = db.Column(db.Integer, db.ForeignKey('storage_units.id'), nullable=True)
    status = db.Column(db.String(20), nullable=False, default='معلق')  # معلق، مخصص، مكتمل، ملغى
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'customer_name': self.customer_name,
            'storage_type': self.storage_type,
            'size_required': self.size_required,
            'unit': self.unit,
            'request_date': self.request_date.isoformat() if self.request_date else None,
            'initial_priority': self.initial_priority,
            'ai_priority': self.ai_priority,
            'assigned_unit_id': self.assigned_unit_id,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<CustomerRequest {self.customer_name} - {self.storage_type}>'

