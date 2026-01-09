"""
CSV Parsing Skills

Provides CSV parsing and manipulation utilities.
"""

from typing import List, Dict, Any, Optional
import csv
from io import StringIO


class CSVParser:
    """Handles CSV parsing and generation."""

    @staticmethod
    def parse(
        csv_string: str,
        has_header: bool = True,
        delimiter: str = ',',
        quote_char: str = '"'
    ) -> List[Dict[str, str]]:
        """
        Parse CSV string into list of dictionaries.

        Args:
            csv_string: CSV data as string
            has_header: First row contains headers
            delimiter: Field delimiter
            quote_char: Quote character

        Returns:
            List of row dictionaries
        """
        file = StringIO(csv_string)
        reader = csv.reader(file, delimiter=delimiter, quotechar=quote_char)

        rows = list(reader)
        if not rows:
            return []

        if has_header:
            headers = rows[0]
            data = rows[1:]
            return [dict(zip(headers, row)) for row in data]
        else:
            return [{'col_' + str(i): val for i, val in enumerate(row)} for row in rows]

    @staticmethod
    def to_csv(
        data: List[Dict[str, Any]],
        columns: Optional[List[str]] = None,
        include_header: bool = True,
        delimiter: str = ','
    ) -> str:
        """
        Convert list of dictionaries to CSV string.

        Args:
            data: List of row dictionaries
            columns: Columns to include (None = all)
            include_header: Include header row
            delimiter: Field delimiter

        Returns:
            CSV string
        """
        if not data:
            return ''

        if columns is None:
            columns = list(data[0].keys())

        output = StringIO()
        writer = csv.writer(output, delimiter=delimiter)

        if include_header:
            writer.writerow(columns)

        for row in data:
            writer.writerow([row.get(col, '') for col in columns])

        return output.getvalue()

    @staticmethod
    def filter_rows(
        data: List[Dict[str, Any]],
        condition: callable
    ) -> List[Dict[str, Any]]:
        """
        Filter CSV rows by condition.

        Args:
            data: List of row dictionaries
            condition: Function that returns True for rows to keep

        Returns:
            Filtered rows
        """
        return [row for row in data if condition(row)]

    @staticmethod
    def sort_rows(
        data: List[Dict[str, Any]],
        key: str,
        reverse: bool = False
    ) -> List[Dict[str, Any]]:
        """
        Sort CSV rows by column.

        Args:
            data: List of row dictionaries
            key: Column name to sort by
            reverse: Sort in descending order

        Returns:
            Sorted rows
        """
        return sorted(data, key=lambda x: x.get(key, ''), reverse=reverse)

    @staticmethod
    def group_by(
        data: List[Dict[str, Any]],
        key: str
    ) -> Dict[Any, List[Dict[str, Any]]]:
        """
        Group rows by column value.

        Args:
            data: List of row dictionaries
            key: Column name to group by

        Returns:
            Dictionary mapping values to row lists
        """
        groups = {}
        for row in data:
            group_value = row.get(key)
            if group_value not in groups:
                groups[group_value] = []
            groups[group_value].append(row)
        return groups

    @staticmethod
    def aggregate(
        data: List[Dict[str, Any]],
        group_by: str,
        aggregations: Dict[str, str]
    ) -> List[Dict[str, Any]]:
        """
        Aggregate data by group.

        Args:
            data: List of row dictionaries
            group_by: Column to group by
            aggregations: Dict mapping columns to aggregation functions
                         ('sum', 'avg', 'count', 'min', 'max')

        Returns:
            Aggregated results
        """
        groups = CSVParser.group_by(data, group_by)
        results = []

        for group_value, rows in groups.items():
            result = {group_by: group_value}

            for col, func in aggregations.items():
                values = [float(row.get(col, 0)) for row in rows if row.get(col)]

                if func == 'sum':
                    result[col] = sum(values)
                elif func == 'avg':
                    result[col] = sum(values) / len(values) if values else 0
                elif func == 'count':
                    result[col] = len(values)
                elif func == 'min':
                    result[col] = min(values) if values else None
                elif func == 'max':
                    result[col] = max(values) if values else None

            results.append(result)

        return results

    @staticmethod
    def pivot(
        data: List[Dict[str, Any]],
        index: str,
        columns: str,
        values: str,
        aggfunc: str = 'sum'
    ) -> Dict[str, Dict[str, Any]]:
        """
        Create pivot table.

        Args:
            data: List of row dictionaries
            index: Column to use as row index
            columns: Column to use as column names
            values: Column to aggregate
            aggfunc: Aggregation function ('sum', 'avg', 'count')

        Returns:
            Pivot table as nested dictionary
        """
        pivot_table = {}

        for row in data:
            row_key = row.get(index)
            col_key = row.get(columns)
            value = float(row.get(values, 0))

            if row_key not in pivot_table:
                pivot_table[row_key] = {}

            if col_key not in pivot_table[row_key]:
                pivot_table[row_key][col_key] = []

            pivot_table[row_key][col_key].append(value)

        # Apply aggregation
        for row_key in pivot_table:
            for col_key in pivot_table[row_key]:
                values = pivot_table[row_key][col_key]

                if aggfunc == 'sum':
                    pivot_table[row_key][col_key] = sum(values)
                elif aggfunc == 'avg':
                    pivot_table[row_key][col_key] = sum(values) / len(values)
                elif aggfunc == 'count':
                    pivot_table[row_key][col_key] = len(values)

        return pivot_table

    @staticmethod
    def merge(
        left: List[Dict[str, Any]],
        right: List[Dict[str, Any]],
        on: str,
        how: str = 'inner'
    ) -> List[Dict[str, Any]]:
        """
        Merge two CSV datasets.

        Args:
            left: Left dataset
            right: Right dataset
            on: Column to join on
            how: Join type ('inner', 'left', 'right')

        Returns:
            Merged dataset
        """
        result = []

        # Create index for right dataset
        right_index = {}
        for row in right:
            key = row.get(on)
            if key not in right_index:
                right_index[key] = []
            right_index[key].append(row)

        # Perform join
        for left_row in left:
            key = left_row.get(on)
            matching_right = right_index.get(key, [])

            if matching_right:
                for right_row in matching_right:
                    merged = {**left_row, **right_row}
                    result.append(merged)
            elif how in ['left']:
                result.append(left_row)

        return result
