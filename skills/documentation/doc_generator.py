"""
Documentation Generator Skills

Provides documentation generation utilities.
"""

from typing import Dict, List, Any, Optional
import re


class DocGenerator:
    """Generates documentation from code."""

    @staticmethod
    def generate_function_doc(
        function_name: str,
        params: List[Dict[str, str]],
        return_type: str,
        description: str = ""
    ) -> str:
        """
        Generate function documentation in Google style.

        Args:
            function_name: Name of the function
            params: List of parameter dicts with 'name', 'type', 'description'
            return_type: Return type
            description: Function description

        Returns:
            Formatted docstring
        """
        doc = f'"""\n{description or f"Function {function_name}."}\n\n'

        if params:
            doc += "Args:\n"
            for param in params:
                doc += f"    {param['name']} ({param.get('type', 'Any')}): {param.get('description', '')}\n"
            doc += "\n"

        if return_type and return_type != 'None':
            doc += f"Returns:\n    {return_type}\n"

        doc += '"""'
        return doc

    @staticmethod
    def generate_class_doc(
        class_name: str,
        description: str,
        methods: List[str],
        attributes: List[Dict[str, str]] = None
    ) -> str:
        """
        Generate class documentation.

        Args:
            class_name: Name of the class
            description: Class description
            methods: List of method names
            attributes: List of attribute dicts with 'name', 'type', 'description'

        Returns:
            Formatted class docstring
        """
        doc = f'"""\n{description}\n\n'

        if attributes:
            doc += "Attributes:\n"
            for attr in attributes:
                doc += f"    {attr['name']} ({attr.get('type', 'Any')}): {attr.get('description', '')}\n"
            doc += "\n"

        if methods:
            doc += "Methods:\n"
            for method in methods:
                doc += f"    {method}()\n"

        doc += '"""'
        return doc

    @staticmethod
    def generate_markdown_table(
        headers: List[str],
        rows: List[List[str]],
        alignment: Optional[List[str]] = None
    ) -> str:
        """
        Generate markdown table.

        Args:
            headers: Table headers
            rows: Table rows
            alignment: Column alignments ('left', 'center', 'right')

        Returns:
            Markdown table string
        """
        if not alignment:
            alignment = ['left'] * len(headers)

        # Header row
        table = '| ' + ' | '.join(headers) + ' |\n'

        # Separator row
        separators = []
        for align in alignment:
            if align == 'center':
                separators.append(':---:')
            elif align == 'right':
                separators.append('---:')
            else:
                separators.append('---')
        table += '| ' + ' | '.join(separators) + ' |\n'

        # Data rows
        for row in rows:
            table += '| ' + ' | '.join(str(cell) for cell in row) + ' |\n'

        return table

    @staticmethod
    def generate_api_reference(
        endpoints: List[Dict[str, Any]]
    ) -> str:
        """
        Generate API reference documentation.

        Args:
            endpoints: List of endpoint dictionaries

        Returns:
            Markdown API documentation
        """
        doc = "# API Reference\n\n"

        for endpoint in endpoints:
            method = endpoint.get('method', 'GET')
            path = endpoint.get('path', '')
            description = endpoint.get('description', '')

            doc += f"## {method} {path}\n\n"
            doc += f"{description}\n\n"

            if 'parameters' in endpoint:
                doc += "### Parameters\n\n"
                doc += "| Name | Type | Required | Description |\n"
                doc += "| --- | --- | --- | --- |\n"
                for param in endpoint['parameters']:
                    doc += f"| {param['name']} | {param.get('type', 'string')} | "
                    doc += f"{param.get('required', False)} | {param.get('description', '')} |\n"
                doc += "\n"

            if 'response' in endpoint:
                doc += "### Response\n\n"
                doc += f"```json\n{endpoint['response']}\n```\n\n"

        return doc

    @staticmethod
    def generate_changelog_entry(
        version: str,
        date: str,
        changes: Dict[str, List[str]]
    ) -> str:
        """
        Generate changelog entry.

        Args:
            version: Version number
            date: Release date
            changes: Dictionary mapping change types to lists of changes

        Returns:
            Changelog entry in markdown
        """
        entry = f"## [{version}] - {date}\n\n"

        change_types = {
            'added': 'Added',
            'changed': 'Changed',
            'deprecated': 'Deprecated',
            'removed': 'Removed',
            'fixed': 'Fixed',
            'security': 'Security'
        }

        for change_type, title in change_types.items():
            if change_type in changes and changes[change_type]:
                entry += f"### {title}\n"
                for change in changes[change_type]:
                    entry += f"- {change}\n"
                entry += "\n"

        return entry

    @staticmethod
    def generate_readme_template(
        project_name: str,
        description: str,
        features: List[str],
        installation: str,
        usage: str
    ) -> str:
        """
        Generate README template.

        Args:
            project_name: Project name
            description: Project description
            features: List of features
            installation: Installation instructions
            usage: Usage instructions

        Returns:
            README markdown
        """
        readme = f"# {project_name}\n\n"
        readme += f"{description}\n\n"

        readme += "## Features\n\n"
        for feature in features:
            readme += f"- {feature}\n"
        readme += "\n"

        readme += "## Installation\n\n"
        readme += f"{installation}\n\n"

        readme += "## Usage\n\n"
        readme += f"{usage}\n\n"

        readme += "## Contributing\n\n"
        readme += "Contributions are welcome! Please feel free to submit a Pull Request.\n\n"

        readme += "## License\n\n"
        readme += "This project is licensed under the MIT License.\n"

        return readme

    @staticmethod
    def extract_todos_from_code(code: str) -> List[Dict[str, Any]]:
        """
        Extract TODO comments from code.

        Args:
            code: Source code

        Returns:
            List of TODO items with line numbers
        """
        todos = []
        lines = code.split('\n')

        for i, line in enumerate(lines, 1):
            if 'TODO' in line or 'FIXME' in line or 'HACK' in line:
                # Extract the comment
                comment = line.strip()
                if '#' in comment:
                    comment = comment[comment.index('#')+1:].strip()
                elif '//' in comment:
                    comment = comment[comment.index('//')+2:].strip()

                todos.append({
                    'line': i,
                    'type': 'TODO' if 'TODO' in line else 'FIXME' if 'FIXME' in line else 'HACK',
                    'text': comment
                })

        return todos
