"""
Advanced Mathematics Skills

Provides advanced mathematical operations and computations.
"""

from typing import List, Tuple, Optional
import math


class AdvancedMath:
    """Handles advanced mathematical operations."""

    @staticmethod
    def matrix_multiply(a: List[List[float]], b: List[List[float]]) -> List[List[float]]:
        """
        Multiply two matrices.

        Args:
            a: First matrix
            b: Second matrix

        Returns:
            Result matrix
        """
        if len(a[0]) != len(b):
            raise ValueError("Matrix dimensions incompatible for multiplication")

        result = [[0 for _ in range(len(b[0]))] for _ in range(len(a))]

        for i in range(len(a)):
            for j in range(len(b[0])):
                for k in range(len(b)):
                    result[i][j] += a[i][k] * b[k][j]

        return result

    @staticmethod
    def matrix_transpose(matrix: List[List[float]]) -> List[List[float]]:
        """Transpose a matrix."""
        return [[matrix[j][i] for j in range(len(matrix))] for i in range(len(matrix[0]))]

    @staticmethod
    def dot_product(a: List[float], b: List[float]) -> float:
        """Calculate dot product of two vectors."""
        if len(a) != len(b):
            raise ValueError("Vectors must have same length")
        return sum(x * y for x, y in zip(a, b))

    @staticmethod
    def cross_product(a: List[float], b: List[float]) -> List[float]:
        """Calculate cross product of two 3D vectors."""
        if len(a) != 3 or len(b) != 3:
            raise ValueError("Cross product requires 3D vectors")

        return [
            a[1] * b[2] - a[2] * b[1],
            a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]
        ]

    @staticmethod
    def euclidean_distance(a: List[float], b: List[float]) -> float:
        """Calculate Euclidean distance between two points."""
        if len(a) != len(b):
            raise ValueError("Points must have same dimensions")
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))

    @staticmethod
    def manhattan_distance(a: List[float], b: List[float]) -> float:
        """Calculate Manhattan distance between two points."""
        if len(a) != len(b):
            raise ValueError("Points must have same dimensions")
        return sum(abs(x - y) for x, y in zip(a, b))

    @staticmethod
    def cosine_similarity(a: List[float], b: List[float]) -> float:
        """Calculate cosine similarity between two vectors."""
        dot_prod = AdvancedMath.dot_product(a, b)
        mag_a = math.sqrt(sum(x ** 2 for x in a))
        mag_b = math.sqrt(sum(x ** 2 for x in b))

        return dot_prod / (mag_a * mag_b) if mag_a * mag_b != 0 else 0

    @staticmethod
    def fibonacci(n: int) -> int:
        """Calculate nth Fibonacci number."""
        if n <= 1:
            return n
        a, b = 0, 1
        for _ in range(2, n + 1):
            a, b = b, a + b
        return b

    @staticmethod
    def factorial(n: int) -> int:
        """Calculate factorial of n."""
        if n < 0:
            raise ValueError("Factorial not defined for negative numbers")
        if n <= 1:
            return 1
        return n * AdvancedMath.factorial(n - 1)

    @staticmethod
    def gcd(a: int, b: int) -> int:
        """Calculate greatest common divisor using Euclidean algorithm."""
        while b:
            a, b = b, a % b
        return abs(a)

    @staticmethod
    def lcm(a: int, b: int) -> int:
        """Calculate least common multiple."""
        return abs(a * b) // AdvancedMath.gcd(a, b)

    @staticmethod
    def is_prime(n: int) -> bool:
        """Check if number is prime."""
        if n < 2:
            return False
        if n == 2:
            return True
        if n % 2 == 0:
            return False

        for i in range(3, int(math.sqrt(n)) + 1, 2):
            if n % i == 0:
                return False
        return True

    @staticmethod
    def prime_factorization(n: int) -> List[int]:
        """Find prime factorization of n."""
        factors = []
        d = 2
        while d * d <= n:
            while n % d == 0:
                factors.append(d)
                n //= d
            d += 1
        if n > 1:
            factors.append(n)
        return factors

    @staticmethod
    def solve_quadratic(a: float, b: float, c: float) -> Tuple[Optional[complex], Optional[complex]]:
        """
        Solve quadratic equation ax^2 + bx + c = 0.

        Returns:
            Tuple of solutions (may be complex)
        """
        discriminant = b ** 2 - 4 * a * c

        if discriminant >= 0:
            x1 = (-b + math.sqrt(discriminant)) / (2 * a)
            x2 = (-b - math.sqrt(discriminant)) / (2 * a)
            return (x1, x2)
        else:
            real = -b / (2 * a)
            imag = math.sqrt(-discriminant) / (2 * a)
            return (complex(real, imag), complex(real, -imag))

    @staticmethod
    def derivative_numerical(f, x: float, h: float = 1e-5) -> float:
        """
        Calculate numerical derivative using central difference.

        Args:
            f: Function to differentiate
            x: Point to evaluate derivative
            h: Step size

        Returns:
            Approximate derivative
        """
        return (f(x + h) - f(x - h)) / (2 * h)

    @staticmethod
    def integrate_trapezoidal(f, a: float, b: float, n: int = 1000) -> float:
        """
        Numerical integration using trapezoidal rule.

        Args:
            f: Function to integrate
            a: Lower bound
            b: Upper bound
            n: Number of trapezoids

        Returns:
            Approximate integral
        """
        h = (b - a) / n
        result = (f(a) + f(b)) / 2
        for i in range(1, n):
            result += f(a + i * h)
        return result * h
