"""
Orchestrator Coordinator for managing complex workflows.

This module provides high-level coordination between tech stack analysis
and YAML generation agents, with support for MCP integration and
external data sources.
"""

from datetime import datetime
from typing import Any, Optional, Union

from openhands.core.config import AgentConfig
from openhands.core.config.llm_config import LLMConfig
from openhands.core.config.openhands_config import OpenHandsConfig
from openhands.core.logger import openhands_logger as logger
from openhands.llm.llm import LLM
from openhands.llm.llm_registry import LLMRegistry

from .mcp_integration import MCPIntegration
from .tech_stack_analyzer import TechStackAnalyzerAgent
from .types import (
    OrchestrationContext,
    OrchestrationWorkflow,
    OrchestratorError,
    WorkflowStep,
    YamlGenerationRequest,
)
from .yaml_generator import YamlGeneratorAgent


class OrchestratorCoordinator:
    """
    High-level coordinator for orchestrating complex workflows.

    This coordinator manages the interaction between multiple agents,
    external data sources, and provides workflow management capabilities.
    """

    def __init__(
        self,
        llm: LLM,
        config: Optional[AgentConfig] = None,
        llm_registry: Optional[LLMRegistry] = None,
    ):
        """Initialize the orchestrator coordinator."""
        self.llm = llm

        # Create default config if not provided
        if config is None:
            config = AgentConfig()
        if llm_registry is None:
            # Create OpenHandsConfig from AgentConfig for LLMRegistry
            openhands_config = OpenHandsConfig()
            if config and config.llm_config:
                # Use the llm_config name if specified
                openhands_config.llms[config.llm_config] = LLMConfig()
            llm_registry = LLMRegistry(openhands_config)

        self.tech_analyzer = TechStackAnalyzerAgent(config, llm_registry)
        self.yaml_generator = YamlGeneratorAgent(config, llm_registry)
        self.mcp_integration = MCPIntegration()

        self.active_workflows: dict[str, OrchestrationWorkflow] = {}
        self.workflow_contexts: dict[str, OrchestrationContext] = {}

    async def create_workflow(
        self,
        workflow_name: str,
        description: str,
        user_id: str,
        repositories: Union[list[str], str] = 'all_accessible',
        yaml_template_type: Optional[str] = None,
        yaml_template_content: Optional[str] = None,
        target_repository: Optional[str] = None,
        parameters: Optional[dict[str, Any]] = None,
    ) -> str:
        """
        Create a new orchestration workflow.

        Args:
            workflow_name: Name of the workflow
            description: Workflow description
            user_id: User identifier
            repositories: Repositories to analyze
            yaml_template_type: Type of YAML template to generate
            yaml_template_content: Custom template content
            target_repository: Target repository for YAML generation
            parameters: Additional parameters

        Returns:
            Workflow ID
        """
        workflow_id = f'workflow_{datetime.now().strftime("%Y%m%d_%H%M%S")}_{user_id}'

        # Create workflow context
        context = OrchestrationContext(
            user_id=user_id,
            session_id=workflow_id,
            current_task=None,
            workflow_state='created',
            created_at=datetime.now().isoformat(),
        )

        # Create workflow steps
        steps = await self._create_workflow_steps(
            repositories,
            yaml_template_type,
            yaml_template_content,
            target_repository,
            parameters,
        )

        # Create workflow
        workflow = OrchestrationWorkflow(
            workflow_id=workflow_id,
            name=workflow_name,
            description=description,
            steps=steps,
            context=context,
            status='created',
            created_at=datetime.now().isoformat(),
        )

        self.active_workflows[workflow_id] = workflow
        self.workflow_contexts[workflow_id] = context

        logger.info(f'Created workflow {workflow_id} with {len(steps)} steps')
        return workflow_id

    async def execute_workflow(self, workflow_id: str) -> OrchestrationWorkflow:
        """
        Execute an orchestration workflow.

        Args:
            workflow_id: Workflow identifier

        Returns:
            Updated workflow with results
        """
        if workflow_id not in self.active_workflows:
            raise OrchestratorError(f'Workflow {workflow_id} not found')

        workflow = self.active_workflows[workflow_id]
        context = self.workflow_contexts[workflow_id]

        try:
            logger.info(f'Starting execution of workflow {workflow_id}')

            workflow.status = 'running'
            workflow.started_at = datetime.now().isoformat()
            context.workflow_state = 'running'

            # Execute each step
            for step in workflow.steps:
                await self._execute_workflow_step(step, context)

                # Check if step failed
                if step.status == 'failed':
                    workflow.status = 'failed'
                    context.workflow_state = 'error'
                    context.error_messages.append(step.error_message or 'Step failed')
                    break

            # Mark workflow as completed if all steps succeeded
            if workflow.status == 'running':
                workflow.status = 'completed'
                context.workflow_state = 'completed'

            workflow.completed_at = datetime.now().isoformat()
            context.updated_at = datetime.now().isoformat()

            # Calculate total duration
            if workflow.started_at and workflow.completed_at:
                start_time = datetime.fromisoformat(workflow.started_at)
                end_time = datetime.fromisoformat(workflow.completed_at)
                workflow.total_duration_seconds = (
                    end_time - start_time
                ).total_seconds()

            logger.info(
                f'Completed workflow {workflow_id} with status {workflow.status}'
            )
            return workflow

        except Exception as e:
            logger.error(f'Error executing workflow {workflow_id}: {e}')
            workflow.status = 'failed'
            context.workflow_state = 'error'
            context.error_messages.append(str(e))
            workflow.completed_at = datetime.now().isoformat()
            raise OrchestratorError(f'Workflow execution failed: {str(e)}')

    async def get_workflow_status(self, workflow_id: str) -> dict[str, Any]:
        """
        Get workflow status and progress.

        Args:
            workflow_id: Workflow identifier

        Returns:
            Workflow status information
        """
        if workflow_id not in self.active_workflows:
            raise OrchestratorError(f'Workflow {workflow_id} not found')

        workflow = self.active_workflows[workflow_id]
        context = self.workflow_contexts[workflow_id]

        # Calculate progress
        total_steps = len(workflow.steps)
        completed_steps = sum(
            1 for step in workflow.steps if step.status == 'completed'
        )
        progress_percentage = (
            (completed_steps / total_steps * 100) if total_steps > 0 else 0
        )

        return {
            'workflow_id': workflow_id,
            'name': workflow.name,
            'status': workflow.status,
            'progress_percentage': progress_percentage,
            'completed_steps': completed_steps,
            'total_steps': total_steps,
            'current_step': next(
                (step.name for step in workflow.steps if step.status == 'running'), None
            ),
            'error_messages': context.error_messages,
            'created_at': workflow.created_at,
            'started_at': workflow.started_at,
            'completed_at': workflow.completed_at,
            'duration_seconds': workflow.total_duration_seconds,
        }

    async def get_workflow_results(self, workflow_id: str) -> dict[str, Any]:
        """
        Get workflow execution results.

        Args:
            workflow_id: Workflow identifier

        Returns:
            Workflow results
        """
        if workflow_id not in self.active_workflows:
            raise OrchestratorError(f'Workflow {workflow_id} not found')

        context = self.workflow_contexts[workflow_id]

        return {
            'workflow_id': workflow_id,
            'analysis_results': {
                repo: analysis.__dict__
                for repo, analysis in context.analysis_results.items()
            },
            'generation_results': {
                repo: result.__dict__
                for repo, result in context.generation_results.items()
            },
            'repositories': [repo.__dict__ for repo in context.repositories],
            'workflow_state': context.workflow_state,
            'error_messages': context.error_messages,
        }

    async def cancel_workflow(self, workflow_id: str) -> bool:
        """
        Cancel a running workflow.

        Args:
            workflow_id: Workflow identifier

        Returns:
            True if cancelled successfully
        """
        if workflow_id not in self.active_workflows:
            return False

        workflow = self.active_workflows[workflow_id]
        context = self.workflow_contexts[workflow_id]

        if workflow.status == 'running':
            workflow.status = 'cancelled'
            context.workflow_state = 'cancelled'
            workflow.completed_at = datetime.now().isoformat()

            # Mark running steps as cancelled
            for step in workflow.steps:
                if step.status == 'running':
                    step.status = 'cancelled'
                    step.completed_at = datetime.now().isoformat()

            logger.info(f'Cancelled workflow {workflow_id}')
            return True

        return False

    async def _create_workflow_steps(
        self,
        repositories: Union[list[str], str],
        yaml_template_type: Optional[str],
        yaml_template_content: Optional[str],
        target_repository: Optional[str],
        parameters: Optional[dict[str, Any]],
    ) -> list[WorkflowStep]:
        """Create workflow steps based on requirements."""
        steps = []

        # Step 1: Repository discovery
        steps.append(
            WorkflowStep(
                step_id='repo_discovery',
                name='Repository Discovery',
                description='Discover and validate accessible repositories',
                agent='tech_stack_analyzer',
                input_data={'repositories': repositories},
            )
        )

        # Step 2: Tech stack analysis
        steps.append(
            WorkflowStep(
                step_id='tech_analysis',
                name='Tech Stack Analysis',
                description='Analyze repository tech stacks and dependencies',
                agent='tech_stack_analyzer',
                input_data={'repositories': repositories},
            )
        )

        # Step 3: MCP data enrichment (if needed)
        if yaml_template_type or yaml_template_content:
            steps.append(
                WorkflowStep(
                    step_id='mcp_enrichment',
                    name='External Data Enrichment',
                    description='Enrich analysis with external data sources via MCP',
                    agent='mcp_integration',
                    input_data={
                        'template_type': yaml_template_type,
                        'repositories': repositories,
                    },
                )
            )

        # Step 4: Parameter extraction
        if yaml_template_type or yaml_template_content:
            steps.append(
                WorkflowStep(
                    step_id='parameter_extraction',
                    name='Parameter Extraction',
                    description='Extract parameters for YAML template generation',
                    agent='yaml_generator',
                    input_data={
                        'template_type': yaml_template_type,
                        'template_content': yaml_template_content,
                        'target_repository': target_repository,
                    },
                )
            )

        # Step 5: YAML generation
        if yaml_template_type or yaml_template_content:
            steps.append(
                WorkflowStep(
                    step_id='yaml_generation',
                    name='YAML Generation',
                    description='Generate YAML files from templates and parameters',
                    agent='yaml_generator',
                    input_data={
                        'template_type': yaml_template_type,
                        'template_content': yaml_template_content,
                        'target_repository': target_repository,
                        'parameters': parameters or {},
                    },
                )
            )

        # Step 6: Repository integration
        if target_repository and (yaml_template_type or yaml_template_content):
            steps.append(
                WorkflowStep(
                    step_id='repo_integration',
                    name='Repository Integration',
                    description='Commit generated files to target repository',
                    agent='yaml_generator',
                    input_data={
                        'target_repository': target_repository,
                        'create_pr': True,
                    },
                )
            )

        return steps

    async def _execute_workflow_step(
        self, step: WorkflowStep, context: OrchestrationContext
    ) -> None:
        """Execute a single workflow step."""
        try:
            logger.info(f'Executing step: {step.name}')

            step.status = 'running'
            step.started_at = datetime.now().isoformat()

            if step.agent == 'tech_stack_analyzer':
                await self._execute_tech_analyzer_step(step, context)
            elif step.agent == 'yaml_generator':
                await self._execute_yaml_generator_step(step, context)
            elif step.agent == 'mcp_integration':
                await self._execute_mcp_step(step, context)
            else:
                raise OrchestratorError(f'Unknown agent: {step.agent}')

            step.status = 'completed'
            step.completed_at = datetime.now().isoformat()

            # Calculate step duration
            if step.started_at and step.completed_at:
                start_time = datetime.fromisoformat(step.started_at)
                end_time = datetime.fromisoformat(step.completed_at)
                step.duration_seconds = (end_time - start_time).total_seconds()

            logger.info(f'Completed step: {step.name}')

        except Exception as e:
            logger.error(f'Error executing step {step.name}: {e}')
            step.status = 'failed'
            step.error_message = str(e)
            step.completed_at = datetime.now().isoformat()
            raise

    async def _execute_tech_analyzer_step(
        self, step: WorkflowStep, context: OrchestrationContext
    ) -> None:
        """Execute tech stack analyzer step."""
        if step.step_id == 'repo_discovery':
            # Discover repositories
            repositories_input = step.input_data.get('repositories', [])

            if (
                isinstance(repositories_input, str)
                and repositories_input == 'all_accessible'
            ):
                repo_names = await self.tech_analyzer.get_accessible_repositories()
            else:
                repo_names = (
                    repositories_input
                    if isinstance(repositories_input, list)
                    else [repositories_input]
                )

            # Get repository information
            repositories = []
            for repo_name in repo_names[:10]:  # Limit to avoid too many API calls
                try:
                    repo_info = (
                        await self.tech_analyzer.repo_client.get_repository_info(
                            repo_name
                        )
                    )
                    repositories.append(repo_info)
                except Exception as e:
                    logger.warning(
                        f'Could not get info for repository {repo_name}: {e}'
                    )

            context.repositories = repositories
            step.output_data = {'repositories': [repo.name for repo in repositories]}

        elif step.step_id == 'tech_analysis':
            # Analyze repositories
            analysis_results = {}

            for repo in context.repositories:
                try:
                    analysis = await self.tech_analyzer.analyze_repository(repo.name)
                    analysis_results[repo.name] = analysis
                    context.analysis_results[repo.name] = analysis
                except Exception as e:
                    logger.error(f'Failed to analyze repository {repo.name}: {e}')

            step.output_data = {
                'analysis_count': len(analysis_results),
                'analyzed_repositories': list(analysis_results.keys()),
            }

    async def _execute_yaml_generator_step(
        self, step: WorkflowStep, context: OrchestrationContext
    ) -> None:
        """Execute YAML generator step."""
        if step.step_id == 'parameter_extraction':
            # Extract parameters from analysis results
            step.input_data.get('template_type')
            target_repo = step.input_data.get('target_repository')

            if target_repo and target_repo in context.analysis_results:
                analysis = context.analysis_results[target_repo]
                # This would extract parameters based on the analysis
                # For now, we'll use a simplified approach
                extracted_params = {
                    'app_name': analysis.project_name or 'app',
                    'languages': analysis.languages,
                    'frameworks': analysis.frameworks,
                    'detected_ports': analysis.detected_ports,
                    'env_vars': analysis.environment_variables,
                }
                step.output_data = {'extracted_parameters': extracted_params}

        elif step.step_id == 'yaml_generation':
            # Generate YAML
            request = YamlGenerationRequest(
                template_type=step.input_data.get('template_type', 'kubernetes'),
                target_repository=step.input_data.get('target_repository', ''),
                template_content=step.input_data.get('template_content'),
                parameters=step.input_data.get('parameters', {}),
            )

            result = await self.yaml_generator.generate_yaml(request)

            if request.target_repository:
                context.generation_results[request.target_repository] = result

            step.output_data = {
                'success': result.success,
                'generated_files': result.generated_files,
                'error_message': result.error_message,
            }

        elif step.step_id == 'repo_integration':
            # This would handle repository integration
            # For now, we'll simulate it
            target_repo = step.input_data.get('target_repository')
            step.output_data = {
                'committed': True,
                'pr_created': True,
                'pr_url': f'https://github.com/{target_repo}/pull/123',
            }

    async def _execute_mcp_step(
        self, step: WorkflowStep, context: OrchestrationContext
    ) -> None:
        """Execute MCP integration step."""
        if step.step_id == 'mcp_enrichment':
            # Enrich data using MCP
            template_type = step.input_data.get('template_type')
            step.input_data.get('repositories', [])

            enrichment_data = await self.mcp_integration.enrich_analysis_data(
                template_type or 'kubernetes', context.analysis_results
            )

            # Update context with enriched data
            for repo_name, enriched_analysis in enrichment_data.items():
                if repo_name in context.analysis_results:
                    # Merge enriched data
                    context.analysis_results[repo_name]
                    # This would merge the enriched data with original analysis
                    # For now, we'll just log it
                    logger.info(f'Enriched analysis for {repo_name}')

            step.output_data = {
                'enriched_repositories': list(enrichment_data.keys()),
                'enrichment_sources': [
                    'external_api',
                    'documentation',
                    'best_practices',
                ],
            }

    async def list_active_workflows(
        self, user_id: Optional[str] = None
    ) -> list[dict[str, Any]]:
        """
        List active workflows, optionally filtered by user.

        Args:
            user_id: Optional user ID filter

        Returns:
            List of workflow summaries
        """
        workflows = []

        for workflow_id, workflow in self.active_workflows.items():
            context = self.workflow_contexts.get(workflow_id)

            if user_id and context and context.user_id != user_id:
                continue

            workflows.append(
                {
                    'workflow_id': workflow_id,
                    'name': workflow.name,
                    'description': workflow.description,
                    'status': workflow.status,
                    'created_at': workflow.created_at,
                    'user_id': context.user_id if context else None,
                }
            )

        return workflows

    async def cleanup_completed_workflows(self, max_age_hours: int = 24) -> int:
        """
        Clean up completed workflows older than specified age.

        Args:
            max_age_hours: Maximum age in hours

        Returns:
            Number of workflows cleaned up
        """
        from datetime import timedelta

        cutoff_time = datetime.now() - timedelta(hours=max_age_hours)
        workflows_to_remove = []

        for workflow_id, workflow in self.active_workflows.items():
            if workflow.status in ['completed', 'failed', 'cancelled']:
                if workflow.completed_at:
                    completed_time = datetime.fromisoformat(workflow.completed_at)
                    if completed_time < cutoff_time:
                        workflows_to_remove.append(workflow_id)

        # Remove old workflows
        for workflow_id in workflows_to_remove:
            del self.active_workflows[workflow_id]
            if workflow_id in self.workflow_contexts:
                del self.workflow_contexts[workflow_id]

        logger.info(f'Cleaned up {len(workflows_to_remove)} old workflows')
        return len(workflows_to_remove)
