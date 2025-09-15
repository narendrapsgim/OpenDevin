"""
Type definitions for the Orchestrator Agent system.

This module defines the data structures used throughout the orchestrator
workflow for tech stack analysis and YAML generation.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional, Union


class TaskType(Enum):
    """Types of orchestrator tasks."""

    TECH_ANALYSIS = 'tech_analysis'
    YAML_GENERATION = 'yaml_generation'
    ORCHESTRATED_WORKFLOW = 'orchestrated_workflow'


class YamlTemplateType(Enum):
    """Supported YAML template types."""

    KUBERNETES = 'kubernetes'
    HELM = 'helm'
    GITHUB_ACTIONS = 'github_actions'
    GITLAB_CI = 'gitlab_ci'
    DOCKER_COMPOSE = 'docker_compose'
    KEEPHQ = 'keephq'
    BACKSTAGE = 'backstage'
    TERRAFORM = 'terraform'
    ANSIBLE = 'ansible'
    OTHER = 'other'


class RepositoryProvider(Enum):
    """Supported repository providers."""

    GITHUB = 'github'
    GITLAB = 'gitlab'
    BITBUCKET = 'bitbucket'
    AZURE_DEVOPS = 'azure_devops'


@dataclass
class OrchestratorTask:
    """Represents a task for the orchestrator agent."""

    task_type: str
    repositories: Union[list[str], str] = 'all_accessible'
    yaml_template_type: Optional[str] = None
    yaml_template_content: Optional[str] = None
    target_repository: Optional[str] = None
    parameters: Optional[dict[str, Any]] = None


@dataclass
class RepositoryInfo:
    """Information about a repository."""

    name: str
    full_name: str
    provider: RepositoryProvider
    url: str
    clone_url: str
    default_branch: str = 'main'
    description: Optional[str] = None
    topics: list[str] = field(default_factory=list)
    language: Optional[str] = None
    size: int = 0
    private: bool = False


@dataclass
class TechStackAnalysis:
    """Results of tech stack analysis for a repository."""

    repository: str
    project_name: Optional[str] = None
    version: Optional[str] = None
    languages: list[str] = field(default_factory=list)
    frameworks: list[str] = field(default_factory=list)
    dependencies: dict[str, str] = field(default_factory=dict)
    dev_dependencies: dict[str, str] = field(default_factory=dict)
    runtime_versions: dict[str, str] = field(default_factory=dict)
    build_tools: list[str] = field(default_factory=list)
    test_frameworks: list[str] = field(default_factory=list)
    config_files: list[str] = field(default_factory=list)
    docker_files: list[str] = field(default_factory=list)
    ci_cd_files: list[str] = field(default_factory=list)
    deployment_configs: list[str] = field(default_factory=list)
    database_configs: list[str] = field(default_factory=list)
    environment_variables: dict[str, str] = field(default_factory=dict)
    detected_ports: list[int] = field(default_factory=list)
    build_commands: list[str] = field(default_factory=list)
    test_commands: list[str] = field(default_factory=list)
    start_commands: list[str] = field(default_factory=list)
    security_configs: list[str] = field(default_factory=list)
    monitoring_configs: list[str] = field(default_factory=list)
    secrets_detected: list[str] = field(default_factory=list)
    analysis_timestamp: Optional[str] = None
    confidence_score: float = 0.0


@dataclass
class YamlGenerationRequest:
    """Request for YAML generation."""

    template_type: str
    target_repository: str
    template_content: Optional[str] = None
    template_url: Optional[str] = None
    parameters: dict[str, Any] = field(default_factory=dict)
    output_path: Optional[str] = None
    commit_message: Optional[str] = None
    create_pr: bool = False
    pr_title: Optional[str] = None
    pr_description: Optional[str] = None


@dataclass
class YamlGenerationResult:
    """Result of YAML generation."""

    success: bool
    template_type: str
    target_repository: str
    generated_files: list[str] = field(default_factory=list)
    generated_content: dict[str, str] = field(default_factory=dict)
    parameters_used: dict[str, Any] = field(default_factory=dict)
    commit_sha: Optional[str] = None
    pr_url: Optional[str] = None
    error_message: Optional[str] = None
    warnings: list[str] = field(default_factory=list)


@dataclass
class TemplateParameter:
    """Definition of a template parameter."""

    name: str
    type: str  # string, int, bool, list, dict
    description: str
    required: bool = True
    default_value: Any = None
    possible_values: Optional[list[Any]] = None
    validation_pattern: Optional[str] = None


@dataclass
class YamlTemplate:
    """YAML template definition."""

    name: str
    type: YamlTemplateType
    description: str
    content: str
    parameters: list[TemplateParameter] = field(default_factory=list)
    required_files: list[str] = field(default_factory=list)
    output_files: list[str] = field(default_factory=list)
    tags: list[str] = field(default_factory=list)
    version: str = '1.0.0'


@dataclass
class OrchestrationContext:
    """Context for orchestration workflow."""

    user_id: str
    session_id: str
    repositories: list[RepositoryInfo] = field(default_factory=list)
    analysis_results: dict[str, TechStackAnalysis] = field(default_factory=dict)
    generation_results: dict[str, YamlGenerationResult] = field(default_factory=dict)
    current_task: Optional[OrchestratorTask] = None
    workflow_state: str = 'idle'  # idle, analyzing, generating, completed, error
    error_messages: list[str] = field(default_factory=list)
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


@dataclass
class RepositoryAccess:
    """Repository access information."""

    repository: str
    provider: RepositoryProvider
    access_token: str
    permissions: list[str] = field(default_factory=list)  # read, write, admin
    expires_at: Optional[str] = None


@dataclass
class WorkflowStep:
    """Individual step in orchestration workflow."""

    step_id: str
    name: str
    description: str
    status: str = 'pending'  # pending, running, completed, failed, skipped
    agent: Optional[str] = None
    input_data: dict[str, Any] = field(default_factory=dict)
    output_data: dict[str, Any] = field(default_factory=dict)
    error_message: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    duration_seconds: Optional[float] = None


@dataclass
class OrchestrationWorkflow:
    """Complete orchestration workflow definition."""

    workflow_id: str
    name: str
    description: str
    steps: list[WorkflowStep] = field(default_factory=list)
    context: Optional[OrchestrationContext] = None
    status: str = 'created'  # created, running, completed, failed, cancelled
    created_at: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    total_duration_seconds: Optional[float] = None


# Template registry types
@dataclass
class TemplateRegistry:
    """Registry of available YAML templates."""

    templates: dict[str, YamlTemplate] = field(default_factory=dict)
    categories: dict[str, list[str]] = field(default_factory=dict)

    def add_template(self, template: YamlTemplate) -> None:
        """Add a template to the registry."""
        self.templates[template.name] = template

        # Add to category
        category = template.type.value
        if category not in self.categories:
            self.categories[category] = []
        if template.name not in self.categories[category]:
            self.categories[category].append(template.name)

    def get_template(self, name: str) -> Optional[YamlTemplate]:
        """Get a template by name."""
        return self.templates.get(name)

    def get_templates_by_type(
        self, template_type: YamlTemplateType
    ) -> list[YamlTemplate]:
        """Get all templates of a specific type."""
        return [
            template
            for template in self.templates.values()
            if template.type == template_type
        ]

    def search_templates(self, query: str) -> list[YamlTemplate]:
        """Search templates by name, description, or tags."""
        query_lower = query.lower()
        results = []

        for template in self.templates.values():
            if (
                query_lower in template.name.lower()
                or query_lower in template.description.lower()
                or any(query_lower in tag.lower() for tag in template.tags)
            ):
                results.append(template)

        return results


# Error types
class OrchestratorError(Exception):
    """Base exception for orchestrator errors."""

    pass


class RepositoryAccessError(OrchestratorError):
    """Error accessing repository."""

    pass


class TechStackAnalysisError(OrchestratorError):
    """Error during tech stack analysis."""

    pass


class YamlGenerationError(OrchestratorError):
    """Error during YAML generation."""

    pass


class TemplateNotFoundError(OrchestratorError):
    """Template not found in registry."""

    pass


class InvalidParameterError(OrchestratorError):
    """Invalid parameter provided."""

    pass
