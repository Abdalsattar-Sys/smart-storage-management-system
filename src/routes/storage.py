from flask import Blueprint, request, jsonify
from src.models.storage_unit import StorageUnit, db
from datetime import datetime

storage_bp = Blueprint('storage', __name__)

@storage_bp.route('/storage-units', methods=['GET'])
def get_storage_units():
    """الحصول على جميع وحدات التخزين"""
    try:
        units = StorageUnit.query.all()
        return jsonify({
            'success': True,
            'data': [unit.to_dict() for unit in units]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'خطأ في جلب وحدات التخزين: {str(e)}'
        }), 500

@storage_bp.route('/storage-units', methods=['POST'])
def create_storage_unit():
    """إنشاء وحدة تخزين جديدة"""
    try:
        data = request.get_json()
        
        # التحقق من البيانات المطلوبة
        required_fields = ['name', 'capacity', 'unit', 'location']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'الحقل {field} مطلوب'
                }), 400
        
        # إنشاء وحدة تخزين جديدة
        unit = StorageUnit(
            name=data['name'],
            capacity=float(data['capacity']),
            unit=data['unit'],
            location=data['location'],
            status=data.get('status', 'متاح')
        )
        
        db.session.add(unit)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم إنشاء وحدة التخزين بنجاح',
            'data': unit.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في إنشاء وحدة التخزين: {str(e)}'
        }), 500

@storage_bp.route('/storage-units/<int:unit_id>', methods=['PUT'])
def update_storage_unit(unit_id):
    """تحديث وحدة تخزين موجودة"""
    try:
        unit = StorageUnit.query.get_or_404(unit_id)
        data = request.get_json()
        
        # تحديث البيانات
        if 'name' in data:
            unit.name = data['name']
        if 'capacity' in data:
            unit.capacity = float(data['capacity'])
        if 'unit' in data:
            unit.unit = data['unit']
        if 'location' in data:
            unit.location = data['location']
        if 'status' in data:
            unit.status = data['status']
        
        unit.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم تحديث وحدة التخزين بنجاح',
            'data': unit.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في تحديث وحدة التخزين: {str(e)}'
        }), 500

@storage_bp.route('/storage-units/<int:unit_id>', methods=['DELETE'])
def delete_storage_unit(unit_id):
    """حذف وحدة تخزين"""
    try:
        unit = StorageUnit.query.get_or_404(unit_id)
        
        # التحقق من عدم وجود طلبات مرتبطة
        if unit.customer_requests:
            return jsonify({
                'success': False,
                'message': 'لا يمكن حذف وحدة التخزين لوجود طلبات مرتبطة بها'
            }), 400
        
        db.session.delete(unit)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم حذف وحدة التخزين بنجاح'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في حذف وحدة التخزين: {str(e)}'
        }), 500

@storage_bp.route('/storage-units/available', methods=['GET'])
def get_available_storage_units():
    """الحصول على وحدات التخزين المتاحة فقط"""
    try:
        units = StorageUnit.query.filter_by(status='متاح').all()
        return jsonify({
            'success': True,
            'data': [unit.to_dict() for unit in units]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'خطأ في جلب وحدات التخزين المتاحة: {str(e)}'
        }), 500

