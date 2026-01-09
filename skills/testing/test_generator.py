"""
Test Generator Skills

Provides test generation and mock data creation utilities.
"""

from typing import Any, Dict, List, Optional
import random
import string


class TestGenerator:
    """Generates tests and mock data."""

    @staticmethod
    def generate_unit_test_template(function_name: str, params: List[str]) -> str:
        """
        Generate unit test template for a function.

        Args:
            function_name: Name of function to test
            params: List of parameter names

        Returns:
            Test template code
        """
        param_str = ', '.join(params)
        template = f"""
def test_{function_name}_success():
    # Arrange
    {', '.join(f'{p} = None  # TODO: set test value' for p in params)}

    # Act
    result = {function_name}({param_str})

    # Assert
    assert result is not None  # TODO: add specific assertion


def test_{function_name}_edge_cases():
    # TODO: Test edge cases
    pass


def test_{function_name}_error_handling():
    # TODO: Test error conditions
    pass
"""
        return template.strip()

    @staticmethod
    def generate_mock_data(data_type: str, count: int = 1) -> Any:
        """
        Generate mock data of specified type.

        Args:
            data_type: Type of data ('email', 'name', 'phone', 'number', 'text')
            count: Number of items to generate

        Returns:
            Mock data
        """
        generators = {
            'email': lambda: f"user{random.randint(1000, 9999)}@example.com",
            'name': lambda: random.choice([
                'John Smith', 'Jane Doe', 'Bob Johnson', 'Alice Williams',
                'Charlie Brown', 'Emma Davis', 'Oliver Wilson', 'Sophia Taylor'
            ]),
            'phone': lambda: f"+1{random.randint(2000000000, 9999999999)}",
            'number': lambda: random.randint(1, 1000),
            'text': lambda: ' '.join(random.choices([
                'lorem', 'ipsum', 'dolor', 'sit', 'amet', 'consectetur',
                'adipiscing', 'elit', 'sed', 'do', 'eiusmod', 'tempor'
            ], k=10)),
            'boolean': lambda: random.choice([True, False]),
            'date': lambda: f"2024-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
            'url': lambda: f"https://example{random.randint(1, 100)}.com/path",
            'uuid': lambda: f"{random.randint(10000000, 99999999)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}-{random.randint(1000, 9999)}-{random.randint(100000000000, 999999999999)}"
        }

        generator = generators.get(data_type)
        if not generator:
            raise ValueError(f"Unknown data type: {data_type}")

        return [generator() for _ in range(count)] if count > 1 else generator()

    @staticmethod
    def generate_random_string(length: int = 10, charset: str = 'alphanumeric') -> str:
        """
        Generate random string.

        Args:
            length: String length
            charset: Character set ('alphanumeric', 'alpha', 'numeric', 'hex')

        Returns:
            Random string
        """
        charsets = {
            'alphanumeric': string.ascii_letters + string.digits,
            'alpha': string.ascii_letters,
            'numeric': string.digits,
            'hex': '0123456789abcdef'
        }

        chars = charsets.get(charset, string.ascii_letters + string.digits)
        return ''.join(random.choice(chars) for _ in range(length))

    @staticmethod
    def generate_test_cases(input_types: Dict[str, str], edge_cases: bool = True) -> List[Dict]:
        """
        Generate test cases for given input types.

        Args:
            input_types: Dictionary mapping parameter names to types
            edge_cases: Include edge cases

        Returns:
            List of test case dictionaries
        """
        test_cases = []

        # Normal cases
        normal_case = {}
        for param, ptype in input_types.items():
            if ptype == 'string':
                normal_case[param] = 'test_value'
            elif ptype == 'int':
                normal_case[param] = 42
            elif ptype == 'float':
                normal_case[param] = 3.14
            elif ptype == 'bool':
                normal_case[param] = True
            elif ptype == 'list':
                normal_case[param] = [1, 2, 3]
            elif ptype == 'dict':
                normal_case[param] = {'key': 'value'}

        test_cases.append({'description': 'Normal case', 'input': normal_case})

        if edge_cases:
            # Edge cases
            for param, ptype in input_types.items():
                edge_case = normal_case.copy()

                if ptype == 'string':
                    edge_case[param] = ''
                    test_cases.append({'description': f'Empty {param}', 'input': edge_case.copy()})
                elif ptype == 'int':
                    edge_case[param] = 0
                    test_cases.append({'description': f'Zero {param}', 'input': edge_case.copy()})
                    edge_case[param] = -1
                    test_cases.append({'description': f'Negative {param}', 'input': edge_case.copy()})
                elif ptype == 'list':
                    edge_case[param] = []
                    test_cases.append({'description': f'Empty {param}', 'input': edge_case.copy()})

        return test_cases

    @staticmethod
    def calculate_code_coverage_estimate(
        total_lines: int,
        tested_functions: int,
        total_functions: int
    ) -> Dict[str, float]:
        """
        Estimate code coverage metrics.

        Args:
            total_lines: Total lines of code
            tested_functions: Number of tested functions
            total_functions: Total number of functions

        Returns:
            Coverage estimates
        """
        function_coverage = (tested_functions / total_functions * 100) if total_functions > 0 else 0

        # Rough estimate: assume each function is ~10 lines
        estimated_tested_lines = tested_functions * 10
        line_coverage = min(100, (estimated_tested_lines / total_lines * 100)) if total_lines > 0 else 0

        return {
            'function_coverage': function_coverage,
            'estimated_line_coverage': line_coverage,
            'tested_functions': tested_functions,
            'total_functions': total_functions
        }

    @staticmethod
    def generate_performance_benchmark(
        function_name: str,
        iterations: int = 1000
    ) -> str:
        """
        Generate performance benchmark template.

        Args:
            function_name: Function to benchmark
            iterations: Number of iterations

        Returns:
            Benchmark code template
        """
        return f"""
import time

def benchmark_{function_name}():
    iterations = {iterations}

    start_time = time.time()
    for _ in range(iterations):
        {function_name}()  # TODO: add parameters
    end_time = time.time()

    total_time = end_time - start_time
    avg_time = total_time / iterations

    print(f"Total time: {{total_time:.4f}}s")
    print(f"Average time per call: {{avg_time:.6f}}s")
    print(f"Calls per second: {{1/avg_time:.2f}}")

if __name__ == '__main__':
    benchmark_{function_name}()
"""
