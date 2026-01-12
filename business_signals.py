"""
Business Signals Detection Module
Detects action and urgent keywords for escalation logic
"""

import re
from typing import Tuple


class BusinessSignalsDetector:
    """Detects business-level signals from user queries"""
    
    # Action keywords - indicating approval/request/payment
    ACTION_KEYWORDS_TH = {"ขอ", "ขออนุมัติ", "อนุมัติ", "ขอจ่าย", "จ่าย", "เบิก", "สั่งซื้อ"}
    ACTION_KEYWORDS_EN = {"request", "approve", "approval", "authorize", "pay", "payment", "purchase", "order"}
    
    # Urgent keywords - indicating time sensitivity
    URGENT_KEYWORDS_TH = {"ด่วน", "เร่ง", "ฉุกเฉิน", "พัง", "ดาวน์", "เสียหาย", "หยุด"}
    URGENT_KEYWORDS_EN = {"urgent", "asap", "emergency", "critical", "down", "broken", "issue", "problem"}
    
    @classmethod
    def detect(cls, query: str, user_dept: str = None) -> dict:
        """
        Detect business signals from query
        
        Args:
            query: User query text (Thai or English)
            user_dept: User department (IT, HR, Accounting, Other)
            
        Returns:
            Dictionary with signal detection results
        """
        query_lower = query.lower()
        
        # Detect action keywords (case-insensitive)
        has_action = cls._has_action_keywords(query_lower)
        
        # Detect urgent keywords (case-insensitive)
        has_urgent = cls._has_urgent_keywords(query_lower)
        
        # Check department match (optional)
        dept_match = cls._check_department_match(query, user_dept) if user_dept else False
        
        return {
            "has_action_keywords": has_action,
            "has_urgent_keywords": has_urgent,
            "query_department_match": dept_match
        }
    
    @classmethod
    def _has_action_keywords(cls, query_lower: str) -> bool:
        """Check if query contains action keywords"""
        # Check Thai keywords
        for keyword in cls.ACTION_KEYWORDS_TH:
            if keyword in query_lower:
                return True
        
        # Check English keywords (word boundary)
        for keyword in cls.ACTION_KEYWORDS_EN:
            if re.search(r'\b' + re.escape(keyword) + r'\b', query_lower):
                return True
        
        return False
    
    @classmethod
    def _has_urgent_keywords(cls, query_lower: str) -> bool:
        """Check if query contains urgent keywords"""
        # Check Thai keywords
        for keyword in cls.URGENT_KEYWORDS_TH:
            if keyword in query_lower:
                return True
        
        # Check English keywords (word boundary)
        for keyword in cls.URGENT_KEYWORDS_EN:
            if re.search(r'\b' + re.escape(keyword) + r'\b', query_lower):
                return True
        
        return False
    
    @classmethod
    def _check_department_match(cls, query: str, user_dept: str) -> bool:
        """Check if query mentions user department"""
        if not user_dept:
            return False
        
        query_lower = query.lower()
        user_dept_lower = user_dept.lower()
        
        # Map department keywords
        dept_keywords = {
            "it": {"ไอที", "it", "เทคนิค", "technical", "system", "ระบบ"},
            "hr": {"ชส", "hr", "human", "บุคคล", "employee", "ลูกจ้าง"},
            "accounting": {"บัญชี", "accounting", "finance", "การเงิน", "invoice"},
            "other": set()
        }
        
        dept_key = user_dept_lower[:2] if len(user_dept_lower) >= 2 else user_dept_lower
        
        # Find matching keywords for department
        for dept, keywords in dept_keywords.items():
            if dept_key in dept or user_dept_lower in dept:
                # Check if any keyword appears in query
                for keyword in keywords:
                    if keyword in query_lower:
                        return True
        
        return False
