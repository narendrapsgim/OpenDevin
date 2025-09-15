"""
Tests for YamlGeneratorAgent
"""

from unittest.mock import Mock, patch

import pytest

from openhands.agenthub.orchestrator_agent.types import (
    TechStackAnalysis,
    YamlGenerationRequest,
    YamlGenerationResult,
)
from openhands.agenthub.orchestrator_agent.yaml_generator import YamlGeneratorAgent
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
def generator(mock_config, mock_llm_registry):
    """Create a YamlGeneratorAgent instance."""
    return YamlGeneratorAgent(mock_config, mock_llm_registry)


@pytest.fixture
def sample_analysis():
    """Create a sample tech stack analysis."""
    return TechStackAnalysis(
        project_name='test-app',
        languages=['python', 'javascript'],
        frameworks=['django', 'react'],
        dependencies=['django==4.2.0', 'react@18.0.0'],
        build_tools=['pip', 'npm'],
        detected_ports=[8000, 3000],
        environment_variables={'DEBUG': 'True', 'PORT': '8000'},
        secrets_detected=False,
        database_technologies=['postgresql'],
        cloud_services=[],
        container_technologies=['docker'],
        ci_cd_tools=['github_actions'],
        testing_frameworks=['pytest', 'jest'],
        documentation_files=['README.md'],
        license_type='MIT',
        repository_size_mb=10.5,
        last_commit_date='2023-12-01T00:00:00Z',
        main_branch='main',
        contributors_count=3,
    )


@pytest.mark.asyncio
async def test_generate_yaml_kubernetes_success(generator, sample_analysis):
    """Test successful Kubernetes YAML generation."""
    request = YamlGenerationRequest(
        template_type='kubernetes',
        target_repository='test/repo',
        parameters={
            'app_name': 'test-app',
            'image_name': 'test-app:latest',
            'replicas': 3,
            'container_port': 8000,
            'service_port': 80,
        },
    )

    with patch.object(generator.template_registry, 'get_template') as mock_get_template:
        mock_get_template.return_value = {
            'content': """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ app_name }}
spec:
  replicas: {{ replicas }}
  selector:
    matchLabels:
      app: {{ app_name }}
  template:
    metadata:
      labels:
        app: {{ app_name }}
    spec:
      containers:
      - name: {{ app_name }}
        image: {{ image_name }}
        ports:
        - containerPort: {{ container_port }}
---
apiVersion: v1
kind: Service
metadata:
  name: {{ app_name }}-service
spec:
  selector:
    app: {{ app_name }}
  ports:
  - port: {{ service_port }}
    targetPort: {{ container_port }}
  type: LoadBalancer
            """.strip(),
            'parameters': [
                {'name': 'app_name', 'type': 'string', 'required': True},
                {'name': 'image_name', 'type': 'string', 'required': True},
                {'name': 'replicas', 'type': 'number', 'required': False, 'default': 3},
                {
                    'name': 'container_port',
                    'type': 'number',
                    'required': False,
                    'default': 8080,
                },
                {
                    'name': 'service_port',
                    'type': 'number',
                    'required': False,
                    'default': 80,
                },
            ],
        }

        result = await generator.generate_yaml(request)

        assert isinstance(result, YamlGenerationResult)
        assert result.success is True
        assert len(result.generated_files) == 1
        assert result.generated_files[0].filename == 'kubernetes-deployment.yaml'
        assert 'test-app' in result.generated_files[0].content
        assert 'replicas: 3' in result.generated_files[0].content


@pytest.mark.asyncio
async def test_generate_yaml_helm_success(generator):
    """Test successful Helm chart generation."""
    request = YamlGenerationRequest(
        template_type='helm',
        target_repository='test/repo',
        parameters={
            'chart_name': 'test-app',
            'image_repository': 'test-app',
            'service_port': 80,
        },
    )

    with patch.object(generator.template_registry, 'get_template') as mock_get_template:
        mock_get_template.return_value = {
            'content': """
# Chart.yaml
apiVersion: v2
name: {{ chart_name }}
description: A Helm chart for {{ chart_name }}
version: 0.1.0
appVersion: "1.0"

---
# values.yaml
image:
  repository: {{ image_repository }}
  tag: latest
  pullPolicy: IfNotPresent

service:
  type: ClusterIP
  port: {{ service_port }}

replicaCount: 1
            """.strip(),
            'parameters': [
                {'name': 'chart_name', 'type': 'string', 'required': True},
                {'name': 'image_repository', 'type': 'string', 'required': True},
                {
                    'name': 'service_port',
                    'type': 'number',
                    'required': False,
                    'default': 80,
                },
            ],
        }

        result = await generator.generate_yaml(request)

        assert result.success is True
        assert len(result.generated_files) == 2
        filenames = [f.filename for f in result.generated_files]
        assert 'Chart.yaml' in filenames
        assert 'values.yaml' in filenames


@pytest.mark.asyncio
async def test_generate_yaml_github_actions_success(generator):
    """Test successful GitHub Actions workflow generation."""
    request = YamlGenerationRequest(
        template_type='github_actions',
        target_repository='test/repo',
        parameters={
            'languages': ['python', 'javascript'],
            'build_tools': ['pip', 'npm'],
            'docker_build': True,
        },
    )

    with patch.object(generator.template_registry, 'get_template') as mock_get_template:
        mock_get_template.return_value = {
            'content': """
name: CI/CD Pipeline

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  test:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v3

    {% for language in languages %}
    {% if language == 'python' %}
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.9'

    - name: Install Python dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
    {% endif %}

    {% if language == 'javascript' %}
    - name: Set up Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18'

    - name: Install Node.js dependencies
      run: npm ci
    {% endif %}
    {% endfor %}

    {% if docker_build %}
    - name: Build Docker image
      run: docker build -t test-app .
    {% endif %}
            """.strip(),
            'parameters': [
                {'name': 'languages', 'type': 'array', 'required': True},
                {'name': 'build_tools', 'type': 'array', 'required': False},
                {
                    'name': 'docker_build',
                    'type': 'boolean',
                    'required': False,
                    'default': False,
                },
            ],
        }

        result = await generator.generate_yaml(request)

        assert result.success is True
        assert len(result.generated_files) == 1
        assert result.generated_files[0].filename == '.github/workflows/ci.yml'
        assert 'Set up Python' in result.generated_files[0].content
        assert 'Set up Node.js' in result.generated_files[0].content
        assert 'Build Docker image' in result.generated_files[0].content


@pytest.mark.asyncio
async def test_generate_yaml_custom_template(generator):
    """Test YAML generation with custom template."""
    custom_template = """
apiVersion: v1
kind: ConfigMap
metadata:
  name: {{ app_name }}-config
data:
  database_url: {{ database_url }}
  debug: "{{ debug }}"
"""

    request = YamlGenerationRequest(
        template_type='custom',
        target_repository='test/repo',
        template_content=custom_template,
        parameters={
            'app_name': 'my-app',
            'database_url': 'postgres://localhost:5432/mydb',
            'debug': 'false',
        },
    )

    result = await generator.generate_yaml(request)

    assert result.success is True
    assert len(result.generated_files) == 1
    assert result.generated_files[0].filename == 'custom-template.yaml'
    assert 'my-app-config' in result.generated_files[0].content
    assert 'postgres://localhost:5432/mydb' in result.generated_files[0].content


@pytest.mark.asyncio
async def test_extract_parameters_from_analysis(generator, sample_analysis):
    """Test parameter extraction from tech stack analysis."""
    parameters = generator._extract_parameters_from_analysis(
        sample_analysis, 'kubernetes'
    )

    expected_parameters = {
        'app_name': 'test-app',
        'languages': ['python', 'javascript'],
        'frameworks': ['django', 'react'],
        'detected_ports': [8000, 3000],
        'container_port': 8000,
        'service_port': 80,
        'database_type': 'postgresql',
        'env_vars': {'DEBUG': 'True', 'PORT': '8000'},
        'build_tools': ['pip', 'npm'],
        'testing_frameworks': ['pytest', 'jest'],
    }

    assert parameters['app_name'] == expected_parameters['app_name']
    assert parameters['languages'] == expected_parameters['languages']
    assert parameters['frameworks'] == expected_parameters['frameworks']
    assert parameters['detected_ports'] == expected_parameters['detected_ports']
    assert parameters['container_port'] == expected_parameters['container_port']


@pytest.mark.asyncio
async def test_validate_parameters_success(generator):
    """Test successful parameter validation."""
    template_params = [
        {'name': 'app_name', 'type': 'string', 'required': True},
        {'name': 'replicas', 'type': 'number', 'required': False, 'default': 3},
        {'name': 'debug', 'type': 'boolean', 'required': False, 'default': False},
    ]

    provided_params = {'app_name': 'test-app', 'replicas': 5, 'debug': True}

    is_valid, errors = generator._validate_parameters(template_params, provided_params)

    assert is_valid is True
    assert len(errors) == 0


@pytest.mark.asyncio
async def test_validate_parameters_missing_required(generator):
    """Test parameter validation with missing required parameter."""
    template_params = [
        {'name': 'app_name', 'type': 'string', 'required': True},
        {'name': 'image_name', 'type': 'string', 'required': True},
    ]

    provided_params = {
        'app_name': 'test-app'
        # Missing required image_name
    }

    is_valid, errors = generator._validate_parameters(template_params, provided_params)

    assert is_valid is False
    assert len(errors) == 1
    assert 'image_name' in errors[0]


@pytest.mark.asyncio
async def test_validate_parameters_wrong_type(generator):
    """Test parameter validation with wrong parameter type."""
    template_params = [
        {'name': 'replicas', 'type': 'number', 'required': True},
        {'name': 'debug', 'type': 'boolean', 'required': True},
    ]

    provided_params = {'replicas': 'not_a_number', 'debug': 'not_a_boolean'}

    is_valid, errors = generator._validate_parameters(template_params, provided_params)

    assert is_valid is False
    assert len(errors) == 2


@pytest.mark.asyncio
async def test_render_template_success(generator):
    """Test successful template rendering."""
    template_content = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ app_name }}
spec:
  replicas: {{ replicas }}
  selector:
    matchLabels:
      app: {{ app_name }}
"""

    parameters = {'app_name': 'my-app', 'replicas': 3}

    rendered = generator._render_template(template_content, parameters)

    assert 'name: my-app' in rendered
    assert 'replicas: 3' in rendered
    assert 'app: my-app' in rendered


@pytest.mark.asyncio
async def test_render_template_with_loops(generator):
    """Test template rendering with loops."""
    template_content = """
env:
{% for key, value in env_vars.items() %}
  - name: {{ key }}
    value: "{{ value }}"
{% endfor %}
"""

    parameters = {
        'env_vars': {
            'DEBUG': 'true',
            'PORT': '8000',
            'DATABASE_URL': 'postgres://localhost:5432/db',
        }
    }

    rendered = generator._render_template(template_content, parameters)

    assert 'name: DEBUG' in rendered
    assert 'value: "true"' in rendered
    assert 'name: PORT' in rendered
    assert 'value: "8000"' in rendered


@pytest.mark.asyncio
async def test_generate_yaml_error_handling(generator):
    """Test error handling in YAML generation."""
    request = YamlGenerationRequest(
        template_type='nonexistent', target_repository='test/repo', parameters={}
    )

    with patch.object(generator.template_registry, 'get_template') as mock_get_template:
        mock_get_template.side_effect = Exception('Template not found')

        result = await generator.generate_yaml(request)

        assert result.success is False
        assert 'Template not found' in result.error_message
        assert len(result.generated_files) == 0


@pytest.mark.asyncio
async def test_split_multi_document_yaml(generator):
    """Test splitting multi-document YAML."""
    multi_doc_yaml = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: app
---
apiVersion: v1
kind: Service
metadata:
  name: app-service
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: app-config
"""

    documents = generator._split_multi_document_yaml(multi_doc_yaml)

    assert len(documents) == 3
    assert 'kind: Deployment' in documents[0]
    assert 'kind: Service' in documents[1]
    assert 'kind: ConfigMap' in documents[2]


@pytest.mark.asyncio
async def test_determine_filename_kubernetes(generator):
    """Test filename determination for Kubernetes resources."""
    yaml_content = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: my-app
"""

    filename = generator._determine_filename(yaml_content, 'kubernetes')
    assert filename == 'my-app-deployment.yaml'


@pytest.mark.asyncio
async def test_determine_filename_github_actions(generator):
    """Test filename determination for GitHub Actions."""
    yaml_content = """
name: CI Pipeline
on: [push, pull_request]
"""

    filename = generator._determine_filename(yaml_content, 'github_actions')
    assert filename == '.github/workflows/ci.yml'


@pytest.mark.asyncio
async def test_determine_filename_docker_compose(generator):
    """Test filename determination for Docker Compose."""
    yaml_content = """
version: '3.8'
services:
  app:
    image: nginx
"""

    filename = generator._determine_filename(yaml_content, 'docker_compose')
    assert filename == 'docker-compose.yml'
