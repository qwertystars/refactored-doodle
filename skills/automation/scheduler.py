"""
Scheduler Skills

Provides task scheduling and automation utilities.
"""

from typing import Callable, Dict, List, Optional, Any
from datetime import datetime, timedelta
import time
from collections import defaultdict


class TaskScheduler:
    """Schedules and manages automated tasks."""

    def __init__(self):
        """Initialize task scheduler."""
        self.tasks: Dict[str, Dict] = {}
        self.task_history: List[Dict] = []

    def schedule_task(
        self,
        task_id: str,
        func: Callable,
        schedule_type: str,
        interval: Optional[int] = None,
        time_of_day: Optional[str] = None,
        days_of_week: Optional[List[int]] = None
    ) -> None:
        """
        Schedule a task.

        Args:
            task_id: Unique task identifier
            func: Function to execute
            schedule_type: 'interval', 'daily', 'weekly'
            interval: Interval in seconds (for interval type)
            time_of_day: Time to run (HH:MM format, for daily/weekly)
            days_of_week: Days to run (0=Monday, for weekly)
        """
        self.tasks[task_id] = {
            'func': func,
            'schedule_type': schedule_type,
            'interval': interval,
            'time_of_day': time_of_day,
            'days_of_week': days_of_week,
            'last_run': None,
            'next_run': self._calculate_next_run(schedule_type, interval, time_of_day),
            'enabled': True
        }

    def _calculate_next_run(
        self,
        schedule_type: str,
        interval: Optional[int] = None,
        time_of_day: Optional[str] = None
    ) -> datetime:
        """Calculate next run time."""
        now = datetime.now()

        if schedule_type == 'interval' and interval:
            return now + timedelta(seconds=interval)

        elif schedule_type == 'daily' and time_of_day:
            hour, minute = map(int, time_of_day.split(':'))
            next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            if next_run <= now:
                next_run += timedelta(days=1)
            return next_run

        elif schedule_type == 'weekly' and time_of_day:
            # Simple implementation: run tomorrow at specified time
            hour, minute = map(int, time_of_day.split(':'))
            next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            next_run += timedelta(days=1)
            return next_run

        return now

    def run_pending(self) -> List[str]:
        """
        Run all pending tasks.

        Returns:
            List of task IDs that were executed
        """
        executed = []
        now = datetime.now()

        for task_id, task in self.tasks.items():
            if not task['enabled']:
                continue

            if task['next_run'] <= now:
                try:
                    task['func']()
                    task['last_run'] = now

                    # Record in history
                    self.task_history.append({
                        'task_id': task_id,
                        'timestamp': now,
                        'status': 'success'
                    })

                    executed.append(task_id)

                    # Calculate next run
                    task['next_run'] = self._calculate_next_run(
                        task['schedule_type'],
                        task['interval'],
                        task['time_of_day']
                    )

                except Exception as e:
                    self.task_history.append({
                        'task_id': task_id,
                        'timestamp': now,
                        'status': 'error',
                        'error': str(e)
                    })

        return executed

    def enable_task(self, task_id: str) -> None:
        """Enable a task."""
        if task_id in self.tasks:
            self.tasks[task_id]['enabled'] = True

    def disable_task(self, task_id: str) -> None:
        """Disable a task."""
        if task_id in self.tasks:
            self.tasks[task_id]['enabled'] = False

    def remove_task(self, task_id: str) -> None:
        """Remove a task."""
        if task_id in self.tasks:
            del self.tasks[task_id]

    def get_task_status(self, task_id: str) -> Optional[Dict]:
        """Get status of a task."""
        return self.tasks.get(task_id)

    def get_all_tasks(self) -> Dict[str, Dict]:
        """Get all tasks."""
        return self.tasks.copy()

    def get_task_history(
        self,
        task_id: Optional[str] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Get task execution history.

        Args:
            task_id: Filter by task ID (None = all tasks)
            limit: Maximum number of entries

        Returns:
            List of history entries
        """
        history = self.task_history

        if task_id:
            history = [h for h in history if h['task_id'] == task_id]

        return history[-limit:]


class WorkflowOrchestrator:
    """Orchestrates multi-step workflows."""

    def __init__(self):
        """Initialize workflow orchestrator."""
        self.workflows: Dict[str, List[Dict]] = {}
        self.workflow_state: Dict[str, Any] = {}

    def define_workflow(self, workflow_id: str, steps: List[Dict]) -> None:
        """
        Define a workflow.

        Args:
            workflow_id: Unique workflow identifier
            steps: List of step dictionaries with 'name', 'func', 'depends_on'
        """
        self.workflows[workflow_id] = steps
        self.workflow_state[workflow_id] = {
            'status': 'pending',
            'current_step': 0,
            'completed_steps': [],
            'failed_steps': []
        }

    def execute_workflow(self, workflow_id: str, context: Dict = None) -> Dict:
        """
        Execute a workflow.

        Args:
            workflow_id: Workflow to execute
            context: Shared context for workflow steps

        Returns:
            Execution results
        """
        if workflow_id not in self.workflows:
            return {'status': 'error', 'message': 'Workflow not found'}

        workflow = self.workflows[workflow_id]
        state = self.workflow_state[workflow_id]
        context = context or {}

        state['status'] = 'running'

        for i, step in enumerate(workflow):
            state['current_step'] = i

            # Check dependencies
            if 'depends_on' in step:
                for dep in step['depends_on']:
                    if dep not in state['completed_steps']:
                        state['status'] = 'error'
                        return {
                            'status': 'error',
                            'message': f"Dependency {dep} not completed",
                            'state': state
                        }

            try:
                # Execute step
                result = step['func'](context)
                context[step['name']] = result
                state['completed_steps'].append(step['name'])

            except Exception as e:
                state['failed_steps'].append({
                    'step': step['name'],
                    'error': str(e)
                })
                state['status'] = 'failed'
                return {
                    'status': 'failed',
                    'error': str(e),
                    'state': state
                }

        state['status'] = 'completed'
        return {
            'status': 'completed',
            'context': context,
            'state': state
        }

    def get_workflow_status(self, workflow_id: str) -> Optional[Dict]:
        """Get workflow execution status."""
        return self.workflow_state.get(workflow_id)
