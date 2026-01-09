"""
Business Logic - Invoice Processing

Provides invoice processing and financial calculation utilities.
"""

from typing import List, Dict, Any
from datetime import datetime, timedelta


class InvoiceProcessor:
    """Handles invoice processing and calculations."""

    @staticmethod
    def calculate_invoice_total(
        items: List[Dict[str, Any]],
        tax_rate: float = 0.0,
        discount: float = 0.0
    ) -> Dict[str, float]:
        """
        Calculate invoice totals.

        Args:
            items: List of item dicts with 'quantity', 'unit_price'
            tax_rate: Tax rate as decimal (e.g., 0.1 for 10%)
            discount: Discount as decimal

        Returns:
            Dictionary with subtotal, tax, discount, and total
        """
        subtotal = sum(item['quantity'] * item['unit_price'] for item in items)
        discount_amount = subtotal * discount
        taxable = subtotal - discount_amount
        tax = taxable * tax_rate
        total = taxable + tax

        return {
            'subtotal': round(subtotal, 2),
            'discount': round(discount_amount, 2),
            'tax': round(tax, 2),
            'total': round(total, 2)
        }

    @staticmethod
    def generate_invoice_number(prefix: str = 'INV', sequence: int = 1) -> str:
        """
        Generate invoice number.

        Args:
            prefix: Invoice number prefix
            sequence: Sequence number

        Returns:
            Invoice number
        """
        date_part = datetime.now().strftime('%Y%m%d')
        return f"{prefix}-{date_part}-{sequence:05d}"

    @staticmethod
    def calculate_due_date(invoice_date: datetime, payment_terms: int = 30) -> datetime:
        """
        Calculate invoice due date.

        Args:
            invoice_date: Invoice creation date
            payment_terms: Payment terms in days

        Returns:
            Due date
        """
        return invoice_date + timedelta(days=payment_terms)

    @staticmethod
    def validate_invoice(invoice: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate invoice data.

        Args:
            invoice: Invoice dictionary

        Returns:
            Validation results
        """
        errors = []
        warnings = []

        required_fields = ['invoice_number', 'customer', 'items', 'total']
        for field in required_fields:
            if field not in invoice:
                errors.append(f"Missing required field: {field}")

        if 'items' in invoice:
            if not invoice['items']:
                errors.append("Invoice has no items")

            for i, item in enumerate(invoice['items']):
                if 'quantity' not in item or item['quantity'] <= 0:
                    errors.append(f"Item {i}: Invalid quantity")
                if 'unit_price' not in item or item['unit_price'] < 0:
                    errors.append(f"Item {i}: Invalid unit price")

        if 'total' in invoice and invoice['total'] <= 0:
            errors.append("Invalid total amount")

        if 'due_date' in invoice and 'invoice_date' in invoice:
            if invoice['due_date'] < invoice['invoice_date']:
                warnings.append("Due date is before invoice date")

        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }

    @staticmethod
    def apply_payment(
        invoice_total: float,
        payments: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Apply payments to invoice.

        Args:
            invoice_total: Total invoice amount
            payments: List of payment dicts with 'amount', 'date'

        Returns:
            Payment status
        """
        total_paid = sum(p['amount'] for p in payments)
        balance = invoice_total - total_paid

        status = 'paid' if balance <= 0 else 'partial' if total_paid > 0 else 'unpaid'

        return {
            'invoice_total': invoice_total,
            'total_paid': total_paid,
            'balance': max(0, balance),
            'overpayment': abs(min(0, balance)),
            'status': status
        }

    @staticmethod
    def calculate_late_fee(
        balance: float,
        due_date: datetime,
        current_date: datetime,
        late_fee_rate: float = 0.05
    ) -> Dict[str, Any]:
        """
        Calculate late payment fees.

        Args:
            balance: Outstanding balance
            due_date: Payment due date
            current_date: Current date
            late_fee_rate: Late fee rate per month

        Returns:
            Late fee calculation
        """
        if current_date <= due_date:
            return {
                'late_fee': 0,
                'days_overdue': 0,
                'is_overdue': False
            }

        days_overdue = (current_date - due_date).days
        months_overdue = days_overdue / 30
        late_fee = balance * late_fee_rate * months_overdue

        return {
            'late_fee': round(late_fee, 2),
            'days_overdue': days_overdue,
            'months_overdue': round(months_overdue, 2),
            'is_overdue': True
        }
