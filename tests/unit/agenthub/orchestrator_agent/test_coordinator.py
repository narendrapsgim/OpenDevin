"""
Tests for OrchestratorCoordinator
"""

from datetime import datetime
from unittest.mock import Mock, patch

import pytest

from openhands.agenthub.orchestrator_agent.coordinator import OrchestratorCoordinator
from openhands.agenthub.orchestrator_agent.types import (
    RepositoryInfo,
    TechStackAnalysis,
    WorkflowStep,
    YamlGenerationResult,
)
from openhands.core.config import AgentConfig
from openhands.llm.llm_registry import LLMRegistry


@pytest.fixture
def mock_config():
    """Create a mock AgentConfig instance."""
    return AgentConfig()


@pytest.fixture
def mock_llm_registry():
    """Create a mock LLMRegistry instance."""
    registry = Mock(spec=LLMRegistry)
    registry.get_llm = Mock()
    return registry


@pytest.fixture
def coordinator(mock_config, mock_llm_registry):
    """Create an OrchestratorCoordinator instance."""
    return OrchestratorCoordinator(mock_config, mock_llm_registry)


@pytest.fixture
def sample_repository():
    """Create a sample repository info."""
    return RepositoryInfo(
        name='test-repo',
        full_name='user/test-repo',
        description='Test repository',
        private=False,
        url='https://github.com/user/test-repo',
        default_branch='main',
        language='Python',
        size_kb=1024,
        created_at='2023-01-01T00:00:00Z',
        updated_at='2023-12-01T00:00:00Z',
    )


@pytest.fixture
def sample_analysis():
    """Create a sample tech stack analysis."""
    return TechStackAnalysis(
        project_name='test-repo',
        languages=['python'],
        frameworks=['django'],
        dependencies=['django==4.2.0'],
        build_tools=['pip'],
        detected_ports=[8000],
        environment_variables={'DEBUG': 'True'},
        secrets_detected=False,
        database_technologies=['postgresql'],
        cloud_services=[],
        container_technologies=['docker'],
        ci_cd_tools=['github_actions'],
        testing_frameworks=['pytest'],
        documentation_files=['README.md'],
        license_type='MIT',
        repository_size_mb=1.0,
        last_commit_date='2023-12-01T00:00:00Z',
        main_branch='main',
        contributors_count=1,
    )


@pytest.mark.asyncio
async def test_create_workflow_success(coordinator):
    """Test successful workflow creation."""
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow description',
        user_id='test_user',
        repositories=['user/test-repo'],
        yaml_template_type='kubernetes',
        target_repository='user/test-repo',
    )

    assert workflow_id.startswith('workflow_')
    assert workflow_id in coordinator.active_workflows
    assert workflow_id in coordinator.workflow_contexts

    workflow = coordinator.active_workflows[workflow_id]
    assert workflow.name == 'Test Workflow'
    assert workflow.description == 'Test workflow description'
    assert workflow.status == 'created'
    assert len(workflow.steps) > 0


@pytest.mark.asyncio
async def test_create_workflow_steps(coordinator):
    """Test workflow step creation."""
    steps = await coordinator._create_workflow_steps(
        repositories=['user/test-repo'],
        yaml_template_type='kubernetes',
        yaml_template_content=None,
        target_repository='user/test-repo',
        parameters={},
    )

    assert len(steps) == 6  # Expected number of steps

    step_ids = [step.step_id for step in steps]
    assert 'repo_discovery' in step_ids
    assert 'tech_analysis' in step_ids
    assert 'mcp_enrichment' in step_ids
    assert 'parameter_extraction' in step_ids
    assert 'yaml_generation' in step_ids
    assert 'repo_integration' in step_ids


@pytest.mark.asyncio
async def test_execute_workflow_success(
    coordinator, sample_repository, sample_analysis
):
    """Test successful workflow execution."""
    # Create workflow
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
        yaml_template_type='kubernetes',
        target_repository='user/test-repo',
    )

    # Mock the tech analyzer and yaml generator
    with (
        patch.object(
            coordinator.tech_analyzer, 'get_accessible_repositories'
        ) as mock_get_repos,
        patch.object(
            coordinator.tech_analyzer.repo_client, 'get_repository_info'
        ) as mock_get_info,
        patch.object(coordinator.tech_analyzer, 'analyze_repository') as mock_analyze,
        patch.object(coordinator.yaml_generator, 'generate_yaml') as mock_generate,
        patch.object(
            coordinator.mcp_integration, 'enrich_analysis_data'
        ) as mock_enrich,
    ):
        # Setup mocks
        mock_get_repos.return_value = ['user/test-repo']
        mock_get_info.return_value = sample_repository
        mock_analyze.return_value = sample_analysis
        mock_generate.return_value = YamlGenerationResult(
            success=True,
            generated_files=[],
            template_type='kubernetes',
            parameters_used={},
            generation_timestamp=datetime.now().isoformat(),
        )
        mock_enrich.return_value = {'user/test-repo': {}}

        # Execute workflow
        workflow = await coordinator.execute_workflow(workflow_id)

        assert workflow.status == 'completed'
        assert workflow.started_at is not None
        assert workflow.completed_at is not None
        assert workflow.total_duration_seconds is not None


@pytest.mark.asyncio
async def test_execute_workflow_step_failure(coordinator):
    """Test workflow execution with step failure."""
    # Create workflow
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
        yaml_template_type='kubernetes',
    )

    # Mock failure in tech analyzer
    with patch.object(
        coordinator.tech_analyzer, 'get_accessible_repositories'
    ) as mock_get_repos:
        mock_get_repos.side_effect = Exception('Repository access failed')

        # Execute workflow
        workflow = await coordinator.execute_workflow(workflow_id)

        assert workflow.status == 'failed'
        assert len(coordinator.workflow_contexts[workflow_id].error_messages) > 0


@pytest.mark.asyncio
async def test_get_workflow_status(coordinator):
    """Test getting workflow status."""
    # Create workflow
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    status = await coordinator.get_workflow_status(workflow_id)

    assert status['workflow_id'] == workflow_id
    assert status['name'] == 'Test Workflow'
    assert status['status'] == 'created'
    assert status['progress_percentage'] == 0
    assert status['total_steps'] > 0


@pytest.mark.asyncio
async def test_get_workflow_results(coordinator, sample_repository, sample_analysis):
    """Test getting workflow results."""
    # Create workflow
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    # Add some mock results to context
    context = coordinator.workflow_contexts[workflow_id]
    context.repositories = [sample_repository]
    context.analysis_results['user/test-repo'] = sample_analysis
    context.generation_results['user/test-repo'] = YamlGenerationResult(
        success=True,
        generated_files=[],
        template_type='kubernetes',
        parameters_used={},
        generation_timestamp=datetime.now().isoformat(),
    )

    results = await coordinator.get_workflow_results(workflow_id)

    assert results['workflow_id'] == workflow_id
    assert 'analysis_results' in results
    assert 'generation_results' in results
    assert 'repositories' in results
    assert len(results['repositories']) == 1


@pytest.mark.asyncio
async def test_cancel_workflow(coordinator):
    """Test workflow cancellation."""
    # Create workflow
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    # Set workflow to running
    workflow = coordinator.active_workflows[workflow_id]
    workflow.status = 'running'

    # Cancel workflow
    cancelled = await coordinator.cancel_workflow(workflow_id)

    assert cancelled is True
    assert workflow.status == 'cancelled'
    assert workflow.completed_at is not None


@pytest.mark.asyncio
async def test_execute_tech_analyzer_step_repo_discovery(
    coordinator, sample_repository
):
    """Test tech analyzer step execution for repository discovery."""
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    context = coordinator.workflow_contexts[workflow_id]
    step = WorkflowStep(
        step_id='repo_discovery',
        name='Repository Discovery',
        description='Test step',
        agent='tech_stack_analyzer',
        input_data={'repositories': ['user/test-repo']},
    )

    with patch.object(
        coordinator.tech_analyzer.repo_client, 'get_repository_info'
    ) as mock_get_info:
        mock_get_info.return_value = sample_repository

        await coordinator._execute_tech_analyzer_step(step, context)

        assert len(context.repositories) == 1
        assert context.repositories[0].name == 'test-repo'


@pytest.mark.asyncio
async def test_execute_tech_analyzer_step_analysis(
    coordinator, sample_repository, sample_analysis
):
    """Test tech analyzer step execution for repository analysis."""
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    context = coordinator.workflow_contexts[workflow_id]
    context.repositories = [sample_repository]

    step = WorkflowStep(
        step_id='tech_analysis',
        name='Tech Stack Analysis',
        description='Test step',
        agent='tech_stack_analyzer',
        input_data={},
    )

    with patch.object(coordinator.tech_analyzer, 'analyze_repository') as mock_analyze:
        mock_analyze.return_value = sample_analysis

        await coordinator._execute_tech_analyzer_step(step, context)

        assert 'user/test-repo' in context.analysis_results
        assert context.analysis_results['user/test-repo'].project_name == 'test-repo'


@pytest.mark.asyncio
async def test_execute_yaml_generator_step(coordinator):
    """Test YAML generator step execution."""
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    context = coordinator.workflow_contexts[workflow_id]
    step = WorkflowStep(
        step_id='yaml_generation',
        name='YAML Generation',
        description='Test step',
        agent='yaml_generator',
        input_data={
            'template_type': 'kubernetes',
            'target_repository': 'user/test-repo',
            'parameters': {},
        },
    )

    with patch.object(coordinator.yaml_generator, 'generate_yaml') as mock_generate:
        mock_generate.return_value = YamlGenerationResult(
            success=True,
            generated_files=[],
            template_type='kubernetes',
            parameters_used={},
            generation_timestamp=datetime.now().isoformat(),
        )

        await coordinator._execute_yaml_generator_step(step, context)

        assert 'user/test-repo' in context.generation_results
        assert context.generation_results['user/test-repo'].success is True


@pytest.mark.asyncio
async def test_execute_mcp_step(coordinator):
    """Test MCP integration step execution."""
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    context = coordinator.workflow_contexts[workflow_id]
    step = WorkflowStep(
        step_id='mcp_enrichment',
        name='MCP Enrichment',
        description='Test step',
        agent='mcp_integration',
        input_data={'template_type': 'kubernetes', 'repositories': ['user/test-repo']},
    )

    with patch.object(
        coordinator.mcp_integration, 'enrich_analysis_data'
    ) as mock_enrich:
        mock_enrich.return_value = {'user/test-repo': {'enriched': True}}

        await coordinator._execute_mcp_step(step, context)

        assert step.output_data is not None
        assert 'enriched_repositories' in step.output_data


@pytest.mark.asyncio
async def test_list_active_workflows(coordinator):
    """Test listing active workflows."""
    # Create multiple workflows
    await coordinator.create_workflow(
        workflow_name='Workflow 1',
        description='First workflow',
        user_id='user1',
        repositories=['repo1'],
    )

    await coordinator.create_workflow(
        workflow_name='Workflow 2',
        description='Second workflow',
        user_id='user2',
        repositories=['repo2'],
    )

    # List all workflows
    all_workflows = await coordinator.list_active_workflows()
    assert len(all_workflows) == 2

    # List workflows for specific user
    user1_workflows = await coordinator.list_active_workflows(user_id='user1')
    assert len(user1_workflows) == 1
    assert user1_workflows[0]['name'] == 'Workflow 1'


@pytest.mark.asyncio
async def test_cleanup_completed_workflows(coordinator):
    """Test cleanup of completed workflows."""
    # Create workflow
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['user/test-repo'],
    )

    # Mark as completed with old timestamp
    workflow = coordinator.active_workflows[workflow_id]
    workflow.status = 'completed'
    workflow.completed_at = '2023-01-01T00:00:00Z'  # Old timestamp

    # Cleanup workflows
    cleaned_count = await coordinator.cleanup_completed_workflows(max_age_hours=1)

    assert cleaned_count == 1
    assert workflow_id not in coordinator.active_workflows
    assert workflow_id not in coordinator.workflow_contexts


@pytest.mark.asyncio
async def test_workflow_error_handling(coordinator):
    """Test error handling in workflow execution."""
    workflow_id = await coordinator.create_workflow(
        workflow_name='Test Workflow',
        description='Test workflow',
        user_id='test_user',
        repositories=['nonexistent/repo'],
    )

    with patch.object(
        coordinator.tech_analyzer, 'get_accessible_repositories'
    ) as mock_get_repos:
        mock_get_repos.side_effect = Exception('Network error')

        with pytest.raises(Exception, match='Workflow execution failed'):
            await coordinator.execute_workflow(workflow_id)

        workflow = coordinator.active_workflows[workflow_id]
        assert workflow.status == 'failed'
