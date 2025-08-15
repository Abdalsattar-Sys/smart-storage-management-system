"""
ملف لإضافة بيانات تجريبية للنظام
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.models.storage_unit import StorageUnit, db
from src.models.customer_request import CustomerRequest
from src.main import app
from datetime import datetime, timedelta

def seed_storage_units():
    """إضافة وحدات تخزين تجريبية"""
    units = [
        {
            'name': 'مستودع A1',
            'capacity': 100.0,
            'unit': 'متر مكعب',
            'location': 'المنطقة الشمالية - الصف 1',
            'status': 'متاح'
        },
        {
            'name': 'مستودع A2',
            'capacity': 150.0,
            'unit': 'متر مكعب',
            'location': 'المنطقة الشمالية - الصف 2',
            'status': 'متاح'
        },
        {
            'name': 'مستودع B1',
            'capacity': 200.0,
            'unit': 'متر مكعب',
            'location': 'المنطقة الجنوبية - الصف 1',
            'status': 'متاح'
        },
        {
            'name': 'مستودع مبرد C1',
            'capacity': 80.0,
            'unit': 'متر مكعب',
            'location': 'المنطقة المبردة - الصف 1',
            'status': 'متاح'
        },
        {
            'name': 'مستودع مجمد D1',
            'capacity': 50.0,
            'unit': 'متر مكعب',
            'location': 'المنطقة المجمدة - الصف 1',
            'status': 'متاح'
        },
        {
            'name': 'مستودع B2',
            'capacity': 120.0,
            'unit': 'متر مكعب',
            'location': 'المنطقة الجنوبية - الصف 2',
            'status': 'مشغول'
        }
    ]
    
    for unit_data in units:
        unit = StorageUnit(**unit_data)
        db.session.add(unit)
    
    db.session.commit()
    print("تم إضافة وحدات التخزين التجريبية بنجاح")

def seed_customer_requests():
    """إضافة طلبات عملاء تجريبية"""
    requests = [
        {
            'customer_name': 'شركة الأمل للتجارة',
            'storage_type': 'جاف',
            'size_required': 50.0,
            'unit': 'متر مكعب',
            'request_date': datetime.utcnow() - timedelta(days=5),
            'initial_priority': 2,
            'status': 'معلق'
        },
        {
            'customer_name': 'محمد أحمد VIP',
            'storage_type': 'مبرد',
            'size_required': 30.0,
            'unit': 'متر مكعب',
            'request_date': datetime.utcnow() - timedelta(days=2),
            'initial_priority': 1,
            'status': 'معلق'
        },
        {
            'customer_name': 'شركة النور للأغذية',
            'storage_type': 'مجمد',
            'size_required': 25.0,
            'unit': 'متر مكعب',
            'request_date': datetime.utcnow() - timedelta(days=1),
            'initial_priority': 1,
            'status': 'معلق'
        },
        {
            'customer_name': 'علي حسن',
            'storage_type': 'جاف',
            'size_required': 15.0,
            'unit': 'متر مكعب',
            'request_date': datetime.utcnow() - timedelta(hours=6),
            'initial_priority': 3,
            'status': 'معلق'
        },
        {
            'customer_name': 'شركة الخليج للصناعات',
            'storage_type': 'جاف',
            'size_required': 180.0,
            'unit': 'متر مكعب',
            'request_date': datetime.utcnow() - timedelta(days=8),
            'initial_priority': 2,
            'status': 'معلق'
        },
        {
            'customer_name': 'فاطمة محمود',
            'storage_type': 'عادي',
            'size_required': 10.0,
            'unit': 'متر مكعب',
            'request_date': datetime.utcnow() - timedelta(hours=2),
            'initial_priority': 4,
            'status': 'معلق'
        }
    ]
    
    for request_data in requests:
        customer_request = CustomerRequest(**request_data)
        db.session.add(customer_request)
    
    db.session.commit()
    print("تم إضافة طلبات العملاء التجريبية بنجاح")

def main():
    """تشغيل إضافة البيانات التجريبية"""
    with app.app_context():
        # التحقق من وجود بيانات مسبقة
        if StorageUnit.query.count() == 0:
            seed_storage_units()
        else:
            print("وحدات التخزين موجودة مسبقاً")
        
        if CustomerRequest.query.count() == 0:
            seed_customer_requests()
        else:
            print("طلبات العملاء موجودة مسبقاً")

if __name__ == '__main__':
    main()

