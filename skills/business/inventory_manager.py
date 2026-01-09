"""
Business Logic - Inventory Management

Provides inventory tracking and management utilities.
"""

from typing import Dict, List, Optional, Any
from datetime import datetime


class InventoryManager:
    """Manages inventory operations."""

    def __init__(self):
        """Initialize inventory manager."""
        self.inventory: Dict[str, Dict] = {}
        self.transactions: List[Dict] = []

    def add_item(
        self,
        sku: str,
        name: str,
        quantity: int,
        unit_cost: float,
        reorder_point: int = 0
    ) -> None:
        """
        Add item to inventory.

        Args:
            sku: Stock keeping unit
            name: Item name
            quantity: Initial quantity
            unit_cost: Cost per unit
            reorder_point: Reorder threshold
        """
        self.inventory[sku] = {
            'name': name,
            'quantity': quantity,
            'unit_cost': unit_cost,
            'reorder_point': reorder_point,
            'last_updated': datetime.now()
        }

    def update_quantity(self, sku: str, quantity_change: int, reason: str = '') -> bool:
        """
        Update item quantity.

        Args:
            sku: Stock keeping unit
            quantity_change: Change in quantity (positive or negative)
            reason: Reason for change

        Returns:
            True if successful
        """
        if sku not in self.inventory:
            return False

        new_quantity = self.inventory[sku]['quantity'] + quantity_change

        if new_quantity < 0:
            return False

        self.inventory[sku]['quantity'] = new_quantity
        self.inventory[sku]['last_updated'] = datetime.now()

        self.transactions.append({
            'sku': sku,
            'quantity_change': quantity_change,
            'reason': reason,
            'timestamp': datetime.now(),
            'new_quantity': new_quantity
        })

        return True

    def get_item(self, sku: str) -> Optional[Dict]:
        """Get item details."""
        return self.inventory.get(sku)

    def check_stock_level(self, sku: str) -> Dict[str, Any]:
        """
        Check stock level status.

        Args:
            sku: Stock keeping unit

        Returns:
            Stock level information
        """
        if sku not in self.inventory:
            return {'error': 'Item not found'}

        item = self.inventory[sku]
        quantity = item['quantity']
        reorder_point = item['reorder_point']

        status = 'out_of_stock' if quantity == 0 else \
                 'low_stock' if quantity <= reorder_point else \
                 'in_stock'

        return {
            'sku': sku,
            'quantity': quantity,
            'reorder_point': reorder_point,
            'status': status,
            'needs_reorder': quantity <= reorder_point
        }

    def get_low_stock_items(self) -> List[Dict]:
        """
        Get all items with low stock.

        Returns:
            List of low stock items
        """
        low_stock = []

        for sku, item in self.inventory.items():
            if item['quantity'] <= item['reorder_point']:
                low_stock.append({
                    'sku': sku,
                    'name': item['name'],
                    'quantity': item['quantity'],
                    'reorder_point': item['reorder_point']
                })

        return low_stock

    def calculate_inventory_value(self) -> Dict[str, float]:
        """
        Calculate total inventory value.

        Returns:
            Inventory value metrics
        """
        total_value = 0
        total_items = 0
        total_quantity = 0

        for item in self.inventory.values():
            item_value = item['quantity'] * item['unit_cost']
            total_value += item_value
            total_items += 1
            total_quantity += item['quantity']

        avg_value_per_item = total_value / total_items if total_items > 0 else 0

        return {
            'total_value': round(total_value, 2),
            'total_items': total_items,
            'total_quantity': total_quantity,
            'avg_value_per_item': round(avg_value_per_item, 2)
        }

    def get_transaction_history(
        self,
        sku: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get transaction history.

        Args:
            sku: Filter by SKU (None = all)
            limit: Maximum number of transactions

        Returns:
            List of transactions
        """
        transactions = self.transactions

        if sku:
            transactions = [t for t in transactions if t['sku'] == sku]

        return transactions[-limit:]

    def forecast_reorder(self, sku: str, daily_usage: float, lead_time_days: int) -> Dict[str, Any]:
        """
        Calculate reorder recommendations.

        Args:
            sku: Stock keeping unit
            daily_usage: Average daily usage
            lead_time_days: Supplier lead time in days

        Returns:
            Reorder recommendations
        """
        if sku not in self.inventory:
            return {'error': 'Item not found'}

        item = self.inventory[sku]
        current_quantity = item['quantity']

        # Calculate how many days current stock will last
        days_remaining = current_quantity / daily_usage if daily_usage > 0 else float('inf')

        # Recommended reorder point: usage during lead time + safety stock
        safety_stock = daily_usage * 3  # 3 days safety stock
        recommended_reorder_point = (daily_usage * lead_time_days) + safety_stock

        # Economic order quantity (simplified)
        eoq = (daily_usage * lead_time_days * 2) ** 0.5

        should_reorder = current_quantity <= recommended_reorder_point

        return {
            'sku': sku,
            'current_quantity': current_quantity,
            'days_remaining': round(days_remaining, 1),
            'recommended_reorder_point': round(recommended_reorder_point),
            'recommended_order_quantity': round(eoq),
            'should_reorder': should_reorder
        }
