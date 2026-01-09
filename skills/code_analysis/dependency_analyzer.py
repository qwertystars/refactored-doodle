"""
Dependency Analyzer Skills

Provides code dependency analysis and graph generation.
"""

from typing import Dict, List, Set, Tuple
import re


class DependencyAnalyzer:
    """Analyzes code dependencies."""

    @staticmethod
    def build_import_graph(files: Dict[str, str]) -> Dict[str, List[str]]:
        """
        Build import dependency graph from multiple files.

        Args:
            files: Dictionary mapping file paths to their content

        Returns:
            Adjacency list representation of dependency graph
        """
        graph = {file: [] for file in files}

        for file_path, content in files.items():
            imports = DependencyAnalyzer.extract_imports(content)

            for imp in imports:
                # Try to match import to known files
                for other_file in files:
                    if imp in other_file or other_file.endswith(f"{imp}.py"):
                        graph[file_path].append(other_file)

        return graph

    @staticmethod
    def extract_imports(code: str) -> List[str]:
        """
        Extract import statements from code.

        Args:
            code: Source code

        Returns:
            List of imported module names
        """
        imports = []

        # Match 'import x' patterns
        import_pattern = r'^import\s+([\w\.]+)'
        # Match 'from x import y' patterns
        from_pattern = r'^from\s+([\w\.]+)\s+import'

        for line in code.split('\n'):
            line = line.strip()

            import_match = re.match(import_pattern, line)
            if import_match:
                imports.append(import_match.group(1))

            from_match = re.match(from_pattern, line)
            if from_match:
                imports.append(from_match.group(1))

        return imports

    @staticmethod
    def find_circular_dependencies(graph: Dict[str, List[str]]) -> List[List[str]]:
        """
        Find circular dependencies in dependency graph.

        Args:
            graph: Dependency graph (adjacency list)

        Returns:
            List of circular dependency chains
        """
        def dfs(node: str, path: List[str], visited: Set[str]) -> List[List[str]]:
            if node in path:
                # Found a cycle
                cycle_start = path.index(node)
                return [path[cycle_start:] + [node]]

            if node in visited:
                return []

            visited.add(node)
            path.append(node)

            cycles = []
            for neighbor in graph.get(node, []):
                cycles.extend(dfs(neighbor, path.copy(), visited))

            return cycles

        all_cycles = []
        visited = set()

        for node in graph:
            cycles = dfs(node, [], visited.copy())
            all_cycles.extend(cycles)

        # Remove duplicate cycles
        unique_cycles = []
        seen = set()
        for cycle in all_cycles:
            cycle_key = tuple(sorted(cycle))
            if cycle_key not in seen:
                seen.add(cycle_key)
                unique_cycles.append(cycle)

        return unique_cycles

    @staticmethod
    def topological_sort(graph: Dict[str, List[str]]) -> List[str]:
        """
        Perform topological sort on dependency graph.

        Args:
            graph: Dependency graph (adjacency list)

        Returns:
            Topologically sorted list of nodes
        """
        in_degree = {node: 0 for node in graph}

        for node in graph:
            for neighbor in graph[node]:
                if neighbor in in_degree:
                    in_degree[neighbor] += 1

        queue = [node for node in in_degree if in_degree[node] == 0]
        result = []

        while queue:
            node = queue.pop(0)
            result.append(node)

            for neighbor in graph.get(node, []):
                if neighbor in in_degree:
                    in_degree[neighbor] -= 1
                    if in_degree[neighbor] == 0:
                        queue.append(neighbor)

        return result if len(result) == len(graph) else []

    @staticmethod
    def calculate_module_metrics(graph: Dict[str, List[str]]) -> Dict[str, Dict[str, int]]:
        """
        Calculate metrics for each module in dependency graph.

        Args:
            graph: Dependency graph

        Returns:
            Dictionary mapping modules to their metrics
        """
        metrics = {}

        for module in graph:
            # Outgoing dependencies (efferent coupling)
            outgoing = len(graph[module])

            # Incoming dependencies (afferent coupling)
            incoming = sum(1 for deps in graph.values() if module in deps)

            # Instability (I = Ce / (Ce + Ca))
            total = outgoing + incoming
            instability = outgoing / total if total > 0 else 0

            metrics[module] = {
                'efferent_coupling': outgoing,
                'afferent_coupling': incoming,
                'instability': instability,
                'total_dependencies': total
            }

        return metrics

    @staticmethod
    def find_leaf_nodes(graph: Dict[str, List[str]]) -> List[str]:
        """
        Find leaf nodes (modules with no dependencies).

        Args:
            graph: Dependency graph

        Returns:
            List of leaf node names
        """
        return [node for node, deps in graph.items() if not deps]

    @staticmethod
    def find_root_nodes(graph: Dict[str, List[str]]) -> List[str]:
        """
        Find root nodes (modules not depended upon).

        Args:
            graph: Dependency graph

        Returns:
            List of root node names
        """
        all_deps = set()
        for deps in graph.values():
            all_deps.update(deps)

        return [node for node in graph if node not in all_deps]
