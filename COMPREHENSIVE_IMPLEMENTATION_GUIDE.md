# OpenHands Comprehensive Implementation Guide

## Repository Overview

OpenHands is an advanced AI-powered software engineering platform that enables autonomous code development, debugging, and deployment. This document provides a comprehensive analysis of the repository structure and implementation details for the 2-agent orchestrator system.

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Core Components](#core-components)
3. [Orchestrator System](#orchestrator-system)
4. [Integration Points](#integration-points)
5. [Development Patterns](#development-patterns)
6. [Adding New Features](#adding-new-features)
7. [Testing Strategy](#testing-strategy)
8. [Deployment Considerations](#deployment-considerations)

## Architecture Overview

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        OpenHands Platform                       │
├─────────────────────────────────────────────────────────────────┤
│  Frontend (React/TypeScript)                                   │
│  ├── Components (UI/UX)                                        │
│  ├── State Management (Redux)                                  │
│  ├── API Layer (TanStack Query)                               │
│  └── Routing (React Router)                                   │
├─────────────────────────────────────────────────────────────────┤
│  Backend (Python/FastAPI)                                      │
│  ├── Server (FastAPI)                                         │
│  ├── Agent Hub                                                │
│  │   ├── CodeAct Agent                                        │
│  │   ├── Browsing Agent                                       │
│  │   ├── Orchestrator Agent ⭐                               │
│  │   └── Other Specialized Agents                            │
│  ├── Runtime System                                           │
│  ├── Memory Management                                        │
│  ├── LLM Integration                                          │
│  └── Storage Layer                                            │
├─────────────────────────────────────────────────────────────────┤
│  Infrastructure                                                │
│  ├── Docker Containers                                        │
│  ├── Runtime Environments                                     │
│  ├── Security Layer                                           │
│  └── Monitoring & Logging                                     │
└─────────────────────────────────────────────────────────────────┘
```

### Key Design Principles

1. **Modular Architecture**: Each component is self-contained with clear interfaces
2. **Agent-Based System**: Specialized agents handle specific tasks
3. **Event-Driven Communication**: Actions and observations flow through event streams
4. **Scalable Runtime**: Support for local, remote, and containerized execution
5. **Enterprise-Ready**: Security, monitoring, and multi-tenancy support

## Core Components

### 1. Agent Hub (`openhands/agenthub/`)

The Agent Hub is the central registry for all AI agents in the system:

- **CodeAct Agent**: General-purpose coding agent
- **Browsing Agent**: Web interaction and scraping
- **Orchestrator Agent**: Multi-agent coordination (NEW)
- **Visual Browsing Agent**: GUI interaction
- **Readonly Agent**: Safe read-only operations

### 2. Controller (`openhands/controller/`)

Manages agent lifecycle and execution:

- **Agent Controller**: Orchestrates agent interactions
- **State Management**: Maintains conversation and execution state
- **Action Parser**: Processes agent actions and responses

### 3. Runtime System (`openhands/runtime/`)

Provides execution environments:

- **Local Runtime**: Direct local execution
- **Docker Runtime**: Containerized execution
- **Remote Runtime**: Cloud-based execution
- **E2B Runtime**: Specialized secure runtime

### 4. LLM Integration (`openhands/llm/`)

Handles language model interactions:

- **LLM Registry**: Model management and selection
- **Async LLM**: Non-blocking model calls
- **Model Features**: Capability detection and optimization

### 5. Memory System (`openhands/memory/`)

Manages conversation history and context:

- **Conversation Memory**: Persistent chat history
- **Condenser**: Context compression for token limits
- **Memory Views**: Different perspectives on conversation data

### 6. Server (`openhands/server/`)

FastAPI-based backend server:

- **Routes**: API endpoint definitions
- **Session Management**: User session handling
- **WebSocket Support**: Real-time communication
- **Authentication**: User auth and authorization

### 7. Frontend (`frontend/`)

React-based user interface:

- **Components**: Reusable UI components
- **State Management**: Redux for global state
- **API Layer**: TanStack Query for data fetching
- **Routing**: React Router for navigation

## Orchestrator System

### Overview

The Orchestrator Agent system implements a sophisticated 2-agent architecture for tech stack analysis and YAML generation. This system is designed to be scalable, enterprise-ready, and easily extensible.

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    Orchestrator Agent                           │
├─────────────────────────────────────────────────────────────────┤
│  Coordinator                                                    │
│  ├── Workflow Management                                        │
│  ├── Step Execution                                            │
│  ├── Error Handling                                            │
│  └── Progress Tracking                                         │
├─────────────────────────────────────────────────────────────────┤
│  Agent 1: Tech Stack Analyzer                                  │
│  ├── Repository Access                                         │
│  ├── Language Detection                                        │
│  ├── Framework Analysis                                        │
│  ├── Dependency Mapping                                        │
│  └── Configuration Analysis                                    │
├─────────────────────────────────────────────────────────────────┤
│  Agent 2: YAML Generator                                       │
│  ├── Template Registry                                         │
│  ├── Parameter Extraction                                      │
│  ├── Template Rendering                                        │
│  └── Multi-Document Support                                    │
├─────────────────────────────────────────────────────────────────┤
│  Supporting Components                                          │
│  ├── Repository Client (GitHub/GitLab/Bitbucket)              │
│  ├── MCP Integration                                           │
│  ├── Template Registry                                         │
│  └── Type Definitions                                          │
└─────────────────────────────────────────────────────────────────┘
```

### Key Components

#### 1. Orchestrator Agent (`orchestrator_agent.py`)

Main agent that coordinates the entire workflow:

```python
class OrchestratorAgent(Agent):
    """
    Multi-agent orchestrator for tech stack analysis and YAML generation.

    Coordinates between TechStackAnalyzerAgent and YamlGeneratorAgent
    to provide comprehensive repository analysis and template generation.
    """
```

**Key Features:**
- Workflow orchestration
- Multi-repository support
- Progress tracking
- Error recovery
- Result aggregation

#### 2. Tech Stack Analyzer Agent (`tech_stack_analyzer.py`)

Specialized agent for repository analysis:

```python
class TechStackAnalyzerAgent:
    """
    Agent specialized in analyzing repository tech stacks.

    Capabilities:
    - Language detection
    - Framework identification
    - Dependency analysis
    - Configuration parsing
    - Security scanning
    """
```

**Analysis Capabilities:**
- **Languages**: Python, JavaScript, TypeScript, Java, Go, Rust, PHP, Ruby, C#, C++
- **Frameworks**: React, Vue, Angular, Django, Flask, Spring, Express, Laravel, Rails
- **Databases**: PostgreSQL, MySQL, MongoDB, Redis, SQLite
- **Tools**: Docker, Kubernetes, Terraform, Ansible
- **CI/CD**: GitHub Actions, GitLab CI, Jenkins, CircleCI

#### 3. YAML Generator Agent (`yaml_generator.py`)

Specialized agent for template generation:

```python
class YamlGeneratorAgent:
    """
    Agent specialized in generating YAML configurations.

    Capabilities:
    - Template selection
    - Parameter extraction
    - Dynamic rendering
    - Multi-document generation
    """
```

**Template Types:**
- **Kubernetes**: Deployments, Services, ConfigMaps, Secrets
- **Helm**: Charts with values and templates
- **CI/CD**: GitHub Actions, GitLab CI, Jenkins pipelines
- **Docker Compose**: Multi-service applications
- **Infrastructure**: Terraform, Ansible playbooks

#### 4. Repository Client (`repository_client.py`)

Unified client for accessing different Git providers:

```python
class RepositoryClient:
    """
    Client for interacting with various Git repository providers.

    Supports:
    - GitHub (public and private repositories)
    - GitLab (public and private repositories)
    - Bitbucket (basic support)
    - Generic Git repositories
    """
```

#### 5. Template Registry (`template_registry.py`)

Centralized template management:

```python
class TemplateRegistry:
    """
    Registry for managing YAML templates.

    Features:
    - Template discovery
    - Parameter validation
    - Jinja2 rendering
    - Multi-document support
    """
```

**Built-in Templates:**
1. **Kubernetes Deployment** - Standard K8s deployment with service
2. **Helm Chart** - Complete Helm chart structure
3. **GitHub Actions** - CI/CD pipeline with testing and deployment
4. **GitLab CI** - GitLab CI/CD pipeline
5. **Docker Compose** - Multi-service application stack
6. **Terraform** - Infrastructure as code
7. **Ansible Playbook** - Configuration management
8. **Keep HQ** - Alert management configuration
9. **Backstage** - Service catalog entry
10. **Jenkins Pipeline** - Declarative pipeline
11. **Azure DevOps** - Azure Pipelines configuration

### Data Flow

```
1. User Request
   ↓
2. Orchestrator Agent
   ├── Parse request
   ├── Create workflow
   └── Initialize agents
   ↓
3. Tech Stack Analyzer
   ├── Access repository
   ├── Analyze codebase
   ├── Extract metadata
   └── Generate analysis
   ↓
4. YAML Generator
   ├── Select templates
   ├── Extract parameters
   ├── Render templates
   └── Generate YAML files
   ↓
5. Result Aggregation
   ├── Combine results
   ├── Validate outputs
   └── Return to user
```

### Integration with OpenHands

#### Agent Registration

The orchestrator agent is automatically registered with the OpenHands agent hub:

```python
# openhands/agenthub/orchestrator_agent/register.py
from openhands.controller.agent import Agent
from .orchestrator_agent import OrchestratorAgent

def register():
    """Register the orchestrator agent with OpenHands."""
    return {
        'orchestrator': OrchestratorAgent,
    }
```

#### Frontend Integration

React components provide user interface:

```typescript
// frontend/src/components/orchestrator/
├── OrchestratorInterface.tsx      // Main interface
├── RepositorySelector.tsx         // Repository selection
├── TemplateSelector.tsx          // Template selection
├── AnalysisResults.tsx           // Analysis display
├── YamlOutput.tsx               // Generated YAML display
└── WorkflowProgress.tsx         // Progress tracking
```

#### API Integration

RESTful endpoints for orchestrator operations:

```python
# Backend API endpoints
POST /api/orchestrator/analyze     # Start analysis
GET  /api/orchestrator/status      # Check progress
GET  /api/orchestrator/results     # Get results
POST /api/orchestrator/generate    # Generate YAML
```

## Integration Points

### 1. Agent Hub Integration

The orchestrator agent integrates seamlessly with the existing agent hub:

- **Registration**: Automatic discovery and registration
- **Lifecycle**: Standard agent lifecycle management
- **Communication**: Event-based messaging with other agents
- **Configuration**: Standard agent configuration patterns

### 2. Runtime Integration

Supports all OpenHands runtime environments:

- **Local Runtime**: Direct execution on local machine
- **Docker Runtime**: Containerized execution for isolation
- **Remote Runtime**: Cloud-based execution for scalability
- **E2B Runtime**: Secure sandboxed execution

### 3. LLM Integration

Leverages OpenHands LLM infrastructure:

- **Model Selection**: Automatic model selection based on task
- **Token Management**: Efficient token usage and caching
- **Error Handling**: Robust error handling and retry logic
- **Performance**: Optimized for speed and accuracy

### 4. Memory Integration

Integrates with OpenHands memory system:

- **Conversation Memory**: Persistent workflow history
- **Context Management**: Efficient context compression
- **Caching**: Analysis result caching for performance

### 5. Security Integration

Follows OpenHands security patterns:

- **Access Control**: Repository access validation
- **Secret Management**: Secure handling of API tokens
- **Sandboxing**: Isolated execution environments
- **Audit Logging**: Comprehensive audit trails

## Development Patterns

### 1. Agent Development Pattern

When creating new agents in OpenHands:

```python
from openhands.controller.agent import Agent
from openhands.core.config import AgentConfig
from openhands.llm.llm_registry import LLMRegistry

class MyAgent(Agent):
    """Custom agent implementation."""

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        super().__init__(config, llm_registry)
        # Initialize agent-specific components

    async def step(self, state):
        """Execute one step of the agent."""
        # Implement agent logic
        pass
```

### 2. Event Handling Pattern

OpenHands uses event-driven architecture:

```python
from openhands.events.action import Action
from openhands.events.observation import Observation

# Actions represent what the agent wants to do
action = Action(action_type="run", args={"command": "ls -la"})

# Observations represent the results
observation = Observation(observation_type="run", content="file listing...")
```

### 3. Configuration Pattern

Standard configuration management:

```python
from openhands.core.config import AgentConfig, LLMConfig

# Agent configuration
config = AgentConfig(
    agent_name="my_agent",
    max_iterations=100,
    llm_config=LLMConfig(
        model="gpt-4",
        temperature=0.1
    )
)
```

### 4. Error Handling Pattern

Robust error handling throughout:

```python
from openhands.core.exceptions import OpenHandsError

try:
    result = await agent.execute_task(task)
except OpenHandsError as e:
    logger.error(f"Agent execution failed: {e}")
    # Handle error appropriately
```

### 5. Testing Pattern

Comprehensive testing strategy:

```python
import pytest
from unittest.mock import Mock, AsyncMock

@pytest.fixture
def mock_config():
    return AgentConfig()

@pytest.fixture
def mock_llm_registry():
    registry = Mock()
    registry.get_llm = Mock()
    return registry

@pytest.mark.asyncio
async def test_agent_functionality(mock_config, mock_llm_registry):
    agent = MyAgent(mock_config, mock_llm_registry)
    result = await agent.execute_task("test task")
    assert result is not None
```

## Adding New Features

### 1. Adding New Agent Types

To add a new agent to the orchestrator system:

1. **Create Agent Class**:
```python
# openhands/agenthub/orchestrator_agent/my_new_agent.py
class MyNewAgent:
    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        self.config = config
        self.llm_registry = llm_registry

    async def execute_task(self, task_data):
        # Implement agent logic
        pass
```

2. **Update Coordinator**:
```python
# Add to coordinator.py
from .my_new_agent import MyNewAgent

class OrchestratorCoordinator:
    def __init__(self, config, llm_registry):
        # ... existing code ...
        self.my_new_agent = MyNewAgent(config, llm_registry)
```

3. **Add Workflow Step**:
```python
async def _execute_my_new_step(self, step: WorkflowStep) -> dict[str, Any]:
    """Execute my new agent step."""
    result = await self.my_new_agent.execute_task(step.parameters)
    return {"status": "completed", "result": result}
```

### 2. Adding New Template Types

To add new YAML templates:

1. **Create Template File**:
```yaml
# openhands/agenthub/orchestrator_agent/templates/my_template.yaml
apiVersion: v1
kind: MyResource
metadata:
  name: {{ project_name }}
spec:
  # Template content with Jinja2 variables
```

2. **Update Template Registry**:
```python
# Add to template_registry.py
BUILTIN_TEMPLATES = {
    # ... existing templates ...
    'my_template': {
        'name': 'My Template',
        'description': 'Template for my use case',
        'file': 'my_template.yaml',
        'parameters': {
            'project_name': {'type': 'string', 'required': True},
            # ... other parameters
        }
    }
}
```

### 3. Adding New Repository Providers

To support additional Git providers:

1. **Extend Repository Client**:
```python
# Add to repository_client.py
async def _get_my_provider_repo_info(self, owner: str, repo: str) -> RepositoryInfo:
    """Get repository info from my provider."""
    # Implement provider-specific logic
    pass
```

2. **Update Provider Enum**:
```python
# Add to types.py
class RepositoryProvider(Enum):
    # ... existing providers ...
    MY_PROVIDER = 'my_provider'
```

### 4. Adding Frontend Components

To add new UI components:

1. **Create Component**:
```typescript
// frontend/src/components/orchestrator/MyComponent.tsx
import React from 'react';

export const MyComponent: React.FC = () => {
  return (
    <div>
      {/* Component implementation */}
    </div>
  );
};
```

2. **Add to Main Interface**:
```typescript
// Update OrchestratorInterface.tsx
import { MyComponent } from './MyComponent';

// Add component to render method
```

### 5. Adding API Endpoints

To add new backend endpoints:

1. **Create Route Handler**:
```python
# openhands/server/routes/orchestrator.py
@router.post("/my-endpoint")
async def my_endpoint(request: MyRequest):
    # Implement endpoint logic
    return {"result": "success"}
```

2. **Update API Types**:
```typescript
// frontend/src/api/open-hands.types.ts
export interface MyRequest {
  // Request type definition
}

export interface MyResponse {
  // Response type definition
}
```

## Testing Strategy

### 1. Unit Tests

Comprehensive unit test coverage:

```python
# tests/unit/agenthub/orchestrator_agent/
├── test_orchestrator_agent.py      # Main agent tests
├── test_tech_stack_analyzer.py     # Analyzer tests
├── test_yaml_generator.py          # Generator tests
├── test_coordinator.py             # Coordinator tests
├── test_repository_client.py       # Repository client tests
├── test_template_registry.py       # Template registry tests
└── test_mcp_integration.py         # MCP integration tests
```

### 2. Integration Tests

End-to-end workflow testing:

```python
@pytest.mark.asyncio
async def test_full_orchestrator_workflow():
    """Test complete orchestrator workflow."""
    # Setup
    orchestrator = OrchestratorAgent(config, llm_registry)

    # Execute workflow
    result = await orchestrator.execute_workflow({
        'repositories': ['test/repo'],
        'templates': ['kubernetes']
    })

    # Verify results
    assert result['status'] == 'completed'
    assert 'analysis' in result
    assert 'yaml_files' in result
```

### 3. Frontend Tests

React component testing:

```typescript
// frontend/__tests__/orchestrator/
├── OrchestratorInterface.test.tsx
├── RepositorySelector.test.tsx
├── TemplateSelector.test.tsx
└── AnalysisResults.test.tsx
```

### 4. API Tests

Backend API testing:

```python
def test_orchestrator_api_endpoints():
    """Test orchestrator API endpoints."""
    # Test analysis endpoint
    response = client.post("/api/orchestrator/analyze", json={
        "repositories": ["test/repo"]
    })
    assert response.status_code == 200
```

## Deployment Considerations

### 1. Docker Configuration

The orchestrator system is fully containerized:

```dockerfile
# Dockerfile includes orchestrator dependencies
FROM python:3.12-slim

# Install orchestrator requirements
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy orchestrator code
COPY openhands/agenthub/orchestrator_agent/ /app/orchestrator_agent/
```

### 2. Environment Variables

Required environment variables:

```bash
# Repository access tokens
GITHUB_TOKEN=your_github_token
GITLAB_TOKEN=your_gitlab_token
BITBUCKET_TOKEN=your_bitbucket_token

# LLM configuration
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_anthropic_key

# Runtime configuration
RUNTIME=docker
SANDBOX_TYPE=ssh
```

### 3. Scaling Considerations

The orchestrator system is designed for horizontal scaling:

- **Stateless Design**: No persistent state in agents
- **Async Operations**: Non-blocking I/O throughout
- **Resource Isolation**: Containerized execution
- **Load Balancing**: Multiple orchestrator instances

### 4. Security Considerations

Enterprise-grade security features:

- **Token Management**: Secure storage of API tokens
- **Access Control**: Repository access validation
- **Audit Logging**: Comprehensive operation logging
- **Sandboxing**: Isolated execution environments

### 5. Monitoring and Observability

Built-in monitoring capabilities:

- **Metrics Collection**: Performance and usage metrics
- **Error Tracking**: Comprehensive error reporting
- **Progress Tracking**: Real-time workflow progress
- **Resource Monitoring**: CPU, memory, and I/O tracking

## Conclusion

The OpenHands orchestrator system represents a sophisticated implementation of multi-agent coordination for tech stack analysis and YAML generation. The system is designed with enterprise requirements in mind, providing:

- **Scalability**: Horizontal scaling support
- **Extensibility**: Easy addition of new agents and templates
- **Reliability**: Robust error handling and recovery
- **Security**: Enterprise-grade security features
- **Maintainability**: Clean architecture and comprehensive testing

This implementation guide provides the foundation for understanding and extending the orchestrator system within the broader OpenHands platform.

## References

- [OpenHands Documentation](https://docs.all-hands.dev/)
- [Agent Development Guide](IMPLEMENTATION_GUIDE.md)
- [Orchestrator Implementation Details](ORCHESTRATOR_IMPLEMENTATION.md)
- [Contributing Guidelines](CONTRIBUTING.md)
