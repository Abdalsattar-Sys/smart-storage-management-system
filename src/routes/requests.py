from flask import Blueprint, request, jsonify
from src.models.customer_request import CustomerRequest, db
from src.models.storage_unit import StorageUnit
from src.ai_priority_system import AIPrioritySystem
from datetime import datetime

requests_bp = Blueprint('requests', __name__)
ai_system = AIPrioritySystem()

@requests_bp.route('/customer-requests', methods=['GET'])
def get_customer_requests():
    """الحصول على جميع طلبات العملاء"""
    try:
        requests = CustomerRequest.query.all()
        return jsonify({
            'success': True,
            'data': [req.to_dict() for req in requests]
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'خطأ في جلب طلبات العملاء: {str(e)}'
        }), 500

@requests_bp.route('/customer-requests', methods=['POST'])
def create_customer_request():
    """إنشاء طلب عميل جديد"""
    try:
        data = request.get_json()
        
        # التحقق من البيانات المطلوبة
        required_fields = ['customer_name', 'storage_type', 'size_required', 'unit']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    'success': False,
                    'message': f'الحقل {field} مطلوب'
                }), 400
        
        # إنشاء طلب عميل جديد
        customer_request = CustomerRequest(
            customer_name=data['customer_name'],
            storage_type=data['storage_type'],
            size_required=float(data['size_required']),
            unit=data['unit'],
            initial_priority=int(data.get('initial_priority', 3))
        )
        
        db.session.add(customer_request)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم إنشاء طلب العميل بنجاح',
            'data': customer_request.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في إنشاء طلب العميل: {str(e)}'
        }), 500

@requests_bp.route('/customer-requests/<int:request_id>', methods=['PUT'])
def update_customer_request(request_id):
    """تحديث طلب عميل موجود"""
    try:
        customer_request = CustomerRequest.query.get_or_404(request_id)
        data = request.get_json()
        
        # تحديث البيانات
        if 'customer_name' in data:
            customer_request.customer_name = data['customer_name']
        if 'storage_type' in data:
            customer_request.storage_type = data['storage_type']
        if 'size_required' in data:
            customer_request.size_required = float(data['size_required'])
        if 'unit' in data:
            customer_request.unit = data['unit']
        if 'initial_priority' in data:
            customer_request.initial_priority = int(data['initial_priority'])
        if 'status' in data:
            customer_request.status = data['status']
        if 'assigned_unit_id' in data:
            customer_request.assigned_unit_id = data['assigned_unit_id']
        
        customer_request.updated_at = datetime.utcnow()
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم تحديث طلب العميل بنجاح',
            'data': customer_request.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في تحديث طلب العميل: {str(e)}'
        }), 500

@requests_bp.route('/customer-requests/<int:request_id>', methods=['DELETE'])
def delete_customer_request(request_id):
    """حذف طلب عميل"""
    try:
        customer_request = CustomerRequest.query.get_or_404(request_id)
        
        db.session.delete(customer_request)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم حذف طلب العميل بنجاح'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في حذف طلب العميل: {str(e)}'
        }), 500

@requests_bp.route('/ai-prioritize', methods=['POST'])
def ai_prioritize_requests():
    """ترتيب طلبات العملاء باستخدام الذكاء الاصطناعي"""
    try:
        # جلب الطلبات المعلقة
        pending_requests = CustomerRequest.query.filter_by(status='معلق').all()
        requests_data = [req.to_dict() for req in pending_requests]
        
        # جلب وحدات التخزين المتاحة
        available_units = StorageUnit.query.filter_by(status='متاح').all()
        units_data = [unit.to_dict() for unit in available_units]
        
        # ترتيب الطلبات باستخدام الذكاء الاصطناعي
        ranked_requests = ai_system.rank_requests(requests_data, units_data)
        
        # تحديث قاعدة البيانات بالأولويات الجديدة
        for ranked_req in ranked_requests:
            db_request = CustomerRequest.query.get(ranked_req['id'])
            if db_request:
                db_request.ai_priority = ranked_req['ai_priority']
                db_request.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'تم ترتيب الطلبات بنجاح باستخدام الذكاء الاصطناعي',
            'data': ranked_requests
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في ترتيب الطلبات: {str(e)}'
        }), 500

@requests_bp.route('/ai-assign-units', methods=['POST'])
def ai_assign_storage_units():
    """تخصيص وحدات التخزين للطلبات باستخدام الذكاء الاصطناعي"""
    try:
        # جلب الطلبات المعلقة مرتبة حسب الأولوية
        pending_requests = CustomerRequest.query.filter_by(status='معلق').order_by(
            CustomerRequest.ai_priority.asc().nullslast()
        ).all()
        
        # جلب وحدات التخزين المتاحة
        available_units = StorageUnit.query.filter_by(status='متاح').all()
        units_data = [unit.to_dict() for unit in available_units]
        
        assigned_count = 0
        assignments = []
        
        for req in pending_requests:
            req_data = req.to_dict()
            suggested_unit_id = ai_system.suggest_storage_unit(req_data, units_data)
            
            if suggested_unit_id:
                # تخصيص الوحدة للطلب
                req.assigned_unit_id = suggested_unit_id
                req.status = 'مخصص'
                req.updated_at = datetime.utcnow()
                
                # تحديث حالة وحدة التخزين
                unit = StorageUnit.query.get(suggested_unit_id)
                if unit:
                    unit.status = 'مشغول'
                    unit.updated_at = datetime.utcnow()
                
                # إزالة الوحدة من القائمة المتاحة
                units_data = [u for u in units_data if u['id'] != suggested_unit_id]
                
                assignments.append({
                    'request_id': req.id,
                    'customer_name': req.customer_name,
                    'assigned_unit_id': suggested_unit_id,
                    'unit_name': unit.name if unit else 'غير معروف'
                })
                
                assigned_count += 1
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': f'تم تخصيص {assigned_count} طلب بنجاح',
            'data': {
                'assigned_count': assigned_count,
                'assignments': assignments
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'خطأ في تخصيص وحدات التخزين: {str(e)}'
        }), 500

@requests_bp.route('/priority-explanation/<int:request_id>', methods=['GET'])
def get_priority_explanation(request_id):
    """الحصول على شرح كيفية حساب الأولوية لطلب معين"""
    try:
        customer_request = CustomerRequest.query.get_or_404(request_id)
        req_data = customer_request.to_dict()
        
        # جلب وحدات التخزين المتاحة
        available_units = StorageUnit.query.filter_by(status='متاح').all()
        units_data = [unit.to_dict() for unit in available_units]
        
        explanation = ai_system.get_priority_explanation(req_data, units_data)
        
        return jsonify({
            'success': True,
            'data': {
                'request_info': req_data,
                'priority_explanation': explanation
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'خطأ في جلب شرح الأولوية: {str(e)}'
        }), 500

@requests_bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """الحصول على إحصائيات لوحة المعلومات"""
    try:
        # إحصائيات الطلبات
        total_requests = CustomerRequest.query.count()
        pending_requests = CustomerRequest.query.filter_by(status='معلق').count()
        assigned_requests = CustomerRequest.query.filter_by(status='مخصص').count()
        completed_requests = CustomerRequest.query.filter_by(status='مكتمل').count()
        
        # إحصائيات وحدات التخزين
        total_units = StorageUnit.query.count()
        available_units = StorageUnit.query.filter_by(status='متاح').count()
        occupied_units = StorageUnit.query.filter_by(status='مشغول').count()
        maintenance_units = StorageUnit.query.filter_by(status='صيانة').count()
        
        return jsonify({
            'success': True,
            'data': {
                'requests': {
                    'total': total_requests,
                    'pending': pending_requests,
                    'assigned': assigned_requests,
                    'completed': completed_requests
                },
                'storage_units': {
                    'total': total_units,
                    'available': available_units,
                    'occupied': occupied_units,
                    'maintenance': maintenance_units
                }
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'خطأ في جلب الإحصائيات: {str(e)}'
        }), 500

