"""
System and DevOps - Process Management

Provides process management and system monitoring utilities.
"""

from typing import Dict, List, Optional, Any
import subprocess
import time


class ProcessManager:
    """Manages system processes."""

    @staticmethod
    def execute_command(
        command: str,
        timeout: Optional[int] = None,
        capture_output: bool = True
    ) -> Dict[str, Any]:
        """
        Execute shell command.

        Args:
            command: Command to execute
            timeout: Timeout in seconds
            capture_output: Capture stdout/stderr

        Returns:
            Execution results
        """
        try:
            if capture_output:
                result = subprocess.run(
                    command,
                    shell=True,
                    timeout=timeout,
                    capture_output=True,
                    text=True
                )
                return {
                    'success': result.returncode == 0,
                    'returncode': result.returncode,
                    'stdout': result.stdout,
                    'stderr': result.stderr
                }
            else:
                result = subprocess.run(command, shell=True, timeout=timeout)
                return {
                    'success': result.returncode == 0,
                    'returncode': result.returncode
                }
        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': 'Command timed out'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    @staticmethod
    def parse_command_output(output: str, delimiter: str = '\n') -> List[str]:
        """
        Parse command output into lines.

        Args:
            output: Command output
            delimiter: Line delimiter

        Returns:
            List of lines
        """
        return [line.strip() for line in output.split(delimiter) if line.strip()]

    @staticmethod
    def build_command(
        executable: str,
        args: List[str] = None,
        flags: Dict[str, Any] = None
    ) -> str:
        """
        Build command string from parts.

        Args:
            executable: Command executable
            args: Positional arguments
            flags: Named flags/options

        Returns:
            Command string
        """
        parts = [executable]

        if flags:
            for key, value in flags.items():
                if value is True:
                    parts.append(f"--{key}")
                elif value is not False and value is not None:
                    parts.append(f"--{key}={value}")

        if args:
            parts.extend(args)

        return ' '.join(parts)


class SystemMonitor:
    """Monitors system resources."""

    @staticmethod
    def get_disk_usage_estimate(path: str = '/') -> Dict[str, Any]:
        """
        Estimate disk usage (simplified).

        Args:
            path: Path to check

        Returns:
            Disk usage information
        """
        # This is a simplified version - real implementation would use psutil or similar
        return {
            'path': path,
            'note': 'Use psutil library for actual implementation'
        }

    @staticmethod
    def get_memory_info_estimate() -> Dict[str, str]:
        """
        Get memory information estimate.

        Returns:
            Memory info placeholder
        """
        return {
            'note': 'Use psutil library for actual implementation'
        }

    @staticmethod
    def check_port_available(port: int) -> bool:
        """
        Check if port is available (simplified).

        Args:
            port: Port number

        Returns:
            True if likely available
        """
        import socket
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return True
        except OSError:
            return False


class ContainerHelper:
    """Helper utilities for container operations."""

    @staticmethod
    def parse_dockerfile_commands(dockerfile_content: str) -> List[Dict[str, str]]:
        """
        Parse Dockerfile commands.

        Args:
            dockerfile_content: Dockerfile content

        Returns:
            List of parsed commands
        """
        commands = []
        lines = dockerfile_content.split('\n')

        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            parts = line.split(maxsplit=1)
            if len(parts) == 2:
                commands.append({
                    'instruction': parts[0].upper(),
                    'arguments': parts[1]
                })

        return commands

    @staticmethod
    def generate_docker_compose(
        services: Dict[str, Dict[str, Any]],
        version: str = '3.8'
    ) -> str:
        """
        Generate docker-compose.yml content.

        Args:
            services: Service definitions
            version: Compose file version

        Returns:
            docker-compose.yml content
        """
        compose = f"version: '{version}'\n\nservices:\n"

        for service_name, config in services.items():
            compose += f"  {service_name}:\n"

            for key, value in config.items():
                if isinstance(value, list):
                    compose += f"    {key}:\n"
                    for item in value:
                        compose += f"      - {item}\n"
                else:
                    compose += f"    {key}: {value}\n"

            compose += "\n"

        return compose

    @staticmethod
    def parse_env_file(content: str) -> Dict[str, str]:
        """
        Parse .env file content.

        Args:
            content: .env file content

        Returns:
            Dictionary of environment variables
        """
        env_vars = {}

        for line in content.split('\n'):
            line = line.strip()
            if not line or line.startswith('#'):
                continue

            if '=' in line:
                key, value = line.split('=', 1)
                env_vars[key.strip()] = value.strip().strip('"').strip("'")

        return env_vars
