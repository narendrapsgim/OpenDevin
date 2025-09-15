"""
Orchestrator Agent for coordinating tech stack analysis and YAML generation.

This agent manages the workflow between TechStackAnalyzerAgent and YamlGeneratorAgent
to provide end-to-end repository analysis and YAML template generation capabilities.
"""

import json
from typing import Any, Optional, Union

from openhands.controller.agent import Agent
from openhands.controller.state.state import State
from openhands.core.config import AgentConfig
from openhands.core.logger import openhands_logger as logger
from openhands.events.action import Action, MessageAction
from openhands.llm.llm_registry import LLMRegistry

from .tech_stack_analyzer import TechStackAnalyzerAgent
from .types import (
    OrchestratorTask,
    TechStackAnalysis,
    YamlGenerationRequest,
    YamlGenerationResult,
)
from .yaml_generator import YamlGeneratorAgent


class OrchestratorAgent(Agent):
    """
    Orchestrator Agent that coordinates tech stack analysis and YAML generation.

    This agent manages complex workflows involving:
    1. Repository access and analysis
    2. Tech stack detection and parameter extraction
    3. YAML template processing and generation
    4. Multi-repository operations
    """

    VERSION = '1.0'

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        """Initialize the orchestrator agent."""
        super().__init__(config, llm_registry)
        self.tech_stack_analyzer = TechStackAnalyzerAgent(config, llm_registry)
        self.yaml_generator = YamlGeneratorAgent(config, llm_registry)
        self.current_task: Optional[OrchestratorTask] = None
        self.analysis_results: dict[str, TechStackAnalysis] = {}
        self.generation_results: dict[str, YamlGenerationResult] = {}

    def step(self, state: State) -> Action:
        """
        Execute one step of the orchestrator workflow.

        Args:
            state: Current agent state

        Returns:
            Next action to execute
        """
        try:
            # Get the latest user message
            messages = state.history
            if not messages:
                return MessageAction(
                    content="Hello! I'm the Orchestrator Agent. I can help you analyze tech stacks and generate YAML templates for your repositories."
                )

            last_message = messages[-1]
            if hasattr(last_message, 'content'):
                user_input = last_message.content

                # For now, return a simple message - full async workflow will be handled separately
                return MessageAction(
                    content=f'Orchestrator Agent received: {user_input}\n\n'
                    'I can help you with:\n'
                    '1. Analyzing tech stacks across your repositories\n'
                    '2. Generating YAML templates (Kubernetes, Helm, CI/CD, etc.)\n'
                    '3. Filling templates with repository-specific values\n\n'
                    'Use the coordinator API for full workflow execution.'
                )

            return MessageAction(
                content='How can I help you with repository analysis and YAML generation?'
            )

        except Exception as e:
            logger.error(f'Error in orchestrator step: {e}')
            return MessageAction(content=f'An error occurred: {str(e)}')

    async def _parse_user_request(self, user_input: str) -> Optional[OrchestratorTask]:
        """
        Parse user input to determine the orchestrator task.

        Args:
            user_input: User's request

        Returns:
            Parsed orchestrator task or None
        """
        # Use LLM to parse and understand the user request
        prompt = f"""
        Analyze the following user request and determine if it involves:
        1. Tech stack analysis of repositories
        2. YAML template generation
        3. Both (orchestrated workflow)

        User request: {user_input}

        Respond with a JSON object containing:
        {{
            "task_type": "tech_analysis" | "yaml_generation" | "orchestrated_workflow",
            "repositories": ["repo1", "repo2", ...] or "all_accessible",
            "yaml_template_type": "kubernetes" | "helm" | "github_actions" | "gitlab_ci" | "keephq" | "backstage" | "other",
            "yaml_template_content": "template content if provided",
            "target_repository": "repo to generate YAML for",
            "parameters": {{}} // any specific parameters mentioned
        }}

        If the request is not related to these tasks, respond with null.
        """

        try:
            response = await self.llm.acompletion(
                messages=[{'role': 'user', 'content': prompt}], temperature=0.1
            )

            task_data = json.loads(response.choices[0].message.content)
            if task_data:
                return OrchestratorTask(**task_data)
            return None

        except Exception as e:
            logger.error(f'Error parsing user request: {e}')
            return None

    async def _execute_orchestrator_workflow(self, task: OrchestratorTask) -> Action:
        """
        Execute the orchestrator workflow based on the task type.

        Args:
            task: Orchestrator task to execute

        Returns:
            Action representing the workflow step
        """
        if task.task_type == 'tech_analysis':
            return await self._execute_tech_analysis(task)
        elif task.task_type == 'yaml_generation':
            return await self._execute_yaml_generation(task)
        elif task.task_type == 'orchestrated_workflow':
            return await self._execute_full_workflow(task)
        else:
            return MessageAction(content=f'Unknown task type: {task.task_type}')

    async def _execute_tech_analysis(self, task: OrchestratorTask) -> Action:
        """
        Execute tech stack analysis workflow.

        Args:
            task: Orchestrator task

        Returns:
            Action for tech stack analysis
        """
        try:
            # Get accessible repositories
            repositories = await self._get_accessible_repositories(task.repositories)

            if not repositories:
                return MessageAction(
                    content='No accessible repositories found. Please check your permissions.'
                )

            # Analyze each repository
            analysis_results = {}
            for repo in repositories:
                logger.info(f'Analyzing repository: {repo}')
                analysis = await self.tech_stack_analyzer.analyze_repository(repo)
                analysis_results[repo] = analysis
                self.analysis_results[repo] = analysis

            # Generate summary report
            summary = await self._generate_analysis_summary(analysis_results)

            return MessageAction(
                content=f'Tech Stack Analysis Complete!\n\n{summary}\n\n'
                'Would you like me to generate YAML templates based on this analysis?'
            )

        except Exception as e:
            logger.error(f'Error in tech analysis workflow: {e}')
            return MessageAction(content=f'Error during tech stack analysis: {str(e)}')

    async def _execute_yaml_generation(self, task: OrchestratorTask) -> Action:
        """
        Execute YAML generation workflow.

        Args:
            task: Orchestrator task

        Returns:
            Action for YAML generation
        """
        try:
            # Create YAML generation request
            template_type = task.yaml_template_type or 'kubernetes'
            target_repo = task.target_repository or 'unknown'

            yaml_request = YamlGenerationRequest(
                template_type=template_type,
                template_content=task.yaml_template_content,
                target_repository=target_repo,
                parameters=task.parameters or {},
            )

            # Generate YAML
            result = await self.yaml_generator.generate_yaml(yaml_request)
            self.generation_results[target_repo] = result

            if result.success:
                return MessageAction(
                    content=f'YAML Generation Complete!\n\n'
                    f'Generated {result.template_type} template for {result.target_repository}\n'
                    f'Files created: {", ".join(result.generated_files)}\n\n'
                    f'Would you like me to commit these files to the repository?'
                )
            else:
                return MessageAction(
                    content=f'YAML generation failed: {result.error_message}'
                )

        except Exception as e:
            logger.error(f'Error in YAML generation workflow: {e}')
            return MessageAction(content=f'Error during YAML generation: {str(e)}')

    async def _execute_full_workflow(self, task: OrchestratorTask) -> Action:
        """
        Execute full orchestrated workflow (analysis + generation).

        Args:
            task: Orchestrator task

        Returns:
            Action for full workflow
        """
        try:
            # Step 1: Tech stack analysis
            repositories = await self._get_accessible_repositories(task.repositories)

            if not repositories:
                return MessageAction(content='No accessible repositories found.')

            # Analyze repositories
            analysis_results = {}
            for repo in repositories:
                analysis = await self.tech_stack_analyzer.analyze_repository(repo)
                analysis_results[repo] = analysis
                self.analysis_results[repo] = analysis

            # Step 2: Extract parameters for YAML generation
            target_repo = task.target_repository or repositories[0]
            target_analysis = analysis_results.get(target_repo)

            if not target_analysis:
                return MessageAction(
                    content=f'Could not analyze target repository: {target_repo}'
                )

            # Step 3: Generate YAML with extracted parameters
            template_type = task.yaml_template_type or 'kubernetes'
            yaml_parameters = await self._extract_yaml_parameters(
                target_analysis, template_type
            )

            yaml_request = YamlGenerationRequest(
                template_type=template_type,
                template_content=task.yaml_template_content,
                target_repository=target_repo,
                parameters={**yaml_parameters, **(task.parameters or {})},
            )

            result = await self.yaml_generator.generate_yaml(yaml_request)
            self.generation_results[target_repo] = result

            # Step 4: Generate comprehensive report
            report = await self._generate_workflow_report(
                analysis_results, result, target_repo
            )

            return MessageAction(content=report)

        except Exception as e:
            logger.error(f'Error in full workflow: {e}')
            return MessageAction(
                content=f'Error during orchestrated workflow: {str(e)}'
            )

    async def _get_accessible_repositories(
        self, repositories: Union[list[str], str]
    ) -> list[str]:
        """
        Get list of accessible repositories based on user permissions.

        Args:
            repositories: Repository specification

        Returns:
            List of accessible repository names
        """
        if isinstance(repositories, str) and repositories == 'all_accessible':
            # Get all accessible repositories from GitHub/GitLab
            return await self.tech_stack_analyzer.get_accessible_repositories()
        elif isinstance(repositories, list):
            # Validate access to specified repositories
            accessible = []
            for repo in repositories:
                if await self.tech_stack_analyzer.can_access_repository(repo):
                    accessible.append(repo)
            return accessible
        else:
            return []

    async def _generate_analysis_summary(
        self, analysis_results: dict[str, TechStackAnalysis]
    ) -> str:
        """
        Generate a summary of tech stack analysis results.

        Args:
            analysis_results: Analysis results by repository

        Returns:
            Formatted summary string
        """
        summary_parts = []

        for repo, analysis in analysis_results.items():
            summary_parts.append(f'**{repo}:**')
            summary_parts.append(f'  - Languages: {", ".join(analysis.languages)}')
            summary_parts.append(f'  - Frameworks: {", ".join(analysis.frameworks)}')
            summary_parts.append(
                f'  - Dependencies: {len(analysis.dependencies)} packages'
            )
            summary_parts.append(
                f'  - Config Files: {len(analysis.config_files)} found'
            )
            summary_parts.append('')

        return '\n'.join(summary_parts)

    async def _extract_yaml_parameters(
        self, analysis: TechStackAnalysis, template_type: str
    ) -> dict[str, Any]:
        """
        Extract YAML template parameters from tech stack analysis.

        Args:
            analysis: Tech stack analysis results
            template_type: Type of YAML template

        Returns:
            Dictionary of extracted parameters
        """
        parameters = {}

        if template_type == 'kubernetes':
            parameters.update(
                {
                    'app_name': analysis.project_name or 'app',
                    'image_name': f'{analysis.project_name}:latest'
                    if analysis.project_name
                    else 'app:latest',
                    'port': analysis.detected_ports[0]
                    if analysis.detected_ports
                    else 8080,
                    'env_vars': analysis.environment_variables,
                    'resources': {
                        'requests': {'cpu': '100m', 'memory': '128Mi'},
                        'limits': {'cpu': '500m', 'memory': '512Mi'},
                    },
                }
            )
        elif template_type == 'github_actions':
            parameters.update(
                {
                    'languages': analysis.languages,
                    'build_commands': analysis.build_commands,
                    'test_commands': analysis.test_commands,
                    'node_version': analysis.runtime_versions.get('node', '18'),
                    'python_version': analysis.runtime_versions.get('python', '3.9'),
                }
            )
        elif template_type == 'helm':
            parameters.update(
                {
                    'chart_name': analysis.project_name or 'app',
                    'app_version': analysis.version or '1.0.0',
                    'image_repository': analysis.project_name or 'app',
                    'service_port': analysis.detected_ports[0]
                    if analysis.detected_ports
                    else 80,
                }
            )

        return parameters

    async def _generate_workflow_report(
        self,
        analysis_results: dict[str, TechStackAnalysis],
        generation_result: YamlGenerationResult,
        target_repo: str,
    ) -> str:
        """
        Generate comprehensive workflow report.

        Args:
            analysis_results: Tech stack analysis results
            generation_result: YAML generation result
            target_repo: Target repository name

        Returns:
            Formatted report string
        """
        report_parts = [
            '# Orchestrator Workflow Complete! 🎉\n',
            '## Tech Stack Analysis Results:',
            await self._generate_analysis_summary(analysis_results),
            '## YAML Generation Results:',
        ]

        if generation_result.success:
            report_parts.extend(
                [
                    f'✅ Successfully generated {generation_result.template_type} template',
                    f'📁 Target repository: {target_repo}',
                    f'📄 Generated files: {", ".join(generation_result.generated_files)}',
                    '',
                    '## Next Steps:',
                    '- Review the generated YAML files',
                    '- Commit changes to the repository',
                    '- Deploy or execute as needed',
                ]
            )
        else:
            report_parts.extend(
                [
                    f'❌ YAML generation failed: {generation_result.error_message}',
                    '',
                    '## Troubleshooting:',
                    '- Check template syntax',
                    '- Verify repository permissions',
                    '- Review extracted parameters',
                ]
            )

        return '\n'.join(report_parts)
