from typing import Dict, List
import re

class DocumentAI:
    """Automated Document Processing with AI"""
    
    def __init__(self):
        self.document_types = {
            'invoice': self._process_invoice,
            'purchase_order': self._process_po,
            'leave_request': self._process_leave
        }
    
    def detect_document_type(self, text: str) -> str:
        """Detect document type from content"""
        text_lower = text.lower()
        
        if any(word in text_lower for word in ['invoice', 'bill', 'payment', 'amount due']):
            return 'invoice'
        elif any(word in text_lower for word in ['purchase order', 'po number', 'requisition']):
            return 'purchase_order'
        elif any(word in text_lower for word in ['leave request', 'vacation', 'time off']):
            return 'leave_request'
        else:
            return 'general'
    
    def process_document(self, text: str, doc_type: str = None) -> Dict:
        """Process document and extract structured data"""
        
        if not doc_type:
            doc_type = self.detect_document_type(text)
        
        if doc_type in self.document_types:
            return self.document_types[doc_type](text)
        else:
            return self._process_general(text)
    
    def _process_invoice(self, text: str) -> Dict:
        """Extract invoice information"""
        data = {
            'type': 'invoice',
            'invoice_number': self._extract_pattern(text, r'invoice\s*#?\s*:?\s*(\w+)', 'N/A'),
            'amount': self._extract_amount(text),
            'date': self._extract_date(text),
            'vendor': self._extract_vendor(text),
            'status': 'pending_approval'
        }
        return data
    
    def _process_po(self, text: str) -> Dict:
        """Extract purchase order information"""
        data = {
            'type': 'purchase_order',
            'po_number': self._extract_pattern(text, r'po\s*#?\s*:?\s*(\w+)', 'N/A'),
            'amount': self._extract_amount(text),
            'date': self._extract_date(text),
            'items': self._extract_items(text),
            'status': 'pending_approval'
        }
        return data
    
    def _process_leave(self, text: str) -> Dict:
        """Extract leave request information"""
        data = {
            'type': 'leave_request',
            'employee_name': self._extract_pattern(text, r'employee:\s*(.+)', 'N/A'),
            'leave_type': self._extract_leave_type(text),
            'start_date': self._extract_date(text),
            'days': self._extract_days(text),
            'status': 'pending_approval'
        }
        return data
    
    def _process_general(self, text: str) -> Dict:
        """Process general document"""
        return {
            'type': 'general',
            'summary': text[:200] + "..." if len(text) > 200 else text,
            'word_count': len(text.split())
        }
    
    # Helper methods for extraction
    def _extract_pattern(self, text: str, pattern: str, default: str) -> str:
        """Extract using regex pattern"""
        match = re.search(pattern, text, re.IGNORECASE)
        return match.group(1).strip() if match else default
    
    def _extract_amount(self, text: str) -> float:
        """Extract monetary amount"""
        # Look for patterns like $1,234.56 or 1234.56
        patterns = [
            r'\$\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'amount[:\s]+\$?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)',
            r'total[:\s]+\$?\s*(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                amount_str = match.group(1).replace(',', '')
                return float(amount_str)
        
        return 0.0
    
    def _extract_date(self, text: str) -> str:
        """Extract date"""
        # Look for date patterns
        date_patterns = [
            r'\d{1,2}/\d{1,2}/\d{4}',
            r'\d{4}-\d{2}-\d{2}',
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}'
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return 'N/A'
    
    def _extract_vendor(self, text: str) -> str:
        """Extract vendor name"""
        patterns = [
            r'vendor[:\s]+(.+?)(?:\n|$)',
            r'from[:\s]+(.+?)(?:\n|$)',
            r'supplier[:\s]+(.+?)(?:\n|$)'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return 'N/A'
    
    def _extract_items(self, text: str) -> List[str]:
        """Extract line items"""
        # Simple extraction - look for lines with quantities
        items = []
        lines = text.split('\n')
        
        for line in lines:
            if re.search(r'\d+\s*x\s*\w+', line, re.IGNORECASE):
                items.append(line.strip())
        
        return items[:5]  # Return max 5 items
    
    def _extract_leave_type(self, text: str) -> str:
        """Detect leave type"""
        text_lower = text.lower()
        
        if 'sick' in text_lower:
            return 'sick_leave'
        elif 'annual' in text_lower or 'vacation' in text_lower:
            return 'annual_leave'
        elif 'emergency' in text_lower:
            return 'emergency_leave'
        else:
            return 'general_leave'
    
    def _extract_days(self, text: str) -> int:
        """Extract number of days"""
        match = re.search(r'(\d+)\s*days?', text, re.IGNORECASE)
        return int(match.group(1)) if match else 0
    
    def validate_document(self, data: Dict) -> Dict:
        """Validate extracted data"""
        validation = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # Check for missing critical fields
        if data.get('type') == 'invoice':
            if data.get('amount', 0) == 0:
                validation['errors'].append('Amount not found')
                validation['is_valid'] = False
            
            if data.get('invoice_number') == 'N/A':
                validation['warnings'].append('Invoice number not found')
        
        elif data.get('type') == 'leave_request':
            if data.get('days', 0) == 0:
                validation['errors'].append('Number of days not specified')
                validation['is_valid'] = False
        
        return validation

# Global instance
document_ai = DocumentAI()