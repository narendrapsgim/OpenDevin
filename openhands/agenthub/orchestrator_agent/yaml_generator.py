"""
YAML Generator Agent for template processing and generation.

This agent handles YAML template parsing, parameter substitution,
and generation of various types of YAML configurations.
"""

import json
import os
import re
from datetime import datetime
from typing import Any, Optional

import yaml
from jinja2 import Environment, FileSystemLoader, Template, TemplateError

from openhands.controller.agent import Agent
from openhands.controller.state.state import State
from openhands.core.config import AgentConfig
from openhands.core.logger import openhands_logger as logger
from openhands.events.action import Action, FileEditAction, MessageAction
from openhands.llm.llm_registry import LLMRegistry

from .repository_client import RepositoryClient
from .template_registry import get_default_template_registry
from .types import (
    TemplateParameter,
    YamlGenerationError,
    YamlGenerationRequest,
    YamlGenerationResult,
    YamlTemplate,
    YamlTemplateType,
)


class YamlGeneratorAgent(Agent):
    """
    Agent specialized in YAML template generation and processing.

    Capabilities:
    - YAML template parsing and validation
    - Parameter extraction and substitution
    - Multi-file YAML generation
    - Template registry management
    - Repository integration for file creation
    """

    VERSION = '1.0'

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        """Initialize the YAML generator agent."""
        super().__init__(config, llm_registry)
        self.repo_client = RepositoryClient()
        self.template_registry = get_default_template_registry()
        self.jinja_env = Environment(
            loader=FileSystemLoader(searchpath='./'),
            autoescape=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )

        # Add custom Jinja2 filters
        self.jinja_env.filters.update(
            {
                'to_yaml': self._to_yaml_filter,
                'to_json': self._to_json_filter,
                'indent': self._indent_filter,
                'quote': self._quote_filter,
            }
        )

    def step(self, state: State) -> Action:
        """Execute one step of YAML generation."""
        return MessageAction(content='YAML Generator ready for template processing.')

    async def generate_yaml(
        self, request: YamlGenerationRequest
    ) -> YamlGenerationResult:
        """
        Generate YAML files based on the request.

        Args:
            request: YAML generation request

        Returns:
            YAML generation result
        """
        try:
            logger.info(f'Starting YAML generation for {request.target_repository}')

            # Get or create template
            template = await self._get_or_create_template(request)

            # Validate and prepare parameters
            parameters = await self._prepare_parameters(template, request.parameters)

            # Generate YAML content
            generated_content = await self._generate_yaml_content(template, parameters)

            # Create files in repository if requested
            generated_files: list[str] = []
            commit_sha = None
            pr_url = None

            if request.target_repository:
                (
                    generated_files,
                    commit_sha,
                    pr_url,
                ) = await self._create_repository_files(request, generated_content)

            result = YamlGenerationResult(
                success=True,
                template_type=request.template_type,
                target_repository=request.target_repository,
                generated_files=generated_files,
                generated_content=generated_content,
                parameters_used=parameters,
                commit_sha=commit_sha,
                pr_url=pr_url,
            )

            logger.info(f'Successfully generated YAML for {request.target_repository}')
            return result

        except Exception as e:
            logger.error(f'Error generating YAML: {e}')
            return YamlGenerationResult(
                success=False,
                template_type=request.template_type,
                target_repository=request.target_repository,
                error_message=str(e),
            )

    async def _get_or_create_template(
        self, request: YamlGenerationRequest
    ) -> YamlTemplate:
        """
        Get existing template or create one from provided content.

        Args:
            request: YAML generation request

        Returns:
            YAML template
        """
        # Try to get template from registry
        if request.template_type in self.template_registry.templates:
            template = self.template_registry.get_template(request.template_type)
            if template:
                return template

        # Create template from provided content
        if request.template_content:
            return await self._create_template_from_content(request)

        # Try to fetch template from URL
        if request.template_url:
            return await self._create_template_from_url(request)

        # Generate template using LLM
        return await self._generate_template_with_llm(request)

    async def _create_template_from_content(
        self, request: YamlGenerationRequest
    ) -> YamlTemplate:
        """Create template from provided content."""
        # Extract parameters from template content
        content = request.template_content or ''
        parameters = await self._extract_template_parameters(content)

        template = YamlTemplate(
            name=f'custom_{request.template_type}',
            type=YamlTemplateType(request.template_type),
            description=f'Custom {request.template_type} template',
            content=content,
            parameters=parameters,
        )

        return template

    async def _create_template_from_url(
        self, request: YamlGenerationRequest
    ) -> YamlTemplate:
        """Create template from URL."""
        try:
            import aiohttp

            async with aiohttp.ClientSession() as session:
                async with session.get(request.template_url) as response:
                    if response.status == 200:
                        content = await response.text()
                        request.template_content = content
                        return await self._create_template_from_content(request)
                    else:
                        raise YamlGenerationError(
                            f'Failed to fetch template from URL: {response.status}'
                        )
        except Exception as e:
            raise YamlGenerationError(f'Error fetching template from URL: {str(e)}')

    async def _generate_template_with_llm(
        self, request: YamlGenerationRequest
    ) -> YamlTemplate:
        """Generate template using LLM."""
        prompt = f"""
        Generate a {request.template_type} YAML template with the following requirements:

        Template Type: {request.template_type}
        Target Repository: {request.target_repository}
        Parameters: {json.dumps(request.parameters, indent=2)}

        Please create a comprehensive YAML template that:
        1. Follows best practices for {request.template_type}
        2. Uses Jinja2 templating syntax for dynamic values
        3. Includes appropriate default values
        4. Is production-ready and secure

        Return only the YAML template content without any explanations.
        """

        try:
            response = await self.llm.acompletion(
                messages=[{'role': 'user', 'content': prompt}], temperature=0.1
            )

            template_content = response.choices[0].message.content.strip()

            # Remove code block markers if present
            if template_content.startswith('```'):
                lines = template_content.split('\n')
                template_content = '\n'.join(lines[1:-1])

            request.template_content = template_content
            return await self._create_template_from_content(request)

        except Exception as e:
            raise YamlGenerationError(f'Failed to generate template with LLM: {str(e)}')

    async def _extract_template_parameters(
        self, template_content: str
    ) -> list[TemplateParameter]:
        """Extract parameters from template content."""
        parameters: list[TemplateParameter] = []

        # Find Jinja2 variables
        jinja_vars = re.findall(r'\{\{\s*([^}]+)\s*\}\}', template_content)

        for var in jinja_vars:
            # Clean up variable name
            var_name = var.split('|')[0].split('.')[0].strip()

            if var_name not in [p.name for p in parameters]:
                # Determine parameter type based on context
                param_type = 'string'  # Default

                # Check for common patterns
                if any(
                    keyword in var_name.lower()
                    for keyword in ['port', 'count', 'size', 'limit']
                ):
                    param_type = 'int'
                elif any(
                    keyword in var_name.lower()
                    for keyword in ['enable', 'disable', 'flag']
                ):
                    param_type = 'bool'
                elif any(
                    keyword in var_name.lower()
                    for keyword in ['list', 'array', 'items']
                ):
                    param_type = 'list'
                elif any(
                    keyword in var_name.lower()
                    for keyword in ['config', 'settings', 'metadata']
                ):
                    param_type = 'dict'

                parameters.append(
                    TemplateParameter(
                        name=var_name,
                        type=param_type,
                        description=f'Parameter for {var_name}',
                        required=True,
                    )
                )

        return parameters

    async def _prepare_parameters(
        self, template: YamlTemplate, provided_params: dict[str, Any]
    ) -> dict[str, Any]:
        """Prepare and validate parameters for template rendering."""
        parameters = {}

        # Set provided parameters
        parameters.update(provided_params)

        # Set default values for missing required parameters
        for param in template.parameters:
            if param.name not in parameters:
                if param.required and param.default_value is not None:
                    parameters[param.name] = param.default_value
                elif param.required:
                    # Generate reasonable default based on type
                    parameters[param.name] = self._generate_default_value(param)

        # Add common parameters
        parameters.update(
            {
                'timestamp': datetime.now().isoformat(),
                'generated_by': 'OpenHands Orchestrator',
            }
        )

        return parameters

    def _generate_default_value(self, param: TemplateParameter) -> Any:
        """Generate default value for a parameter."""
        if param.type == 'string':
            return f'default_{param.name}'
        elif param.type == 'int':
            return 8080 if 'port' in param.name.lower() else 1
        elif param.type == 'bool':
            return True
        elif param.type == 'list':
            return []
        elif param.type == 'dict':
            return {}
        else:
            return ''

    async def _generate_yaml_content(
        self, template: YamlTemplate, parameters: dict[str, Any]
    ) -> dict[str, str]:
        """Generate YAML content from template and parameters."""
        generated_content = {}

        try:
            # Render template with Jinja2
            jinja_template = Template(template.content)
            rendered_content = jinja_template.render(**parameters)

            # Validate YAML syntax
            try:
                yaml.safe_load(rendered_content)
            except yaml.YAMLError as e:
                logger.warning(f'Generated YAML has syntax issues: {e}')
                # Try to fix common issues
                rendered_content = await self._fix_yaml_syntax(rendered_content)

            # Determine output files
            if template.output_files:
                # Multi-file template
                for output_file in template.output_files:
                    # Extract content for each file (simplified approach)
                    generated_content[output_file] = rendered_content
            else:
                # Single file template
                filename = self._get_default_filename(template.type)
                generated_content[filename] = rendered_content

            return generated_content

        except TemplateError as e:
            raise YamlGenerationError(f'Template rendering error: {str(e)}')
        except Exception as e:
            raise YamlGenerationError(f'Error generating YAML content: {str(e)}')

    async def _fix_yaml_syntax(self, yaml_content: str) -> str:
        """Attempt to fix common YAML syntax issues."""
        # Remove trailing commas
        yaml_content = re.sub(r',(\s*[}\]])', r'\1', yaml_content)

        # Fix indentation issues (basic)
        lines = yaml_content.split('\n')
        fixed_lines = []

        for line in lines:
            # Ensure proper indentation (multiple of 2 spaces)
            if line.strip():
                leading_spaces = len(line) - len(line.lstrip())
                if leading_spaces % 2 != 0:
                    line = ' ' + line
            fixed_lines.append(line)

        return '\n'.join(fixed_lines)

    def _get_default_filename(self, template_type: YamlTemplateType) -> str:
        """Get default filename for template type."""
        filename_map = {
            YamlTemplateType.KUBERNETES: 'deployment.yaml',
            YamlTemplateType.HELM: 'values.yaml',
            YamlTemplateType.GITHUB_ACTIONS: '.github/workflows/ci.yml',
            YamlTemplateType.GITLAB_CI: '.gitlab-ci.yml',
            YamlTemplateType.DOCKER_COMPOSE: 'docker-compose.yml',
            YamlTemplateType.KEEPHQ: 'keep.yaml',
            YamlTemplateType.BACKSTAGE: 'catalog-info.yaml',
            YamlTemplateType.TERRAFORM: 'main.tf',
            YamlTemplateType.ANSIBLE: 'playbook.yml',
        }

        return filename_map.get(template_type, 'config.yaml')

    async def _create_repository_files(
        self, request: YamlGenerationRequest, generated_content: dict[str, str]
    ) -> tuple[list[str], Optional[str], Optional[str]]:
        """Create files in the target repository."""
        generated_files = []
        commit_sha = None
        pr_url = None

        try:
            # Get repository information
            repo_info = await self.repo_client.get_repository_info(
                request.target_repository
            )

            # Create files
            for filename, content in generated_content.items():
                # Determine file path
                file_path = filename
                if request.output_path:
                    file_path = os.path.join(request.output_path, filename)

                # Create file edit action
                FileEditAction(path=file_path, file_text=content)

                # TODO: Execute file edit action through runtime
                # For now, we'll simulate file creation
                generated_files.append(file_path)

            # Create commit if requested
            if request.commit_message:
                commit_sha = await self._create_commit(
                    repo_info, generated_files, request.commit_message
                )

            # Create PR if requested
            if request.create_pr and request.pr_title:
                pr_url = await self._create_pull_request(
                    repo_info, request.pr_title, request.pr_description or ''
                )

            return generated_files, commit_sha, pr_url

        except Exception as e:
            logger.error(f'Error creating repository files: {e}')
            raise YamlGenerationError(f'Failed to create repository files: {str(e)}')

    async def _create_commit(
        self, repo_info, files: list[str], commit_message: str
    ) -> str:
        """Create a commit with the generated files."""
        # This would integrate with the repository client to create commits
        # For now, return a mock commit SHA
        return f'mock_commit_{datetime.now().strftime("%Y%m%d_%H%M%S")}'

    async def _create_pull_request(
        self, repo_info, title: str, description: str
    ) -> str:
        """Create a pull request with the generated files."""
        # This would integrate with the repository client to create PRs
        # For now, return a mock PR URL
        return f'https://github.com/{repo_info.full_name}/pull/mock'

    # Jinja2 custom filters
    def _to_yaml_filter(self, value: Any) -> str:
        """Convert value to YAML string."""
        return yaml.dump(value, default_flow_style=False)

    def _to_json_filter(self, value: Any) -> str:
        """Convert value to JSON string."""
        return json.dumps(value, indent=2)

    def _indent_filter(self, value: str, width: int = 2) -> str:
        """Indent text by specified width."""
        lines = value.split('\n')
        indented_lines = [
            ' ' * width + line if line.strip() else line for line in lines
        ]
        return '\n'.join(indented_lines)

    def _quote_filter(self, value: str) -> str:
        """Quote string value."""
        return f'"{value}"'

    # Template management methods
    async def add_template(self, template: YamlTemplate) -> None:
        """Add a template to the registry."""
        self.template_registry.add_template(template)

    async def get_available_templates(self) -> dict[str, list[str]]:
        """Get available templates by category."""
        return self.template_registry.categories

    async def search_templates(self, query: str) -> list[YamlTemplate]:
        """Search templates by query."""
        return self.template_registry.search_templates(query)

    async def validate_template(self, template_content: str) -> tuple[bool, list[str]]:
        """Validate template syntax and structure."""
        errors = []

        try:
            # Check Jinja2 syntax
            Template(template_content)
        except TemplateError as e:
            errors.append(f'Jinja2 template error: {str(e)}')

        try:
            # Try to render with dummy parameters
            dummy_params = {'app_name': 'test', 'port': 8080, 'image': 'test:latest'}
            rendered = Template(template_content).render(**dummy_params)

            # Check YAML syntax
            yaml.safe_load(rendered)
        except yaml.YAMLError as e:
            errors.append(f'YAML syntax error: {str(e)}')
        except Exception as e:
            errors.append(f'Template validation error: {str(e)}')

        return len(errors) == 0, errors
