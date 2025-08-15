import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import json

class AIPrioritySystem:
    """
    نظام ذكي لترتيب أولويات طلبات العملاء بناءً على معايير متعددة
    """
    
    def __init__(self):
        # أوزان المعايير المختلفة (يمكن تعديلها بناءً على احتياجات العمل)
        self.weights = {
            'time_urgency': 0.25,      # إلحاح الوقت (كم مضى على الطلب)
            'initial_priority': 0.20,   # الأولوية الأولية
            'size_factor': 0.15,       # عامل الحجم
            'storage_type': 0.15,      # نوع التخزين
            'customer_value': 0.15,    # قيمة العميل
            'availability': 0.10       # توفر وحدات التخزين المناسبة
        }
        
        # تصنيف أنواع التخزين حسب الأولوية
        self.storage_type_priority = {
            'مجمد': 5,      # أعلى أولوية (حساس للوقت)
            'مبرد': 4,      # أولوية عالية
            'جاف': 3,       # أولوية متوسطة
            'عادي': 2,      # أولوية منخفضة
            'أرشيف': 1     # أقل أولوية
        }
        
        # تصنيف العملاء (يمكن تطويره ليعتمد على قاعدة بيانات العملاء)
        self.customer_tiers = {
            'VIP': 5,
            'دائم': 4,
            'عادي': 3,
            'جديد': 2
        }
    
    def calculate_time_urgency_score(self, request_date: datetime) -> float:
        """
        حساب نقاط إلحاح الوقت بناءً على عمر الطلب
        """
        now = datetime.utcnow()
        days_passed = (now - request_date).days
        
        # كلما زاد عمر الطلب، زادت الأولوية
        if days_passed >= 7:
            return 1.0  # أولوية قصوى للطلبات الأقدم من أسبوع
        elif days_passed >= 3:
            return 0.8
        elif days_passed >= 1:
            return 0.6
        else:
            return 0.4  # طلبات جديدة (أقل من يوم)
    
    def calculate_size_factor_score(self, size_required: float, unit: str) -> float:
        """
        حساب نقاط عامل الحجم - الطلبات الكبيرة قد تحتاج أولوية أعلى
        """
        # تطبيع الحجم حسب الوحدة
        normalized_size = size_required
        if unit == 'طن':
            normalized_size *= 0.5  # تحويل تقريبي للطن إلى متر مكعب
        
        if normalized_size >= 100:
            return 1.0  # طلبات كبيرة جداً
        elif normalized_size >= 50:
            return 0.8
        elif normalized_size >= 20:
            return 0.6
        elif normalized_size >= 10:
            return 0.4
        else:
            return 0.2  # طلبات صغيرة
    
    def get_customer_tier(self, customer_name: str) -> str:
        """
        تحديد فئة العميل (يمكن تطويرها لتعتمد على قاعدة بيانات)
        """
        # منطق بسيط لتحديد فئة العميل
        if 'VIP' in customer_name.upper() or 'مميز' in customer_name:
            return 'VIP'
        elif len(customer_name.split()) > 2:  # افتراض أن الأسماء الطويلة لعملاء مؤسسات
            return 'دائم'
        else:
            return 'عادي'
    
    def calculate_availability_score(self, storage_type: str, size_required: float, 
                                   available_units: List[Dict]) -> float:
        """
        حساب نقاط التوفر بناءً على وحدات التخزين المتاحة
        """
        suitable_units = []
        for unit in available_units:
            if unit['status'] == 'متاح' and unit['capacity'] >= size_required:
                suitable_units.append(unit)
        
        if len(suitable_units) >= 5:
            return 1.0  # توفر ممتاز
        elif len(suitable_units) >= 3:
            return 0.8
        elif len(suitable_units) >= 1:
            return 0.6
        else:
            return 0.2  # توفر محدود
    
    def calculate_priority_score(self, request: Dict, available_units: List[Dict]) -> float:
        """
        حساب النقاط الإجمالية للأولوية لطلب معين
        """
        # حساب نقاط كل معيار
        time_score = self.calculate_time_urgency_score(
            datetime.fromisoformat(request['request_date'].replace('Z', '+00:00'))
        )
        
        initial_priority_score = (6 - request['initial_priority']) / 5.0  # تحويل 1-5 إلى 1.0-0.2
        
        size_score = self.calculate_size_factor_score(
            request['size_required'], request['unit']
        )
        
        storage_type_score = self.storage_type_priority.get(
            request['storage_type'], 3
        ) / 5.0
        
        customer_tier = self.get_customer_tier(request['customer_name'])
        customer_score = self.customer_tiers.get(customer_tier, 3) / 5.0
        
        availability_score = self.calculate_availability_score(
            request['storage_type'], request['size_required'], available_units
        )
        
        # حساب النقاط المرجحة
        total_score = (
            time_score * self.weights['time_urgency'] +
            initial_priority_score * self.weights['initial_priority'] +
            size_score * self.weights['size_factor'] +
            storage_type_score * self.weights['storage_type'] +
            customer_score * self.weights['customer_value'] +
            availability_score * self.weights['availability']
        )
        
        return total_score
    
    def suggest_storage_unit(self, request: Dict, available_units: List[Dict]) -> int:
        """
        اقتراح أفضل وحدة تخزين للطلب
        """
        suitable_units = []
        for unit in available_units:
            if (unit['status'] == 'متاح' and 
                unit['capacity'] >= request['size_required']):
                suitable_units.append(unit)
        
        if not suitable_units:
            return None
        
        # اختيار الوحدة الأنسب (أصغر سعة مناسبة لتوفير المساحة)
        best_unit = min(suitable_units, key=lambda x: x['capacity'])
        return best_unit['id']
    
    def rank_requests(self, requests: List[Dict], available_units: List[Dict]) -> List[Dict]:
        """
        ترتيب طلبات العملاء حسب الأولوية المحسوبة بالذكاء الاصطناعي
        """
        ranked_requests = []
        
        for request in requests:
            if request['status'] == 'معلق':  # فقط الطلبات المعلقة
                priority_score = self.calculate_priority_score(request, available_units)
                suggested_unit_id = self.suggest_storage_unit(request, available_units)
                
                ranked_request = request.copy()
                ranked_request['ai_priority_score'] = priority_score
                ranked_request['suggested_unit_id'] = suggested_unit_id
                
                ranked_requests.append(ranked_request)
        
        # ترتيب حسب النقاط (الأعلى أولاً)
        ranked_requests.sort(key=lambda x: x['ai_priority_score'], reverse=True)
        
        # تعيين أرقام الأولوية (1 للأعلى أولوية)
        for i, request in enumerate(ranked_requests):
            request['ai_priority'] = i + 1
        
        return ranked_requests
    
    def get_priority_explanation(self, request: Dict, available_units: List[Dict]) -> Dict:
        """
        شرح كيفية حساب الأولوية لطلب معين
        """
        time_score = self.calculate_time_urgency_score(
            datetime.fromisoformat(request['request_date'].replace('Z', '+00:00'))
        )
        initial_priority_score = (6 - request['initial_priority']) / 5.0
        size_score = self.calculate_size_factor_score(
            request['size_required'], request['unit']
        )
        storage_type_score = self.storage_type_priority.get(
            request['storage_type'], 3
        ) / 5.0
        customer_tier = self.get_customer_tier(request['customer_name'])
        customer_score = self.customer_tiers.get(customer_tier, 3) / 5.0
        availability_score = self.calculate_availability_score(
            request['storage_type'], request['size_required'], available_units
        )
        
        return {
            'time_urgency': {
                'score': time_score,
                'weight': self.weights['time_urgency'],
                'weighted_score': time_score * self.weights['time_urgency']
            },
            'initial_priority': {
                'score': initial_priority_score,
                'weight': self.weights['initial_priority'],
                'weighted_score': initial_priority_score * self.weights['initial_priority']
            },
            'size_factor': {
                'score': size_score,
                'weight': self.weights['size_factor'],
                'weighted_score': size_score * self.weights['size_factor']
            },
            'storage_type': {
                'score': storage_type_score,
                'weight': self.weights['storage_type'],
                'weighted_score': storage_type_score * self.weights['storage_type']
            },
            'customer_value': {
                'score': customer_score,
                'weight': self.weights['customer_value'],
                'weighted_score': customer_score * self.weights['customer_value'],
                'customer_tier': customer_tier
            },
            'availability': {
                'score': availability_score,
                'weight': self.weights['availability'],
                'weighted_score': availability_score * self.weights['availability']
            }
        }

