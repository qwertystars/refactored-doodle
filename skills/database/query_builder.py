"""
Query Builder Skills

Provides SQL query building utilities.
"""

from typing import List, Dict, Any, Optional


class QueryBuilder:
    """Builds SQL queries programmatically."""

    def __init__(self, table: str):
        """
        Initialize query builder for a table.

        Args:
            table: Table name
        """
        self.table = table
        self.query_type = None
        self.select_fields = ['*']
        self.where_conditions = []
        self.order_by_fields = []
        self.limit_value = None
        self.offset_value = None
        self.join_clauses = []
        self.group_by_fields = []
        self.having_conditions = []
        self.insert_data = {}
        self.update_data = {}

    def select(self, *fields: str) -> 'QueryBuilder':
        """
        Add SELECT clause.

        Args:
            *fields: Fields to select

        Returns:
            Self for chaining
        """
        self.query_type = 'SELECT'
        self.select_fields = list(fields) if fields else ['*']
        return self

    def where(self, condition: str, value: Any = None) -> 'QueryBuilder':
        """
        Add WHERE condition.

        Args:
            condition: Condition string or field name
            value: Value for equality (if condition is field name)

        Returns:
            Self for chaining
        """
        if value is not None:
            self.where_conditions.append(f"{condition} = {self._format_value(value)}")
        else:
            self.where_conditions.append(condition)
        return self

    def where_in(self, field: str, values: List[Any]) -> 'QueryBuilder':
        """
        Add WHERE IN condition.

        Args:
            field: Field name
            values: List of values

        Returns:
            Self for chaining
        """
        formatted_values = ', '.join(self._format_value(v) for v in values)
        self.where_conditions.append(f"{field} IN ({formatted_values})")
        return self

    def order_by(self, field: str, direction: str = 'ASC') -> 'QueryBuilder':
        """
        Add ORDER BY clause.

        Args:
            field: Field to order by
            direction: Sort direction ('ASC' or 'DESC')

        Returns:
            Self for chaining
        """
        self.order_by_fields.append(f"{field} {direction}")
        return self

    def limit(self, limit: int) -> 'QueryBuilder':
        """
        Add LIMIT clause.

        Args:
            limit: Number of rows to limit

        Returns:
            Self for chaining
        """
        self.limit_value = limit
        return self

    def offset(self, offset: int) -> 'QueryBuilder':
        """
        Add OFFSET clause.

        Args:
            offset: Number of rows to skip

        Returns:
            Self for chaining
        """
        self.offset_value = offset
        return self

    def join(self, table: str, condition: str, join_type: str = 'INNER') -> 'QueryBuilder':
        """
        Add JOIN clause.

        Args:
            table: Table to join
            condition: Join condition
            join_type: Type of join ('INNER', 'LEFT', 'RIGHT', 'OUTER')

        Returns:
            Self for chaining
        """
        self.join_clauses.append(f"{join_type} JOIN {table} ON {condition}")
        return self

    def group_by(self, *fields: str) -> 'QueryBuilder':
        """
        Add GROUP BY clause.

        Args:
            *fields: Fields to group by

        Returns:
            Self for chaining
        """
        self.group_by_fields.extend(fields)
        return self

    def having(self, condition: str) -> 'QueryBuilder':
        """
        Add HAVING clause.

        Args:
            condition: Having condition

        Returns:
            Self for chaining
        """
        self.having_conditions.append(condition)
        return self

    def insert(self, data: Dict[str, Any]) -> 'QueryBuilder':
        """
        Build INSERT query.

        Args:
            data: Dictionary of field: value pairs

        Returns:
            Self for chaining
        """
        self.query_type = 'INSERT'
        self.insert_data = data
        return self

    def update(self, data: Dict[str, Any]) -> 'QueryBuilder':
        """
        Build UPDATE query.

        Args:
            data: Dictionary of field: value pairs

        Returns:
            Self for chaining
        """
        self.query_type = 'UPDATE'
        self.update_data = data
        return self

    def delete(self) -> 'QueryBuilder':
        """
        Build DELETE query.

        Returns:
            Self for chaining
        """
        self.query_type = 'DELETE'
        return self

    def build(self) -> str:
        """
        Build the SQL query.

        Returns:
            SQL query string
        """
        if self.query_type == 'SELECT':
            return self._build_select()
        elif self.query_type == 'INSERT':
            return self._build_insert()
        elif self.query_type == 'UPDATE':
            return self._build_update()
        elif self.query_type == 'DELETE':
            return self._build_delete()
        else:
            raise ValueError("No query type specified")

    def _build_select(self) -> str:
        """Build SELECT query."""
        query = f"SELECT {', '.join(self.select_fields)} FROM {self.table}"

        if self.join_clauses:
            query += ' ' + ' '.join(self.join_clauses)

        if self.where_conditions:
            query += ' WHERE ' + ' AND '.join(self.where_conditions)

        if self.group_by_fields:
            query += ' GROUP BY ' + ', '.join(self.group_by_fields)

        if self.having_conditions:
            query += ' HAVING ' + ' AND '.join(self.having_conditions)

        if self.order_by_fields:
            query += ' ORDER BY ' + ', '.join(self.order_by_fields)

        if self.limit_value:
            query += f' LIMIT {self.limit_value}'

        if self.offset_value:
            query += f' OFFSET {self.offset_value}'

        return query

    def _build_insert(self) -> str:
        """Build INSERT query."""
        fields = ', '.join(self.insert_data.keys())
        values = ', '.join(self._format_value(v) for v in self.insert_data.values())
        return f"INSERT INTO {self.table} ({fields}) VALUES ({values})"

    def _build_update(self) -> str:
        """Build UPDATE query."""
        set_clause = ', '.join(
            f"{k} = {self._format_value(v)}" for k, v in self.update_data.items()
        )
        query = f"UPDATE {self.table} SET {set_clause}"

        if self.where_conditions:
            query += ' WHERE ' + ' AND '.join(self.where_conditions)

        return query

    def _build_delete(self) -> str:
        """Build DELETE query."""
        query = f"DELETE FROM {self.table}"

        if self.where_conditions:
            query += ' WHERE ' + ' AND '.join(self.where_conditions)

        return query

    @staticmethod
    def _format_value(value: Any) -> str:
        """Format value for SQL."""
        if value is None:
            return 'NULL'
        elif isinstance(value, str):
            return f"'{value}'"
        elif isinstance(value, bool):
            return 'TRUE' if value else 'FALSE'
        else:
            return str(value)
