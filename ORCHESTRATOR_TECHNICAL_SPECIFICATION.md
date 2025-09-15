# Orchestrator Agent Technical Specification

## Executive Summary

The Orchestrator Agent system is a sophisticated 2-agent architecture designed for automated tech stack analysis and YAML template generation. This system provides enterprise-ready capabilities for analyzing repositories across multiple Git providers and generating deployment configurations, CI/CD pipelines, and infrastructure templates.

## System Architecture

### Component Overview

```mermaid
graph TB
    subgraph "Orchestrator Agent System"
        OA[Orchestrator Agent]
        COORD[Coordinator]
        TSA[Tech Stack Analyzer]
        YGA[YAML Generator]

        subgraph "Supporting Components"
            RC[Repository Client]
            TR[Template Registry]
            MCP[MCP Integration]
            TYPES[Type Definitions]
        end

        subgraph "External Integrations"
            GITHUB[GitHub API]
            GITLAB[GitLab API]
            BITBUCKET[Bitbucket API]
            LLM[LLM Services]
        end
    end

    OA --> COORD
    COORD --> TSA
    COORD --> YGA
    TSA --> RC
    YGA --> TR
    COORD --> MCP
    RC --> GITHUB
    RC --> GITLAB
    RC --> BITBUCKET
    TSA --> LLM
    YGA --> LLM
```

### Data Flow Architecture

```mermaid
sequenceDiagram
    participant User
    participant OA as Orchestrator Agent
    participant COORD as Coordinator
    participant TSA as Tech Stack Analyzer
    participant YGA as YAML Generator
    participant RC as Repository Client
    participant TR as Template Registry

    User->>OA: Submit orchestration request
    OA->>COORD: Create workflow
    COORD->>TSA: Analyze repositories
    TSA->>RC: Access repository data
    RC-->>TSA: Repository information
    TSA-->>COORD: Analysis results
    COORD->>YGA: Generate YAML templates
    YGA->>TR: Load templates
    TR-->>YGA: Template definitions
    YGA-->>COORD: Generated YAML files
    COORD-->>OA: Workflow results
    OA-->>User: Complete results
```

## Core Components

### 1. Orchestrator Agent (`orchestrator_agent.py`)

**Purpose**: Main coordination agent that manages the entire workflow.

**Key Responsibilities**:
- Workflow orchestration and management
- Multi-repository processing coordination
- Progress tracking and status reporting
- Error handling and recovery
- Result aggregation and formatting

**Class Definition**:
```python
class OrchestratorAgent(Agent):
    """
    Multi-agent orchestrator for tech stack analysis and YAML generation.

    This agent coordinates between TechStackAnalyzerAgent and YamlGeneratorAgent
    to provide comprehensive repository analysis and template generation capabilities.
    """

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        super().__init__(config, llm_registry)
        self.coordinator = OrchestratorCoordinator(config, llm_registry)
        self.task_cache: dict[str, Any] = {}

    async def step(self, state: State) -> Action:
        """Execute one step of the orchestration workflow."""
        # Implementation details...
```

**Key Methods**:
- `step()`: Execute one workflow step
- `_parse_task()`: Parse incoming task requests
- `_create_workflow()`: Create workflow from task
- `_execute_workflow()`: Execute complete workflow
- `_format_results()`: Format final results

### 2. Coordinator (`coordinator.py`)

**Purpose**: Manages workflow execution and agent coordination.

**Key Responsibilities**:
- Workflow step execution
- Agent lifecycle management
- Inter-agent communication
- Resource management
- Error recovery and retry logic

**Class Definition**:
```python
class OrchestratorCoordinator:
    """
    Coordinates workflow execution between multiple agents.

    Manages the execution of complex workflows involving repository analysis
    and YAML generation with proper error handling and progress tracking.
    """

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        self.config = config
        self.llm_registry = llm_registry
        self.tech_analyzer = TechStackAnalyzerAgent(config, llm_registry)
        self.yaml_generator = YamlGeneratorAgent(config, llm_registry)
        self.mcp_integration = MCPIntegration()
        self.active_workflows: dict[str, OrchestrationWorkflow] = {}
```

**Workflow Management**:
- **Workflow Creation**: Dynamic workflow generation based on task requirements
- **Step Execution**: Sequential and parallel step execution
- **Progress Tracking**: Real-time progress monitoring
- **Error Handling**: Comprehensive error recovery mechanisms

### 3. Tech Stack Analyzer Agent (`tech_stack_analyzer.py`)

**Purpose**: Specialized agent for comprehensive repository analysis.

**Analysis Capabilities**:

#### Language Detection
- **Supported Languages**: Python, JavaScript, TypeScript, Java, Go, Rust, PHP, Ruby, C#, C++, Shell
- **Detection Methods**: File extension analysis, configuration file parsing, dependency analysis
- **Confidence Scoring**: Statistical confidence in language detection

#### Framework Identification
- **Web Frameworks**: React, Vue, Angular, Express, Django, Flask, Spring, Laravel, Rails
- **Mobile Frameworks**: React Native, Flutter, Ionic
- **Desktop Frameworks**: Electron, Tauri, Qt
- **Detection Methods**: Package.json analysis, requirements.txt parsing, build file inspection

#### Dependency Analysis
- **Package Managers**: npm, pip, composer, maven, gradle, cargo, go mod
- **Dependency Trees**: Full dependency resolution and analysis
- **Version Tracking**: Semantic version analysis and compatibility checking
- **Security Scanning**: Known vulnerability detection

#### Configuration Analysis
- **Environment Variables**: .env file parsing and variable extraction
- **Configuration Files**: JSON, YAML, TOML, INI file analysis
- **Database Configurations**: Connection string analysis and database type detection
- **Service Configurations**: Docker, Kubernetes, CI/CD configuration detection

**Class Definition**:
```python
class TechStackAnalyzerAgent:
    """
    Agent specialized in analyzing repository tech stacks.

    Provides comprehensive analysis of programming languages, frameworks,
    dependencies, and configuration patterns in software repositories.
    """

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        self.config = config
        self.llm_registry = llm_registry
        self.repo_client = RepositoryClient()
        self.analysis_cache: dict[str, TechStackAnalysis] = {}

        # Analysis patterns and rules
        self.language_patterns = {...}
        self.framework_patterns = {...}
        self.config_file_patterns = [...]
```

**Analysis Process**:
1. **Repository Access**: Clone or access repository content
2. **File System Analysis**: Scan directory structure and file types
3. **Configuration Parsing**: Parse configuration and dependency files
4. **Pattern Matching**: Apply detection patterns for languages and frameworks
5. **LLM Enhancement**: Use LLM for complex analysis and validation
6. **Result Compilation**: Generate comprehensive analysis report

### 4. YAML Generator Agent (`yaml_generator.py`)

**Purpose**: Specialized agent for generating YAML configuration templates.

**Generation Capabilities**:

#### Template Types
- **Kubernetes**: Deployments, Services, ConfigMaps, Secrets, Ingress
- **Helm Charts**: Complete chart structure with values and templates
- **CI/CD Pipelines**: GitHub Actions, GitLab CI, Jenkins, Azure DevOps
- **Docker Compose**: Multi-service application stacks
- **Infrastructure**: Terraform, Ansible playbooks
- **Monitoring**: Prometheus, Grafana configurations
- **Service Mesh**: Istio, Linkerd configurations

#### Parameter Extraction
- **Automatic Detection**: Extract parameters from tech stack analysis
- **Smart Defaults**: Intelligent default value generation
- **Validation**: Parameter type and constraint validation
- **Customization**: User-provided parameter overrides

#### Template Rendering
- **Jinja2 Engine**: Advanced template rendering with loops and conditionals
- **Multi-Document**: Support for multiple YAML documents in single file
- **Validation**: YAML syntax and schema validation
- **Optimization**: Template optimization for best practices

**Class Definition**:
```python
class YamlGeneratorAgent:
    """
    Agent specialized in generating YAML configurations from templates.

    Provides intelligent template selection, parameter extraction,
    and YAML generation based on repository analysis results.
    """

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        self.config = config
        self.llm_registry = llm_registry
        self.template_registry = TemplateRegistry()
        self.generation_cache: dict[str, YamlGenerationResult] = {}
```

**Generation Process**:
1. **Template Selection**: Choose appropriate templates based on analysis
2. **Parameter Extraction**: Extract parameters from tech stack analysis
3. **Template Loading**: Load and validate template definitions
4. **Parameter Validation**: Validate parameters against template requirements
5. **Template Rendering**: Render templates with extracted parameters
6. **Post-Processing**: Validate and optimize generated YAML
7. **Result Packaging**: Package results with metadata and documentation

### 5. Repository Client (`repository_client.py`)

**Purpose**: Unified client for accessing multiple Git repository providers.

**Supported Providers**:
- **GitHub**: Public and private repositories, GitHub Enterprise
- **GitLab**: GitLab.com and self-hosted instances
- **Bitbucket**: Bitbucket Cloud and Server
- **Azure DevOps**: Azure Repos integration

**Authentication Methods**:
- **Personal Access Tokens**: Standard token-based authentication
- **OAuth**: OAuth 2.0 flow for user authentication
- **SSH Keys**: SSH key-based authentication for Git operations
- **App Authentication**: GitHub App and GitLab App authentication

**Capabilities**:
- **Repository Information**: Metadata, statistics, and configuration
- **File Access**: Individual file content retrieval
- **Directory Listing**: Recursive directory structure analysis
- **Branch Management**: Branch listing and switching
- **Clone Operations**: Repository cloning and local access

**Class Definition**:
```python
class RepositoryClient:
    """
    Client for interacting with various Git repository providers.

    Provides unified interface for accessing repositories across
    GitHub, GitLab, Bitbucket, and other Git hosting platforms.
    """

    def __init__(self):
        self.github_token = os.getenv('GITHUB_TOKEN')
        self.gitlab_token = os.getenv('GITLAB_TOKEN')
        self.bitbucket_token = os.getenv('BITBUCKET_TOKEN')
        self.session: Optional[aiohttp.ClientSession] = None
```

### 6. Template Registry (`template_registry.py`)

**Purpose**: Centralized management of YAML templates and their metadata.

**Template Structure**:
```yaml
# Template metadata
name: "Kubernetes Deployment"
description: "Standard Kubernetes deployment with service"
version: "1.0.0"
author: "OpenHands"
tags: ["kubernetes", "deployment", "service"]

# Parameter definitions
parameters:
  project_name:
    type: string
    required: true
    description: "Name of the project"
    pattern: "^[a-z0-9-]+$"

  image_name:
    type: string
    required: true
    description: "Docker image name"

  replicas:
    type: integer
    required: false
    default: 3
    minimum: 1
    maximum: 100

# Template content (Jinja2)
template: |
  apiVersion: apps/v1
  kind: Deployment
  metadata:
    name: {{ project_name }}
    labels:
      app: {{ project_name }}
  spec:
    replicas: {{ replicas }}
    selector:
      matchLabels:
        app: {{ project_name }}
    template:
      metadata:
        labels:
          app: {{ project_name }}
      spec:
        containers:
        - name: {{ project_name }}
          image: {{ image_name }}
          ports:
          - containerPort: {{ port | default(8080) }}
```

**Built-in Templates**:

1. **Kubernetes Deployment** (`kubernetes_deployment.yaml`)
   - Standard deployment with service
   - ConfigMap and Secret support
   - Ingress configuration
   - Resource limits and requests

2. **Helm Chart** (`helm_chart.yaml`)
   - Complete chart structure
   - Values.yaml generation
   - Template organization
   - Chart.yaml metadata

3. **GitHub Actions** (`github_actions.yaml`)
   - CI/CD pipeline with testing
   - Multi-environment deployment
   - Security scanning
   - Artifact management

4. **GitLab CI** (`gitlab_ci.yaml`)
   - Pipeline stages and jobs
   - Docker image building
   - Testing and deployment
   - Environment management

5. **Docker Compose** (`docker_compose.yaml`)
   - Multi-service applications
   - Network configuration
   - Volume management
   - Environment variables

6. **Terraform** (`terraform.yaml`)
   - Infrastructure as code
   - Provider configuration
   - Resource definitions
   - Variable management

7. **Ansible Playbook** (`ansible_playbook.yaml`)
   - Configuration management
   - Task organization
   - Handler definitions
   - Variable templating

### 7. MCP Integration (`mcp_integration.py`)

**Purpose**: Integration with Model Context Protocol for external data enrichment.

**Capabilities**:
- **External Data Sources**: Integration with external APIs and databases
- **Context Enrichment**: Additional context for analysis and generation
- **Real-time Data**: Live data integration for dynamic templates
- **Custom Protocols**: Support for custom MCP implementations

**Integration Points**:
- **Repository Analysis**: Enrich analysis with external metadata
- **Template Generation**: Dynamic template parameters from external sources
- **Validation**: External validation services
- **Monitoring**: Integration with monitoring and alerting systems

## Type Definitions (`types.py`)

### Core Data Structures

#### OrchestratorTask
```python
@dataclass
class OrchestratorTask:
    """Represents a task for the orchestrator agent."""
    task_type: str
    repositories: Union[list[str], str] = 'all_accessible'
    template_types: list[str] = field(default_factory=list)
    parameters: dict[str, Any] = field(default_factory=dict)
    options: dict[str, Any] = field(default_factory=dict)
```

#### TechStackAnalysis
```python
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
```

#### YamlGenerationResult
```python
@dataclass
class YamlGenerationResult:
    """Result of YAML generation process."""
    template_type: str
    files: list[GeneratedFile] = field(default_factory=list)
    parameters_used: dict[str, Any] = field(default_factory=dict)
    generation_timestamp: Optional[str] = None
    success: bool = True
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
```

#### OrchestrationWorkflow
```python
@dataclass
class OrchestrationWorkflow:
    """Represents an orchestration workflow."""
    workflow_id: str
    task: OrchestratorTask
    steps: list[WorkflowStep] = field(default_factory=list)
    status: str = 'created'
    created_at: Optional[str] = None
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    results: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    progress: float = 0.0
```

## API Specification

### REST Endpoints

#### POST /api/orchestrator/analyze
**Purpose**: Start repository analysis workflow

**Request Body**:
```json
{
  "repositories": ["owner/repo1", "owner/repo2"],
  "options": {
    "include_dependencies": true,
    "security_scan": true,
    "deep_analysis": false
  }
}
```

**Response**:
```json
{
  "workflow_id": "uuid-string",
  "status": "started",
  "estimated_duration": 300,
  "repositories_count": 2
}
```

#### GET /api/orchestrator/status/{workflow_id}
**Purpose**: Get workflow status and progress

**Response**:
```json
{
  "workflow_id": "uuid-string",
  "status": "running",
  "progress": 0.65,
  "current_step": "analyzing_repository_2",
  "estimated_remaining": 120,
  "steps_completed": 3,
  "steps_total": 5
}
```

#### GET /api/orchestrator/results/{workflow_id}
**Purpose**: Get workflow results

**Response**:
```json
{
  "workflow_id": "uuid-string",
  "status": "completed",
  "results": {
    "analyses": [
      {
        "repository": "owner/repo1",
        "languages": ["python", "javascript"],
        "frameworks": ["django", "react"],
        "confidence_score": 0.95
      }
    ],
    "yaml_files": [
      {
        "template_type": "kubernetes",
        "filename": "deployment.yaml",
        "content": "apiVersion: apps/v1\n..."
      }
    ]
  }
}
```

#### POST /api/orchestrator/generate
**Purpose**: Generate YAML templates from analysis

**Request Body**:
```json
{
  "analysis_results": [...],
  "template_types": ["kubernetes", "github_actions"],
  "parameters": {
    "project_name": "my-app",
    "environment": "production"
  }
}
```

### WebSocket Events

#### orchestrator.workflow.started
```json
{
  "event": "orchestrator.workflow.started",
  "data": {
    "workflow_id": "uuid-string",
    "repositories": ["owner/repo1"]
  }
}
```

#### orchestrator.workflow.progress
```json
{
  "event": "orchestrator.workflow.progress",
  "data": {
    "workflow_id": "uuid-string",
    "progress": 0.45,
    "current_step": "analyzing_dependencies"
  }
}
```

#### orchestrator.workflow.completed
```json
{
  "event": "orchestrator.workflow.completed",
  "data": {
    "workflow_id": "uuid-string",
    "results": {...}
  }
}
```

## Performance Specifications

### Scalability Targets
- **Concurrent Workflows**: Support 100+ concurrent workflows
- **Repository Size**: Handle repositories up to 10GB
- **Analysis Time**: Complete analysis within 5 minutes for typical repositories
- **Template Generation**: Generate templates within 30 seconds

### Resource Requirements
- **Memory**: 2GB base + 500MB per concurrent workflow
- **CPU**: 2 cores minimum, scales with concurrent workflows
- **Storage**: 10GB for template cache and temporary files
- **Network**: Stable internet connection for repository access

### Caching Strategy
- **Analysis Results**: Cache for 24 hours with invalidation on repository changes
- **Template Registry**: In-memory cache with periodic refresh
- **Repository Metadata**: Cache for 1 hour with ETag validation
- **LLM Responses**: Cache common analysis patterns for 7 days

## Security Considerations

### Authentication & Authorization
- **Token Management**: Secure storage and rotation of API tokens
- **Access Control**: Repository-level access validation
- **Rate Limiting**: API rate limiting to prevent abuse
- **Audit Logging**: Comprehensive logging of all operations

### Data Protection
- **Encryption**: Encrypt sensitive data at rest and in transit
- **Secret Detection**: Scan for and redact secrets in analysis
- **Data Retention**: Configurable data retention policies
- **Privacy**: Respect repository privacy settings

### Sandboxing
- **Isolated Execution**: Run analysis in isolated containers
- **Resource Limits**: CPU, memory, and network limits
- **File System**: Read-only access to repository content
- **Network Isolation**: Restricted network access during analysis

## Error Handling & Recovery

### Error Categories
1. **Repository Access Errors**: Authentication, network, or permission issues
2. **Analysis Errors**: Parsing failures, unsupported formats
3. **Template Errors**: Invalid templates, parameter validation failures
4. **System Errors**: Resource exhaustion, service unavailability

### Recovery Strategies
- **Retry Logic**: Exponential backoff for transient failures
- **Graceful Degradation**: Partial results when possible
- **Fallback Mechanisms**: Alternative analysis methods
- **Circuit Breakers**: Prevent cascade failures

### Monitoring & Alerting
- **Health Checks**: Regular system health monitoring
- **Performance Metrics**: Response time, throughput, error rates
- **Resource Monitoring**: CPU, memory, disk usage
- **Alert Thresholds**: Configurable alerting for critical issues

## Deployment Architecture

### Container Configuration
```dockerfile
FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY openhands/ /app/openhands/
WORKDIR /app

# Set environment variables
ENV PYTHONPATH=/app
ENV ORCHESTRATOR_CACHE_DIR=/tmp/orchestrator_cache

# Create cache directory
RUN mkdir -p $ORCHESTRATOR_CACHE_DIR

# Run application
CMD ["python", "-m", "openhands.server"]
```

### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: openhands-orchestrator
spec:
  replicas: 3
  selector:
    matchLabels:
      app: openhands-orchestrator
  template:
    metadata:
      labels:
        app: openhands-orchestrator
    spec:
      containers:
      - name: orchestrator
        image: openhands/orchestrator:latest
        ports:
        - containerPort: 8000
        env:
        - name: GITHUB_TOKEN
          valueFrom:
            secretKeyRef:
              name: git-tokens
              key: github-token
        resources:
          requests:
            memory: "2Gi"
            cpu: "1000m"
          limits:
            memory: "4Gi"
            cpu: "2000m"
        volumeMounts:
        - name: cache-volume
          mountPath: /tmp/orchestrator_cache
      volumes:
      - name: cache-volume
        emptyDir:
          sizeLimit: 10Gi
```

## Future Enhancements

### Planned Features
1. **Multi-Language Support**: Expand language detection capabilities
2. **Custom Templates**: User-defined template creation and sharing
3. **Integration Marketplace**: Third-party integration ecosystem
4. **Advanced Analytics**: Detailed repository insights and trends
5. **Collaborative Features**: Team-based workflow management

### Extensibility Points
- **Plugin Architecture**: Support for custom analysis plugins
- **Template Marketplace**: Community-contributed templates
- **Custom Providers**: Support for additional Git providers
- **Webhook Integration**: Real-time repository change notifications
- **API Extensions**: Custom API endpoints for specialized use cases

## Conclusion

The Orchestrator Agent system represents a comprehensive solution for automated tech stack analysis and YAML template generation. With its modular architecture, enterprise-grade security, and extensive customization capabilities, it provides a solid foundation for DevOps automation and infrastructure management within the OpenHands platform.

The system's design emphasizes scalability, reliability, and extensibility, making it suitable for both individual developers and large enterprise deployments. The comprehensive API, robust error handling, and detailed monitoring capabilities ensure production-ready operation in demanding environments.
