# Orchestrator Agent System

The Orchestrator Agent System is a comprehensive 2-agent architecture designed for enterprise-ready tech stack analysis and YAML template generation. This system provides scalable, automated solutions for analyzing repositories and generating deployment configurations.

## Architecture Overview

The system consists of two specialized agents coordinated by a central orchestrator:

1. **Agent 1: Tech Stack Analyzer** - Analyzes repositories to extract technical parameters
2. **Agent 2: YAML Generator** - Generates YAML templates with repository-specific values
3. **Orchestrator Coordinator** - Manages workflows and coordinates agent interactions

## Features

### Tech Stack Analysis
- **Multi-platform Repository Access**: GitHub, GitLab, Bitbucket support
- **Language Detection**: Automatic detection of programming languages
- **Framework Identification**: Recognition of popular frameworks and libraries
- **Dependency Analysis**: Extraction of project dependencies
- **Infrastructure Detection**: Ports, databases, containers, CI/CD tools
- **Security Scanning**: Detection of potential secrets and vulnerabilities
- **Environment Analysis**: Environment variables and configuration detection

### YAML Template Generation
- **Pre-built Templates**: 11+ enterprise-ready templates
  - Kubernetes Deployments
  - Helm Charts
  - GitHub Actions CI/CD
  - GitLab CI/CD
  - Docker Compose
  - KeepHQ Workflows
  - Backstage Catalog
  - Terraform Infrastructure
  - Ansible Playbooks
- **Custom Templates**: Support for user-defined Jinja2 templates
- **Parameter Extraction**: Automatic parameter extraction from analysis
- **Template Validation**: YAML syntax and structure validation
- **Multi-document Support**: Generation of multiple related files

### Enterprise Features
- **Workflow Management**: Complete workflow orchestration and monitoring
- **MCP Integration**: External data source enrichment
- **Scalable Architecture**: Designed for high-volume enterprise use
- **Error Handling**: Comprehensive error handling and recovery
- **Audit Trail**: Complete workflow execution tracking
- **Security**: Built-in security scanning and best practices

## Quick Start

### Basic Usage

```python
from openhands.agenthub.orchestrator_agent import OrchestratorAgent
from openhands.llm.llm import LLM

# Initialize the orchestrator
llm = LLM(model="gpt-4")
orchestrator = OrchestratorAgent(llm)

# Create and execute a workflow
workflow_id = await orchestrator.create_workflow(
    workflow_name="Deploy MyApp",
    description="Generate Kubernetes deployment for MyApp",
    user_id="user123",
    repositories=["myorg/myapp"],
    yaml_template_type="kubernetes",
    target_repository="myorg/myapp"
)

# Execute the workflow
result = await orchestrator.execute_workflow(workflow_id)
print(f"Workflow completed: {result.status}")
```

### Using Individual Agents

```python
from openhands.agenthub.orchestrator_agent import TechStackAnalyzerAgent, YamlGeneratorAgent

# Tech Stack Analysis
analyzer = TechStackAnalyzerAgent(llm)
analysis = await analyzer.analyze_repository("myorg/myapp")
print(f"Languages: {analysis.languages}")
print(f"Frameworks: {analysis.frameworks}")

# YAML Generation
generator = YamlGeneratorAgent(llm)
request = YamlGenerationRequest(
    template_type="kubernetes",
    target_repository="myorg/myapp",
    parameters={
        "app_name": "myapp",
        "image_name": "myapp:latest",
        "replicas": 3
    }
)
result = await generator.generate_yaml(request)
print(f"Generated {len(result.generated_files)} files")
```

## Configuration

### Environment Variables

```bash
# Repository Access
GITHUB_TOKEN=your_github_token
GITLAB_TOKEN=your_gitlab_token
BITBUCKET_TOKEN=your_bitbucket_token

# MCP Integration
MCP_ENABLED=true
MCP_ENDPOINTS=["http://localhost:8080/mcp"]

# Template Registry
TEMPLATE_REGISTRY_PATH=/path/to/templates
CUSTOM_TEMPLATES_ENABLED=true
```

### Agent Configuration

```python
from openhands.agenthub.orchestrator_agent.types import OrchestratorConfig

config = OrchestratorConfig(
    max_concurrent_workflows=10,
    workflow_timeout_minutes=30,
    enable_mcp_integration=True,
    template_validation_enabled=True,
    security_scanning_enabled=True
)
```

## API Reference

### OrchestratorCoordinator

The main coordinator class that manages workflows and agent interactions.

#### Methods

##### `create_workflow(workflow_name, description, user_id, **kwargs) -> str`

Creates a new orchestration workflow.

**Parameters:**
- `workflow_name` (str): Name of the workflow
- `description` (str): Workflow description
- `user_id` (str): User identifier
- `repositories` (List[str] | str): Repositories to analyze
- `yaml_template_type` (str, optional): Template type to generate
- `yaml_template_content` (str, optional): Custom template content
- `target_repository` (str, optional): Target repository for generation
- `parameters` (Dict[str, Any], optional): Additional parameters

**Returns:** Workflow ID (str)

##### `execute_workflow(workflow_id: str) -> OrchestrationWorkflow`

Executes an orchestration workflow.

**Parameters:**
- `workflow_id` (str): Workflow identifier

**Returns:** Updated workflow with results

##### `get_workflow_status(workflow_id: str) -> Dict[str, Any]`

Gets workflow status and progress information.

##### `get_workflow_results(workflow_id: str) -> Dict[str, Any]`

Gets workflow execution results including analysis and generated files.

##### `cancel_workflow(workflow_id: str) -> bool`

Cancels a running workflow.

### TechStackAnalyzerAgent

Specialized agent for repository analysis and tech stack detection.

#### Methods

##### `analyze_repository(repository_name: str) -> TechStackAnalysis`

Analyzes a repository and extracts technical information.

**Parameters:**
- `repository_name` (str): Repository name (e.g., "owner/repo")

**Returns:** TechStackAnalysis object with detected technologies

##### `get_accessible_repositories() -> List[str]`

Gets list of repositories accessible to the current user.

**Returns:** List of repository names

### YamlGeneratorAgent

Specialized agent for YAML template generation.

#### Methods

##### `generate_yaml(request: YamlGenerationRequest) -> YamlGenerationResult`

Generates YAML files from templates and parameters.

**Parameters:**
- `request` (YamlGenerationRequest): Generation request with template and parameters

**Returns:** YamlGenerationResult with generated files

##### `validate_template(template_content: str, template_type: str) -> Dict[str, Any]`

Validates a YAML template for syntax and structure.

## Data Models

### TechStackAnalysis

```python
@dataclass
class TechStackAnalysis:
    project_name: str
    languages: List[str]
    frameworks: List[str]
    dependencies: List[str]
    build_tools: List[str]
    detected_ports: List[int]
    environment_variables: Dict[str, str]
    secrets_detected: bool
    database_technologies: List[str]
    cloud_services: List[str]
    container_technologies: List[str]
    ci_cd_tools: List[str]
    testing_frameworks: List[str]
    documentation_files: List[str]
    license_type: Optional[str]
    repository_size_mb: float
    last_commit_date: Optional[str]
    main_branch: str
    contributors_count: int
```

### YamlGenerationRequest

```python
@dataclass
class YamlGenerationRequest:
    template_type: str
    target_repository: str
    template_content: Optional[str] = None
    parameters: Dict[str, Any] = field(default_factory=dict)
```

### YamlGenerationResult

```python
@dataclass
class YamlGenerationResult:
    success: bool
    generated_files: List[GeneratedFile]
    error_message: Optional[str] = None
    template_type: str = ""
    parameters_used: Dict[str, Any] = field(default_factory=dict)
    generation_timestamp: str = ""
```

## Templates

### Built-in Templates

The system includes 11+ pre-built templates for common deployment scenarios:

#### Kubernetes Deployment
- Deployment and Service manifests
- ConfigMap and Secret resources
- Ingress configuration
- Resource limits and requests

#### Helm Chart
- Chart.yaml and values.yaml
- Template files for Kubernetes resources
- Helper templates and functions

#### GitHub Actions CI/CD
- Multi-language build pipelines
- Docker image building
- Deployment workflows
- Security scanning

#### GitLab CI/CD
- Pipeline configuration
- Multi-stage builds
- Environment deployments
- Artifact management

#### Docker Compose
- Multi-service applications
- Database integration
- Volume management
- Network configuration

### Custom Templates

Create custom templates using Jinja2 syntax:

```yaml
# custom-template.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ app_name }}
  labels:
    app: {{ app_name }}
spec:
  replicas: {{ replicas | default(3) }}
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
        - containerPort: {{ container_port | default(8080) }}
        env:
        {% for key, value in env_vars.items() %}
        - name: {{ key }}
          value: "{{ value }}"
        {% endfor %}
```

## Frontend Integration

The system includes React components for web interface integration:

### OrchestratorPanel

Main interface component for workflow management:

```tsx
import { OrchestratorPanel } from '@/components/orchestrator';

function App() {
  return (
    <OrchestratorPanel
      onWorkflowStart={(workflowId) => console.log('Started:', workflowId)}
      onWorkflowComplete={(workflowId, results) => console.log('Completed:', results)}
    />
  );
}
```

### Component Features

- **Repository Selection**: Multi-platform repository browser
- **Template Configuration**: Visual template editor and parameter configuration
- **Workflow Progress**: Real-time progress monitoring
- **Results Display**: Analysis results and generated file viewer
- **File Management**: Download, copy, and preview generated files

## Testing

Run the test suite:

```bash
# Run all orchestrator tests
pytest tests/unit/agenthub/orchestrator_agent/

# Run specific test files
pytest tests/unit/agenthub/orchestrator_agent/test_tech_stack_analyzer.py
pytest tests/unit/agenthub/orchestrator_agent/test_yaml_generator.py
pytest tests/unit/agenthub/orchestrator_agent/test_coordinator.py

# Run with coverage
pytest --cov=openhands.agenthub.orchestrator_agent tests/unit/agenthub/orchestrator_agent/
```

## Error Handling

The system includes comprehensive error handling:

### Common Error Types

- **Repository Access Errors**: Invalid tokens, private repositories
- **Template Errors**: Invalid syntax, missing parameters
- **Network Errors**: API timeouts, connection failures
- **Validation Errors**: Invalid YAML, missing required fields

### Error Recovery

- Automatic retry for transient failures
- Graceful degradation for partial failures
- Detailed error reporting and logging
- Workflow state preservation

## Security Considerations

### Secret Detection

The system automatically scans for:
- API keys and tokens
- Database credentials
- Private keys and certificates
- Hardcoded passwords

### Best Practices

- Use environment variables for sensitive data
- Enable secret scanning in CI/CD pipelines
- Regular security audits of generated configurations
- Principle of least privilege for repository access

## Performance Optimization

### Caching

- Repository metadata caching
- Template compilation caching
- Analysis result caching

### Concurrency

- Parallel repository analysis
- Asynchronous workflow execution
- Rate limiting for API calls

### Resource Management

- Memory-efficient file processing
- Streaming for large repositories
- Cleanup of temporary resources

## Monitoring and Observability

### Metrics

- Workflow execution times
- Success/failure rates
- Repository analysis performance
- Template generation statistics

### Logging

- Structured logging with correlation IDs
- Error tracking and alerting
- Performance monitoring
- Audit trail for compliance

## Contributing

### Development Setup

1. Clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up environment variables
4. Run tests: `pytest`

### Adding New Templates

1. Create template file in `templates/` directory
2. Define parameters in template metadata
3. Add template to registry
4. Write tests for template
5. Update documentation

### Adding New Analyzers

1. Implement analyzer in `analyzers/` directory
2. Register analyzer with tech stack analyzer
3. Add tests for analyzer
4. Update analysis result types

## Troubleshooting

### Common Issues

**Repository Access Denied**
- Check token permissions
- Verify repository visibility
- Ensure token hasn't expired

**Template Generation Fails**
- Validate template syntax
- Check required parameters
- Review error logs

**Workflow Timeout**
- Increase timeout settings
- Check network connectivity
- Monitor resource usage

### Debug Mode

Enable debug logging:

```python
import logging
logging.getLogger('openhands.agenthub.orchestrator_agent').setLevel(logging.DEBUG)
```

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review existing issues and discussions
