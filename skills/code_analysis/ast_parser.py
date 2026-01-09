"""
AST Parser Skills

Provides abstract syntax tree parsing and code analysis capabilities.
"""

import ast
from typing import Dict, List, Any, Set


class ASTParser:
    """Parses and analyzes Python code using AST."""

    @staticmethod
    def parse_code(code: str) -> ast.AST:
        """
        Parse Python code into AST.

        Args:
            code: Python source code

        Returns:
            AST root node
        """
        return ast.parse(code)

    @staticmethod
    def extract_functions(code: str) -> List[Dict[str, Any]]:
        """
        Extract all function definitions from code.

        Args:
            code: Python source code

        Returns:
            List of function information dictionaries
        """
        tree = ast.parse(code)
        functions = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                functions.append({
                    'name': node.name,
                    'args': [arg.arg for arg in node.args.args],
                    'lineno': node.lineno,
                    'decorators': [d.id if isinstance(d, ast.Name) else str(d) for d in node.decorator_list],
                    'is_async': isinstance(node, ast.AsyncFunctionDef)
                })

        return functions

    @staticmethod
    def extract_classes(code: str) -> List[Dict[str, Any]]:
        """
        Extract all class definitions from code.

        Args:
            code: Python source code

        Returns:
            List of class information dictionaries
        """
        tree = ast.parse(code)
        classes = []

        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                bases = [b.id if isinstance(b, ast.Name) else str(b) for b in node.bases]

                classes.append({
                    'name': node.name,
                    'bases': bases,
                    'methods': methods,
                    'lineno': node.lineno
                })

        return classes

    @staticmethod
    def extract_imports(code: str) -> Dict[str, List[str]]:
        """
        Extract all imports from code.

        Args:
            code: Python source code

        Returns:
            Dictionary with 'imports' and 'from_imports'
        """
        tree = ast.parse(code)
        imports = []
        from_imports = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append(alias.name)
            elif isinstance(node, ast.ImportFrom):
                module = node.module or ''
                for alias in node.names:
                    from_imports.append(f"{module}.{alias.name}")

        return {
            'imports': imports,
            'from_imports': from_imports
        }

    @staticmethod
    def count_complexity(code: str) -> int:
        """
        Calculate cyclomatic complexity of code.

        Args:
            code: Python source code

        Returns:
            Complexity score
        """
        tree = ast.parse(code)
        complexity = 1  # Base complexity

        for node in ast.walk(tree):
            if isinstance(node, (ast.If, ast.While, ast.For, ast.ExceptHandler)):
                complexity += 1
            elif isinstance(node, ast.BoolOp):
                complexity += len(node.values) - 1

        return complexity

    @staticmethod
    def find_unused_variables(code: str) -> List[str]:
        """
        Find potentially unused variables (simple heuristic).

        Args:
            code: Python source code

        Returns:
            List of potentially unused variable names
        """
        tree = ast.parse(code)
        assigned = set()
        used = set()

        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name):
                        assigned.add(target.id)
            elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
                used.add(node.id)

        return list(assigned - used)

    @staticmethod
    def extract_docstrings(code: str) -> Dict[str, str]:
        """
        Extract all docstrings from code.

        Args:
            code: Python source code

        Returns:
            Dictionary mapping names to docstrings
        """
        tree = ast.parse(code)
        docstrings = {}

        module_docstring = ast.get_docstring(tree)
        if module_docstring:
            docstrings['__module__'] = module_docstring

        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                docstring = ast.get_docstring(node)
                if docstring:
                    docstrings[node.name] = docstring

        return docstrings
