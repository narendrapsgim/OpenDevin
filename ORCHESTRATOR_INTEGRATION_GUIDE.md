# Orchestrator Integration Guide

## Overview

This document provides comprehensive documentation on how the Orchestrator Agent system integrates with all existing OpenHands components. The orchestrator is designed to work seamlessly within the OpenHands ecosystem while providing specialized multi-agent coordination capabilities.

## Table of Contents

1. [Integration Architecture](#integration-architecture)
2. [Agent Hub Integration](#agent-hub-integration)
3. [Controller Integration](#controller-integration)
4. [Runtime System Integration](#runtime-system-integration)
5. [LLM Integration](#llm-integration)
6. [Memory System Integration](#memory-system-integration)
7. [Server Integration](#server-integration)
8. [Frontend Integration](#frontend-integration)
9. [Storage Integration](#storage-integration)
10. [Security Integration](#security-integration)
11. [Event System Integration](#event-system-integration)
12. [Configuration Integration](#configuration-integration)

## Integration Architecture

### System-Wide Integration Map

```mermaid
graph TB
    subgraph "OpenHands Core"
        CONTROLLER[Agent Controller]
        RUNTIME[Runtime System]
        LLM[LLM Registry]
        MEMORY[Memory System]
        SERVER[Server]
        STORAGE[Storage]
        SECURITY[Security]
        EVENTS[Event System]
    end

    subgraph "Orchestrator Agent"
        OA[Orchestrator Agent]
        COORD[Coordinator]
        TSA[Tech Stack Analyzer]
        YGA[YAML Generator]
        RC[Repository Client]
        TR[Template Registry]
        MCP[MCP Integration]
    end

    subgraph "Frontend"
        UI[React UI]
        API[API Layer]
        STATE[State Management]
    end

    subgraph "External Services"
        GITHUB[GitHub API]
        GITLAB[GitLab API]
        BITBUCKET[Bitbucket API]
        LLMAPI[LLM APIs]
    end

    CONTROLLER --> OA
    OA --> COORD
    COORD --> TSA
    COORD --> YGA
    TSA --> RC
    YGA --> TR

    OA --> RUNTIME
    OA --> LLM
    OA --> MEMORY
    OA --> STORAGE
    OA --> SECURITY
    OA --> EVENTS

    SERVER --> OA
    UI --> API
    API --> SERVER

    RC --> GITHUB
    RC --> GITLAB
    RC --> BITBUCKET
    TSA --> LLMAPI
    YGA --> LLMAPI
```

### Integration Principles

1. **Loose Coupling**: Orchestrator components interact through well-defined interfaces
2. **Event-Driven**: Uses OpenHands event system for communication
3. **Configuration-Based**: Leverages OpenHands configuration system
4. **Security-First**: Integrates with OpenHands security framework
5. **Scalable**: Designed to work with OpenHands runtime scaling
6. **Observable**: Provides metrics and logging through OpenHands monitoring

## Agent Hub Integration

### Agent Registration

The orchestrator agent is registered with the OpenHands agent hub using the standard registration pattern:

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

### Agent Discovery

The orchestrator is automatically discovered by the agent hub through the registration system:

```python
# openhands/agenthub/__init__.py
def get_agent_cls(agent_name: str) -> Type[Agent]:
    """Get agent class by name."""
    # ... existing agent discovery logic ...

    # Orchestrator agent is included in discovery
    if agent_name == 'orchestrator':
        from .orchestrator_agent.register import register
        agents = register()
        return agents['orchestrator']
```

### Agent Lifecycle Management

The orchestrator follows the standard OpenHands agent lifecycle:

```python
class OrchestratorAgent(Agent):
    """Orchestrator agent following OpenHands patterns."""

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        """Initialize with standard OpenHands components."""
        super().__init__(config, llm_registry)

        # Initialize orchestrator-specific components
        self.coordinator = OrchestratorCoordinator(config, llm_registry)
        self.task_cache: dict[str, Any] = {}

        # Register with agent hub
        self._register_capabilities()

    async def step(self, state: State) -> Action:
        """Execute one step following OpenHands agent protocol."""
        try:
            # Parse incoming message
            task = self._parse_task(state.history[-1])

            # Execute orchestration workflow
            result = await self.coordinator.execute_workflow(task)

            # Return action with results
            return MessageAction(content=self._format_results(result))

        except Exception as e:
            logger.error(f"Orchestrator step failed: {e}")
            return MessageAction(content=f"Error: {str(e)}")

    def _register_capabilities(self):
        """Register orchestrator capabilities with agent hub."""
        self.capabilities = {
            'tech_stack_analysis': True,
            'yaml_generation': True,
            'multi_repository': True,
            'template_rendering': True,
            'workflow_orchestration': True
        }
```

## Controller Integration

### Agent Controller Interaction

The orchestrator integrates with the OpenHands agent controller for lifecycle management:

```python
# openhands/controller/agent_controller.py
class AgentController:
    """Enhanced to support orchestrator agent."""

    def __init__(self, agent: Agent, ...):
        # ... existing initialization ...

        # Special handling for orchestrator agent
        if isinstance(agent, OrchestratorAgent):
            self._setup_orchestrator_features(agent)

    def _setup_orchestrator_features(self, agent: OrchestratorAgent):
        """Setup orchestrator-specific features."""
        # Enable multi-step workflows
        self.enable_multi_step = True

        # Configure extended timeouts for analysis
        self.step_timeout = 300  # 5 minutes for complex analysis

        # Enable progress tracking
        self.enable_progress_tracking = True

    async def step(self, state: State) -> tuple[State, Action]:
        """Enhanced step method with orchestrator support."""
        if isinstance(self.agent, OrchestratorAgent):
            # Handle orchestrator-specific state management
            return await self._orchestrator_step(state)
        else:
            # Standard agent step
            return await self._standard_step(state)

    async def _orchestrator_step(self, state: State) -> tuple[State, Action]:
        """Handle orchestrator agent steps."""
        # Track workflow progress
        if hasattr(self.agent, 'get_workflow_progress'):
            progress = await self.agent.get_workflow_progress()
            state.metadata['workflow_progress'] = progress

        # Execute step with extended context
        action = await self.agent.step(state)

        # Update state with orchestrator results
        new_state = self._update_state_with_orchestrator_results(state, action)

        return new_state, action
```

### State Management Integration

The orchestrator integrates with OpenHands state management:

```python
# openhands/controller/state/state.py
@dataclass
class State:
    """Enhanced state with orchestrator support."""

    # ... existing fields ...

    # Orchestrator-specific fields
    workflow_id: Optional[str] = None
    workflow_status: Optional[str] = None
    workflow_progress: float = 0.0
    analysis_results: dict[str, Any] = field(default_factory=dict)
    generated_files: list[dict[str, Any]] = field(default_factory=list)

    def add_orchestrator_result(self, result: dict[str, Any]):
        """Add orchestrator result to state."""
        if 'analysis' in result:
            self.analysis_results.update(result['analysis'])

        if 'yaml_files' in result:
            self.generated_files.extend(result['yaml_files'])

        if 'workflow_id' in result:
            self.workflow_id = result['workflow_id']

        if 'status' in result:
            self.workflow_status = result['status']
```

## Runtime System Integration

### Runtime Environment Support

The orchestrator works with all OpenHands runtime environments:

```python
# openhands/agenthub/orchestrator_agent/runtime_integration.py
class OrchestratorRuntimeIntegration:
    """Integration with OpenHands runtime system."""

    def __init__(self, runtime: Runtime):
        self.runtime = runtime
        self.temp_dirs: list[str] = []

    async def setup_analysis_environment(self) -> str:
        """Setup environment for repository analysis."""
        # Create temporary directory in runtime
        temp_dir = await self.runtime.create_temp_directory()
        self.temp_dirs.append(temp_dir)

        # Install analysis tools
        await self._install_analysis_tools()

        return temp_dir

    async def _install_analysis_tools(self):
        """Install required analysis tools in runtime."""
        tools = [
            'git',
            'python3-pip',
            'nodejs',
            'npm',
            'docker',
            'kubectl'
        ]

        for tool in tools:
            try:
                # Check if tool is available
                result = await self.runtime.run_command(f'which {tool}')
                if result.exit_code != 0:
                    # Install tool if not available
                    await self._install_tool(tool)
            except Exception as e:
                logger.warning(f"Failed to check/install {tool}: {e}")

    async def _install_tool(self, tool: str):
        """Install specific tool in runtime."""
        install_commands = {
            'git': 'apt-get update && apt-get install -y git',
            'python3-pip': 'apt-get update && apt-get install -y python3-pip',
            'nodejs': 'curl -fsSL https://deb.nodesource.com/setup_18.x | bash - && apt-get install -y nodejs',
            'docker': 'curl -fsSL https://get.docker.com | sh',
            'kubectl': 'curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl" && install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl'
        }

        if tool in install_commands:
            await self.runtime.run_command(install_commands[tool])

    async def clone_repository(self, repo_url: str, target_dir: str) -> str:
        """Clone repository in runtime environment."""
        clone_command = f'git clone {repo_url} {target_dir}'
        result = await self.runtime.run_command(clone_command)

        if result.exit_code != 0:
            raise RepositoryAccessError(f"Failed to clone repository: {result.stderr}")

        return target_dir

    async def cleanup(self):
        """Cleanup temporary directories."""
        for temp_dir in self.temp_dirs:
            try:
                await self.runtime.run_command(f'rm -rf {temp_dir}')
            except Exception as e:
                logger.warning(f"Failed to cleanup {temp_dir}: {e}")

        self.temp_dirs.clear()
```

### Docker Runtime Integration

Special integration with Docker runtime for containerized analysis:

```python
# openhands/agenthub/orchestrator_agent/docker_integration.py
class OrchestratorDockerIntegration:
    """Docker-specific integration for orchestrator."""

    def __init__(self, docker_runtime: DockerRuntime):
        self.docker_runtime = docker_runtime
        self.analysis_containers: list[str] = []

    async def create_analysis_container(self, repo_info: RepositoryInfo) -> str:
        """Create specialized container for repository analysis."""
        # Determine base image based on repository language
        base_image = self._select_base_image(repo_info)

        # Create container with analysis tools
        container_config = {
            'image': base_image,
            'working_dir': '/workspace',
            'volumes': {
                '/tmp/orchestrator': {'bind': '/workspace', 'mode': 'rw'}
            },
            'environment': {
                'PYTHONPATH': '/workspace',
                'NODE_PATH': '/workspace/node_modules'
            },
            'network_mode': 'bridge'
        }

        container_id = await self.docker_runtime.create_container(container_config)
        self.analysis_containers.append(container_id)

        # Install additional tools
        await self._setup_container_tools(container_id)

        return container_id

    def _select_base_image(self, repo_info: RepositoryInfo) -> str:
        """Select appropriate base image for analysis."""
        if repo_info.language:
            language_images = {
                'Python': 'python:3.11-slim',
                'JavaScript': 'node:18-slim',
                'TypeScript': 'node:18-slim',
                'Java': 'openjdk:17-slim',
                'Go': 'golang:1.21-alpine',
                'Rust': 'rust:1.70-slim',
                'PHP': 'php:8.2-cli',
                'Ruby': 'ruby:3.2-slim',
                'C#': 'mcr.microsoft.com/dotnet/sdk:7.0'
            }
            return language_images.get(repo_info.language, 'ubuntu:22.04')

        return 'ubuntu:22.04'

    async def _setup_container_tools(self, container_id: str):
        """Setup analysis tools in container."""
        setup_commands = [
            'apt-get update',
            'apt-get install -y git curl wget unzip',
            'apt-get install -y python3 python3-pip nodejs npm',
            'pip3 install bandit safety semgrep',
            'npm install -g audit-ci snyk'
        ]

        for command in setup_commands:
            try:
                await self.docker_runtime.exec_command(container_id, command)
            except Exception as e:
                logger.warning(f"Failed to run setup command '{command}': {e}")

    async def cleanup_containers(self):
        """Cleanup analysis containers."""
        for container_id in self.analysis_containers:
            try:
                await self.docker_runtime.remove_container(container_id)
            except Exception as e:
                logger.warning(f"Failed to cleanup container {container_id}: {e}")

        self.analysis_containers.clear()
```

## LLM Integration

### LLM Registry Integration

The orchestrator integrates with the OpenHands LLM registry:

```python
# openhands/agenthub/orchestrator_agent/llm_integration.py
class OrchestratorLLMIntegration:
    """Integration with OpenHands LLM system."""

    def __init__(self, llm_registry: LLMRegistry, config: AgentConfig):
        self.llm_registry = llm_registry
        self.config = config
        self.llm_cache: dict[str, Any] = {}

    async def get_analysis_llm(self) -> LLM:
        """Get LLM optimized for analysis tasks."""
        # Use cached LLM if available
        if 'analysis' in self.llm_cache:
            return self.llm_cache['analysis']

        # Get LLM from registry with analysis-specific config
        analysis_config = LLMConfig(
            model=self.config.llm_config.model,
            temperature=0.1,  # Low temperature for consistent analysis
            max_tokens=4000,
            timeout=120
        )

        llm = self.llm_registry.get_llm(analysis_config)
        self.llm_cache['analysis'] = llm

        return llm

    async def get_generation_llm(self) -> LLM:
        """Get LLM optimized for YAML generation."""
        if 'generation' in self.llm_cache:
            return self.llm_cache['generation']

        # Higher temperature for creative generation
        generation_config = LLMConfig(
            model=self.config.llm_config.model,
            temperature=0.3,
            max_tokens=8000,
            timeout=180
        )

        llm = self.llm_registry.get_llm(generation_config)
        self.llm_cache['generation'] = llm

        return llm

    async def analyze_with_llm(self, prompt: str, context: dict[str, Any]) -> str:
        """Perform analysis using LLM."""
        llm = await self.get_analysis_llm()

        # Enhance prompt with context
        enhanced_prompt = self._enhance_analysis_prompt(prompt, context)

        # Get LLM response
        response = await llm.acompletion(enhanced_prompt)

        return response.choices[0].message.content

    async def generate_with_llm(self, prompt: str, context: dict[str, Any]) -> str:
        """Generate YAML using LLM."""
        llm = await self.get_generation_llm()

        # Enhance prompt with context
        enhanced_prompt = self._enhance_generation_prompt(prompt, context)

        # Get LLM response
        response = await llm.acompletion(enhanced_prompt)

        return response.choices[0].message.content

    def _enhance_analysis_prompt(self, prompt: str, context: dict[str, Any]) -> str:
        """Enhance analysis prompt with context."""
        context_str = "\n".join([
            f"Repository: {context.get('repository', 'Unknown')}",
            f"Language: {context.get('language', 'Unknown')}",
            f"Files: {len(context.get('files', []))} files analyzed",
            f"Dependencies: {len(context.get('dependencies', []))} dependencies found"
        ])

        return f"""
You are an expert software architect analyzing a repository.

Context:
{context_str}

Task:
{prompt}

Please provide a detailed, accurate analysis based on the repository content.
Focus on identifying technologies, frameworks, and architectural patterns.
"""

    def _enhance_generation_prompt(self, prompt: str, context: dict[str, Any]) -> str:
        """Enhance generation prompt with context."""
        analysis = context.get('analysis', {})

        context_str = "\n".join([
            f"Project: {analysis.get('project_name', 'Unknown')}",
            f"Languages: {', '.join(analysis.get('languages', []))}",
            f"Frameworks: {', '.join(analysis.get('frameworks', []))}",
            f"Ports: {', '.join(map(str, analysis.get('detected_ports', [])))}",
            f"Dependencies: {len(analysis.get('dependencies', {}))}"
        ])

        return f"""
You are an expert DevOps engineer generating deployment configurations.

Project Analysis:
{context_str}

Task:
{prompt}

Generate production-ready YAML configurations following best practices.
Include appropriate resource limits, health checks, and security settings.
"""
```

### Model Selection Strategy

The orchestrator uses intelligent model selection based on task complexity:

```python
class OrchestratorModelSelector:
    """Intelligent model selection for orchestrator tasks."""

    def __init__(self, llm_registry: LLMRegistry):
        self.llm_registry = llm_registry
        self.model_capabilities = {
            'gpt-4': {'analysis': 0.95, 'generation': 0.90, 'cost': 0.8},
            'gpt-3.5-turbo': {'analysis': 0.80, 'generation': 0.85, 'cost': 0.3},
            'claude-3-opus': {'analysis': 0.90, 'generation': 0.95, 'cost': 0.7},
            'claude-3-sonnet': {'analysis': 0.85, 'generation': 0.80, 'cost': 0.4}
        }

    def select_model_for_task(self, task_type: str, complexity: float, budget_priority: bool = False) -> str:
        """Select optimal model for task."""
        if task_type not in ['analysis', 'generation']:
            return 'gpt-3.5-turbo'  # Default fallback

        # Score models based on task requirements
        model_scores = {}
        for model, capabilities in self.model_capabilities.items():
            # Base score from capability
            score = capabilities[task_type]

            # Adjust for complexity
            if complexity > 0.8:
                score *= 1.1  # Boost for high complexity
            elif complexity < 0.3:
                score *= 0.9  # Slight penalty for simple tasks

            # Adjust for budget priority
            if budget_priority:
                score *= (1 - capabilities['cost'])  # Favor cheaper models

            model_scores[model] = score

        # Return best scoring model
        return max(model_scores.items(), key=lambda x: x[1])[0]
```

## Memory System Integration

### Conversation Memory Integration

The orchestrator integrates with OpenHands memory system for context management:

```python
# openhands/agenthub/orchestrator_agent/memory_integration.py
class OrchestratorMemoryIntegration:
    """Integration with OpenHands memory system."""

    def __init__(self, memory: Memory):
        self.memory = memory
        self.workflow_memories: dict[str, ConversationMemory] = {}

    async def create_workflow_memory(self, workflow_id: str) -> ConversationMemory:
        """Create dedicated memory for workflow."""
        workflow_memory = ConversationMemory(
            max_events=1000,
            condenser_config={
                'max_tokens': 8000,
                'preserve_recent': 50,
                'preserve_important': True
            }
        )

        self.workflow_memories[workflow_id] = workflow_memory
        return workflow_memory

    async def store_analysis_result(self, workflow_id: str, repository: str, analysis: TechStackAnalysis):
        """Store analysis result in memory."""
        if workflow_id not in self.workflow_memories:
            await self.create_workflow_memory(workflow_id)

        memory = self.workflow_memories[workflow_id]

        # Create memory event for analysis
        analysis_event = {
            'type': 'analysis_result',
            'repository': repository,
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'languages': analysis.languages,
                'frameworks': analysis.frameworks,
                'dependencies': analysis.dependencies,
                'confidence_score': analysis.confidence_score
            }
        }

        await memory.add_event(analysis_event)

    async def store_generation_result(self, workflow_id: str, template_type: str, result: YamlGenerationResult):
        """Store generation result in memory."""
        if workflow_id not in self.workflow_memories:
            await self.create_workflow_memory(workflow_id)

        memory = self.workflow_memories[workflow_id]

        # Create memory event for generation
        generation_event = {
            'type': 'generation_result',
            'template_type': template_type,
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'files_generated': len(result.files),
                'success': result.success,
                'parameters_used': result.parameters_used
            }
        }

        await memory.add_event(generation_event)

    async def get_workflow_context(self, workflow_id: str) -> dict[str, Any]:
        """Get workflow context from memory."""
        if workflow_id not in self.workflow_memories:
            return {}

        memory = self.workflow_memories[workflow_id]
        events = await memory.get_recent_events(limit=100)

        # Extract context from events
        context = {
            'repositories_analyzed': [],
            'templates_generated': [],
            'total_files_generated': 0,
            'analysis_results': {},
            'generation_results': {}
        }

        for event in events:
            if event['type'] == 'analysis_result':
                repo = event['repository']
                context['repositories_analyzed'].append(repo)
                context['analysis_results'][repo] = event['data']

            elif event['type'] == 'generation_result':
                template = event['template_type']
                context['templates_generated'].append(template)
                context['generation_results'][template] = event['data']
                context['total_files_generated'] += event['data']['files_generated']

        return context

    async def cleanup_workflow_memory(self, workflow_id: str):
        """Cleanup workflow memory."""
        if workflow_id in self.workflow_memories:
            # Optionally persist important events to main memory
            await self._persist_important_events(workflow_id)

            # Remove workflow memory
            del self.workflow_memories[workflow_id]

    async def _persist_important_events(self, workflow_id: str):
        """Persist important events to main memory."""
        workflow_memory = self.workflow_memories[workflow_id]
        events = await workflow_memory.get_events()

        # Filter important events
        important_events = [
            event for event in events
            if event.get('importance', 0) > 0.7 or
               event['type'] in ['analysis_result', 'generation_result']
        ]

        # Add to main memory
        for event in important_events:
            await self.memory.add_event(event)
```

### Context Compression

The orchestrator uses OpenHands memory condensers for efficient context management:

```python
class OrchestratorContextManager:
    """Manage context compression for orchestrator workflows."""

    def __init__(self, condenser: Condenser):
        self.condenser = condenser

    async def compress_analysis_context(self, analyses: list[TechStackAnalysis]) -> str:
        """Compress multiple analysis results."""
        # Create summary of analyses
        summary_data = {
            'total_repositories': len(analyses),
            'languages': set(),
            'frameworks': set(),
            'common_patterns': [],
            'complexity_scores': []
        }

        for analysis in analyses:
            summary_data['languages'].update(analysis.languages)
            summary_data['frameworks'].update(analysis.frameworks)
            summary_data['complexity_scores'].append(analysis.confidence_score)

        # Convert to condensed format
        condensed_context = f"""
Repository Analysis Summary:
- Repositories analyzed: {summary_data['total_repositories']}
- Languages detected: {', '.join(sorted(summary_data['languages']))}
- Frameworks found: {', '.join(sorted(summary_data['frameworks']))}
- Average confidence: {sum(summary_data['complexity_scores']) / len(summary_data['complexity_scores']):.2f}
"""

        return condensed_context

    async def compress_generation_context(self, results: list[YamlGenerationResult]) -> str:
        """Compress generation results."""
        total_files = sum(len(result.files) for result in results)
        successful_generations = sum(1 for result in results if result.success)

        template_types = [result.template_type for result in results]

        condensed_context = f"""
YAML Generation Summary:
- Templates generated: {len(results)}
- Successful generations: {successful_generations}
- Total files created: {total_files}
- Template types: {', '.join(set(template_types))}
"""

        return condensed_context
```

## Server Integration

### FastAPI Route Integration

The orchestrator integrates with the OpenHands FastAPI server:

```python
# openhands/server/routes/orchestrator.py
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import List, Optional
from ..dependencies import get_current_user, get_agent_controller
from ...agenthub.orchestrator_agent.types import OrchestratorTask, OrchestrationWorkflow

router = APIRouter(prefix="/orchestrator", tags=["orchestrator"])

@router.post("/analyze", response_model=dict)
async def start_analysis(
    task: OrchestratorTask,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
    controller=Depends(get_agent_controller)
):
    """Start repository analysis workflow."""
    try:
        # Validate user permissions
        if not await _check_repository_access(task.repositories, user):
            raise HTTPException(status_code=403, detail="Access denied to one or more repositories")

        # Create workflow
        workflow_id = str(uuid.uuid4())
        workflow = OrchestrationWorkflow(
            workflow_id=workflow_id,
            task=task,
            status='created',
            created_at=datetime.utcnow().isoformat()
        )

        # Start workflow in background
        background_tasks.add_task(_execute_workflow, workflow, controller)

        return {
            "workflow_id": workflow_id,
            "status": "started",
            "estimated_duration": _estimate_workflow_duration(task),
            "repositories_count": len(task.repositories) if isinstance(task.repositories, list) else 1
        }

    except Exception as e:
        logger.error(f"Failed to start analysis: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/status/{workflow_id}", response_model=dict)
async def get_workflow_status(
    workflow_id: str,
    user=Depends(get_current_user),
    controller=Depends(get_agent_controller)
):
    """Get workflow status and progress."""
    try:
        # Get workflow from controller
        workflow = await controller.get_workflow(workflow_id)

        if not workflow:
            raise HTTPException(status_code=404, detail="Workflow not found")

        # Check user permissions
        if not await _check_workflow_access(workflow, user):
            raise HTTPException(status_code=403, detail="Access denied to workflow")

        return {
            "workflow_id": workflow_id,
            "status": workflow.status,
            "progress": workflow.progress,
            "current_step": workflow.current_step if hasattr(workflow, 'current_step') else None,
            "estimated_remaining": _estimate_remaining_time(workflow),
            "steps_completed": len([s for s in workflow.steps if s.status == 'completed']),
            "steps_total": len(workflow.steps)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/results/{workflow_id}", response_model=dict)
async def get_workflow_results(
    workflow_id: str,
    user=Depends(get_current_user),
    controller=Depends(get_agent_controller)
):
    """Get workflow results."""
    try:
        # Get workflow from controller
        workflow = await controller.get_workflow(workflow_id)

        if not workflow:
            raise HTTPException(status_code=404, detail="Workflow not found")

        # Check user permissions
        if not await _check_workflow_access(workflow, user):
            raise HTTPException(status_code=403, detail="Access denied to workflow")

        if workflow.status != 'completed':
            raise HTTPException(status_code=400, detail="Workflow not completed")

        return {
            "workflow_id": workflow_id,
            "status": workflow.status,
            "results": workflow.results,
            "completed_at": workflow.completed_at,
            "duration": _calculate_workflow_duration(workflow)
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to get workflow results: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate", response_model=dict)
async def generate_yaml(
    generation_request: dict,
    background_tasks: BackgroundTasks,
    user=Depends(get_current_user),
    controller=Depends(get_agent_controller)
):
    """Generate YAML templates from analysis results."""
    try:
        # Validate request
        if 'analysis_results' not in generation_request:
            raise HTTPException(status_code=400, detail="analysis_results required")

        if 'template_types' not in generation_request:
            raise HTTPException(status_code=400, detail="template_types required")

        # Create generation task
        task = OrchestratorTask(
            task_type='yaml_generation',
            template_types=generation_request['template_types'],
            parameters=generation_request.get('parameters', {}),
            options=generation_request.get('options', {})
        )

        # Create workflow
        workflow_id = str(uuid.uuid4())
        workflow = OrchestrationWorkflow(
            workflow_id=workflow_id,
            task=task,
            status='created',
            created_at=datetime.utcnow().isoformat()
        )

        # Start generation in background
        background_tasks.add_task(_execute_generation, workflow, generation_request['analysis_results'], controller)

        return {
            "workflow_id": workflow_id,
            "status": "started",
            "template_types": generation_request['template_types']
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to start generation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def _execute_workflow(workflow: OrchestrationWorkflow, controller):
    """Execute workflow in background."""
    try:
        # Get orchestrator agent
        orchestrator = controller.agent
        if not isinstance(orchestrator, OrchestratorAgent):
            raise ValueError("Controller must have orchestrator agent")

        # Execute workflow
        result = await orchestrator.coordinator.execute_workflow(workflow)

        # Update workflow with results
        workflow.status = 'completed'
        workflow.results = result
        workflow.completed_at = datetime.utcnow().isoformat()

    except Exception as e:
        logger.error(f"Workflow execution failed: {e}")
        workflow.status = 'failed'
        workflow.errors.append(str(e))

async def _check_repository_access(repositories: list[str], user) -> bool:
    """Check if user has access to repositories."""
    # Implementation depends on user management system
    return True  # Placeholder

async def _check_workflow_access(workflow: OrchestrationWorkflow, user) -> bool:
    """Check if user has access to workflow."""
    # Implementation depends on user management system
    return True  # Placeholder

def _estimate_workflow_duration(task: OrchestratorTask) -> int:
    """Estimate workflow duration in seconds."""
    base_time = 60  # 1 minute base

    if isinstance(task.repositories, list):
        repo_count = len(task.repositories)
    else:
        repo_count = 1

    # Estimate based on repository count and template types
    estimated_seconds = base_time + (repo_count * 30) + (len(task.template_types) * 15)

    return estimated_seconds
```

### WebSocket Integration

Real-time updates through OpenHands WebSocket system:

```python
# openhands/server/websocket/orchestrator.py
from fastapi import WebSocket
from ..session.manager import SessionManager

class OrchestratorWebSocketHandler:
    """Handle orchestrator WebSocket connections."""

    def __init__(self, session_manager: SessionManager):
        self.session_manager = session_manager
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, workflow_id: str):
        """Connect to workflow updates."""
        await websocket.accept()
        self.active_connections[workflow_id] = websocket

        # Send initial status
        await self._send_workflow_status(workflow_id, websocket)

    async def disconnect(self, workflow_id: str):
        """Disconnect from workflow updates."""
        if workflow_id in self.active_connections:
            del self.active_connections[workflow_id]

    async def send_progress_update(self, workflow_id: str, progress: dict):
        """Send progress update to connected clients."""
        if workflow_id in self.active_connections:
            websocket = self.active_connections[workflow_id]
            try:
                await websocket.send_json({
                    "event": "orchestrator.workflow.progress",
                    "data": {
                        "workflow_id": workflow_id,
                        **progress
                    }
                })
            except Exception as e:
                logger.error(f"Failed to send progress update: {e}")
                await self.disconnect(workflow_id)

    async def send_completion_update(self, workflow_id: str, results: dict):
        """Send completion update to connected clients."""
        if workflow_id in self.active_connections:
            websocket = self.active_connections[workflow_id]
            try:
                await websocket.send_json({
                    "event": "orchestrator.workflow.completed",
                    "data": {
                        "workflow_id": workflow_id,
                        "results": results
                    }
                })
            except Exception as e:
                logger.error(f"Failed to send completion update: {e}")
            finally:
                await self.disconnect(workflow_id)

    async def _send_workflow_status(self, workflow_id: str, websocket: WebSocket):
        """Send current workflow status."""
        # Get workflow status from session manager
        workflow = await self.session_manager.get_workflow(workflow_id)

        if workflow:
            await websocket.send_json({
                "event": "orchestrator.workflow.status",
                "data": {
                    "workflow_id": workflow_id,
                    "status": workflow.status,
                    "progress": workflow.progress
                }
            })
```

## Frontend Integration

### React Component Integration

The orchestrator integrates with the OpenHands React frontend:

```typescript
// frontend/src/components/orchestrator/OrchestratorInterface.tsx
import React, { useState, useEffect } from 'react';
import { useWebSocket } from '@/hooks/use-websocket';
import { useOrchestratorAPI } from '@/hooks/use-orchestrator-api';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';

interface OrchestratorInterfaceProps {
  sessionId: string;
}

const OrchestratorInterface: React.FC<OrchestratorInterfaceProps> = ({ sessionId }) => {
  const [workflowId, setWorkflowId] = useState<string | null>(null);
  const [workflowStatus, setWorkflowStatus] = useState<string>('idle');
  const [progress, setProgress] = useState<number>(0);
  const [results, setResults] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);

  const { sendMessage, lastMessage } = useWebSocket(`/ws/orchestrator/${workflowId}`);
  const orchestratorAPI = useOrchestratorAPI();

  // Handle WebSocket messages
  useEffect(() => {
    if (lastMessage) {
      const message = JSON.parse(lastMessage.data);

      switch (message.event) {
        case 'orchestrator.workflow.progress':
          setProgress(message.data.progress * 100);
          setWorkflowStatus(message.data.status);
          break;

        case 'orchestrator.workflow.completed':
          setWorkflowStatus('completed');
          setProgress(100);
          setResults(message.data.results);
          break;

        case 'orchestrator.workflow.error':
          setWorkflowStatus('error');
          setError(message.data.error);
          break;
      }
    }
  }, [lastMessage]);

  const startAnalysis = async (repositories: string[], templateTypes: string[]) => {
    try {
      setError(null);
      setWorkflowStatus('starting');

      const response = await orchestratorAPI.startAnalysis({
        repositories,
        template_types: templateTypes,
        options: {
          include_dependencies: true,
          security_scan: true
        }
      });

      setWorkflowId(response.workflow_id);
      setWorkflowStatus('running');

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to start analysis');
      setWorkflowStatus('error');
    }
  };

  const generateYAML = async (analysisResults: any, templateTypes: string[]) => {
    try {
      setError(null);
      setWorkflowStatus('generating');

      const response = await orchestratorAPI.generateYAML({
        analysis_results: analysisResults,
        template_types: templateTypes
      });

      setWorkflowId(response.workflow_id);

    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate YAML');
      setWorkflowStatus('error');
    }
  };

  return (
    <div className="space-y-6">
      {/* Workflow Status */}
      <Card>
        <CardHeader>
          <CardTitle>Orchestrator Status</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="text-sm font-medium">Status:</span>
              <span className={`px-2 py-1 rounded text-xs font-medium ${
                workflowStatus === 'completed' ? 'bg-green-100 text-green-800' :
                workflowStatus === 'error' ? 'bg-red-100 text-red-800' :
                workflowStatus === 'running' ? 'bg-blue-100 text-blue-800' :
                'bg-gray-100 text-gray-800'
              }`}>
                {workflowStatus.toUpperCase()}
              </span>
            </div>

            {workflowStatus === 'running' && (
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-sm">Progress:</span>
                  <span className="text-sm font-medium">{progress.toFixed(0)}%</span>
                </div>
                <Progress value={progress} className="w-full" />
              </div>
            )}

            {workflowId && (
              <div className="text-xs text-gray-500">
                Workflow ID: {workflowId}
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Error Display */}
      {error && (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Results Display */}
      {results && (
        <Card>
          <CardHeader>
            <CardTitle>Results</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {results.analyses && (
                <div>
                  <h4 className="font-semibold mb-2">Analysis Results</h4>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    {results.analyses.map((analysis: any, index: number) => (
                      <div key={index} className="p-3 border rounded">
                        <div className="font-medium">{analysis.repository}</div>
                        <div className="text-sm text-gray-600">
                          Languages: {analysis.languages.join(', ')}
                        </div>
                        <div className="text-sm text-gray-600">
                          Frameworks: {analysis.frameworks.join(', ')}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {results.yaml_files && (
                <div>
                  <h4 className="font-semibold mb-2">Generated Files</h4>
                  <div className="space-y-2">
                    {results.yaml_files.map((file: any, index: number) => (
                      <div key={index} className="p-3 border rounded">
                        <div className="flex items-center justify-between">
                          <span className="font-medium">{file.filename}</span>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => downloadFile(file.filename, file.content)}
                          >
                            Download
                          </Button>
                        </div>
                        <div className="text-sm text-gray-600 mt-1">
                          {file.description}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Action Buttons */}
      <div className="flex gap-4">
        <Button
          onClick={() => startAnalysis(['example/repo'], ['kubernetes', 'github_actions'])}
          disabled={workflowStatus === 'running'}
        >
          Start Analysis
        </Button>

        {results?.analyses && (
          <Button
            onClick={() => generateYAML(results.analyses, ['helm', 'terraform'])}
            disabled={workflowStatus === 'running'}
            variant="outline"
          >
            Generate More Templates
          </Button>
        )}
      </div>
    </div>
  );
};

const downloadFile = (filename: string, content: string) => {
  const blob = new Blob([content], { type: 'text/yaml' });
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  document.body.removeChild(a);
  URL.revokeObjectURL(url);
};

export default OrchestratorInterface;
```

### State Management Integration

Integration with OpenHands Redux state management:

```typescript
// frontend/src/state/orchestrator-slice.ts
import { createSlice, createAsyncThunk, PayloadAction } from '@reduxjs/toolkit';

interface OrchestratorState {
  workflows: Record<string, WorkflowState>;
  activeWorkflowId: string | null;
  isLoading: boolean;
  error: string | null;
}

interface WorkflowState {
  id: string;
  status: 'idle' | 'running' | 'completed' | 'error';
  progress: number;
  currentStep: string | null;
  results: any;
  error: string | null;
  startedAt: string | null;
  completedAt: string | null;
}

const initialState: OrchestratorState = {
  workflows: {},
  activeWorkflowId: null,
  isLoading: false,
  error: null
};

// Async thunks
export const startAnalysis = createAsyncThunk(
  'orchestrator/startAnalysis',
  async (params: { repositories: string[]; templateTypes: string[] }) => {
    const response = await fetch('/api/orchestrator/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        repositories: params.repositories,
        template_types: params.templateTypes
      })
    });

    if (!response.ok) {
      throw new Error('Failed to start analysis');
    }

    return await response.json();
  }
);

export const getWorkflowStatus = createAsyncThunk(
  'orchestrator/getWorkflowStatus',
  async (workflowId: string) => {
    const response = await fetch(`/api/orchestrator/status/${workflowId}`);

    if (!response.ok) {
      throw new Error('Failed to get workflow status');
    }

    return await response.json();
  }
);

export const getWorkflowResults = createAsyncThunk(
  'orchestrator/getWorkflowResults',
  async (workflowId: string) => {
    const response = await fetch(`/api/orchestrator/results/${workflowId}`);

    if (!response.ok) {
      throw new Error('Failed to get workflow results');
    }

    return await response.json();
  }
);

// Slice
const orchestratorSlice = createSlice({
  name: 'orchestrator',
  initialState,
  reducers: {
    setActiveWorkflow: (state, action: PayloadAction<string>) => {
      state.activeWorkflowId = action.payload;
    },

    updateWorkflowProgress: (state, action: PayloadAction<{
      workflowId: string;
      progress: number;
      currentStep?: string;
    }>) => {
      const { workflowId, progress, currentStep } = action.payload;

      if (state.workflows[workflowId]) {
        state.workflows[workflowId].progress = progress;
        state.workflows[workflowId].status = 'running';

        if (currentStep) {
          state.workflows[workflowId].currentStep = currentStep;
        }
      }
    },

    completeWorkflow: (state, action: PayloadAction<{
      workflowId: string;
      results: any;
    }>) => {
      const { workflowId, results } = action.payload;

      if (state.workflows[workflowId]) {
        state.workflows[workflowId].status = 'completed';
        state.workflows[workflowId].progress = 100;
        state.workflows[workflowId].results = results;
        state.workflows[workflowId].completedAt = new Date().toISOString();
      }
    },

    failWorkflow: (state, action: PayloadAction<{
      workflowId: string;
      error: string;
    }>) => {
      const { workflowId, error } = action.payload;

      if (state.workflows[workflowId]) {
        state.workflows[workflowId].status = 'error';
        state.workflows[workflowId].error = error;
      }
    },

    clearError: (state) => {
      state.error = null;
    }
  },

  extraReducers: (builder) => {
    builder
      // Start analysis
      .addCase(startAnalysis.pending, (state) => {
        state.isLoading = true;
        state.error = null;
      })
      .addCase(startAnalysis.fulfilled, (state, action) => {
        state.isLoading = false;
        const workflowId = action.payload.workflow_id;

        state.workflows[workflowId] = {
          id: workflowId,
          status: 'running',
          progress: 0,
          currentStep: null,
          results: null,
          error: null,
          startedAt: new Date().toISOString(),
          completedAt: null
        };

        state.activeWorkflowId = workflowId;
      })
      .addCase(startAnalysis.rejected, (state, action) => {
        state.isLoading = false;
        state.error = action.error.message || 'Failed to start analysis';
      })

      // Get workflow status
      .addCase(getWorkflowStatus.fulfilled, (state, action) => {
        const { workflow_id, status, progress, current_step } = action.payload;

        if (state.workflows[workflow_id]) {
          state.workflows[workflow_id].status = status;
          state.workflows[workflow_id].progress = progress * 100;
          state.workflows[workflow_id].currentStep = current_step;
        }
      })

      // Get workflow results
      .addCase(getWorkflowResults.fulfilled, (state, action) => {
        const { workflow_id, results } = action.payload;

        if (state.workflows[workflow_id]) {
          state.workflows[workflow_id].results = results;
          state.workflows[workflow_id].status = 'completed';
          state.workflows[workflow_id].completedAt = action.payload.completed_at;
        }
      });
  }
});

export const {
  setActiveWorkflow,
  updateWorkflowProgress,
  completeWorkflow,
  failWorkflow,
  clearError
} = orchestratorSlice.actions;

export default orchestratorSlice.reducer;

// Selectors
export const selectActiveWorkflow = (state: { orchestrator: OrchestratorState }) =>
  state.orchestrator.activeWorkflowId
    ? state.orchestrator.workflows[state.orchestrator.activeWorkflowId]
    : null;

export const selectWorkflowById = (state: { orchestrator: OrchestratorState }, workflowId: string) =>
  state.orchestrator.workflows[workflowId];

export const selectAllWorkflows = (state: { orchestrator: OrchestratorState }) =>
  Object.values(state.orchestrator.workflows);
```

## Storage Integration

### Database Integration

The orchestrator integrates with OpenHands storage system:

```python
# openhands/agenthub/orchestrator_agent/storage_integration.py
from openhands.storage.conversation import ConversationStore
from openhands.storage.data_models import ConversationModel
from .types import OrchestrationWorkflow, TechStackAnalysis, YamlGenerationResult

class OrchestratorStorageIntegration:
    """Integration with OpenHands storage system."""

    def __init__(self, conversation_store: ConversationStore):
        self.conversation_store = conversation_store

    async def store_workflow(self, workflow: OrchestrationWorkflow) -> str:
        """Store workflow in conversation store."""
        # Convert workflow to conversation format
        conversation_data = {
            'conversation_id': workflow.workflow_id,
            'title': f"Orchestrator Workflow - {workflow.task.task_type}",
            'status': workflow.status,
            'created_at': workflow.created_at,
            'updated_at': workflow.completed_at or workflow.created_at,
            'metadata': {
                'workflow_type': 'orchestrator',
                'task_type': workflow.task.task_type,
                'repositories': workflow.task.repositories,
                'template_types': workflow.task.template_types,
                'progress': workflow.progress,
                'results': workflow.results
            }
        }

        # Store in conversation store
        conversation = ConversationModel(**conversation_data)
        await self.conversation_store.save_conversation(conversation)

        return workflow.workflow_id

    async def load_workflow(self, workflow_id: str) -> OrchestrationWorkflow:
        """Load workflow from conversation store."""
        conversation = await self.conversation_store.get_conversation(workflow_id)

        if not conversation:
            raise ValueError(f"Workflow {workflow_id} not found")

        # Convert conversation back to workflow
        metadata = conversation.metadata or {}

        workflow = OrchestrationWorkflow(
            workflow_id=workflow_id,
            task=OrchestratorTask(
                task_type=metadata.get('task_type', 'unknown'),
                repositories=metadata.get('repositories', []),
                template_types=metadata.get('template_types', [])
            ),
            status=conversation.status,
            created_at=conversation.created_at,
            completed_at=conversation.updated_at,
            progress=metadata.get('progress', 0.0),
            results=metadata.get('results', {})
        )

        return workflow

    async def store_analysis_result(self, workflow_id: str, repository: str, analysis: TechStackAnalysis):
        """Store analysis result."""
        # Create analysis document
        analysis_data = {
            'workflow_id': workflow_id,
            'repository': repository,
            'analysis': {
                'languages': analysis.languages,
                'frameworks': analysis.frameworks,
                'dependencies': analysis.dependencies,
                'confidence_score': analysis.confidence_score,
                'timestamp': analysis.analysis_timestamp
            }
        }

        # Store as conversation event
        await self.conversation_store.add_event(workflow_id, {
            'type': 'analysis_result',
            'data': analysis_data,
            'timestamp': datetime.utcnow().isoformat()
        })

    async def store_generation_result(self, workflow_id: str, template_type: str, result: YamlGenerationResult):
        """Store generation result."""
        # Create generation document
        generation_data = {
            'workflow_id': workflow_id,
            'template_type': template_type,
            'result': {
                'files': [
                    {
                        'filename': file.filename,
                        'content': file.content,
                        'description': file.description
                    }
                    for file in result.files
                ],
                'success': result.success,
                'parameters_used': result.parameters_used,
                'timestamp': result.generation_timestamp
            }
        }

        # Store as conversation event
        await self.conversation_store.add_event(workflow_id, {
            'type': 'generation_result',
            'data': generation_data,
            'timestamp': datetime.utcnow().isoformat()
        })

    async def get_workflow_history(self, user_id: str) -> list[OrchestrationWorkflow]:
        """Get workflow history for user."""
        conversations = await self.conversation_store.get_conversations_by_user(user_id)

        workflows = []
        for conversation in conversations:
            if conversation.metadata and conversation.metadata.get('workflow_type') == 'orchestrator':
                workflow = await self.load_workflow(conversation.conversation_id)
                workflows.append(workflow)

        return workflows

    async def cleanup_old_workflows(self, days: int = 30):
        """Cleanup old workflows."""
        cutoff_date = datetime.utcnow() - timedelta(days=days)

        # Get old orchestrator conversations
        old_conversations = await self.conversation_store.get_conversations_before_date(cutoff_date)

        for conversation in old_conversations:
            if conversation.metadata and conversation.metadata.get('workflow_type') == 'orchestrator':
                # Archive or delete old workflow
                await self.conversation_store.delete_conversation(conversation.conversation_id)
```

## Security Integration

### Security Framework Integration

The orchestrator integrates with OpenHands security framework:

```python
# openhands/agenthub/orchestrator_agent/security_integration.py
from openhands.security.analyzer import SecurityAnalyzer
from openhands.security.options import SecurityOptions
from .types import RepositoryInfo, TechStackAnalysis

class OrchestratorSecurityIntegration:
    """Integration with OpenHands security framework."""

    def __init__(self, security_analyzer: SecurityAnalyzer):
        self.security_analyzer = security_analyzer
        self.security_options = SecurityOptions()

    async def validate_repository_access(self, repository: str, user_context: dict) -> bool:
        """Validate repository access permissions."""
        # Check if repository access is allowed
        access_check = await self.security_analyzer.check_repository_access(
            repository=repository,
            user_id=user_context.get('user_id'),
            permissions=['read']
        )

        return access_check.allowed

    async def scan_repository_security(self, repo_info: RepositoryInfo, repo_path: str) -> dict[str, Any]:
        """Perform security scan on repository."""
        security_results = {
            'secrets_detected': [],
            'vulnerabilities': [],
            'security_issues': [],
            'risk_score': 0.0
        }

        # Scan for secrets
        secrets = await self._scan_for_secrets(repo_path)
        security_results['secrets_detected'] = secrets

        # Scan for vulnerabilities
        vulnerabilities = await self._scan_for_vulnerabilities(repo_path)
        security_results['vulnerabilities'] = vulnerabilities

        # Scan for security issues
        issues = await self._scan_for_security_issues(repo_path)
        security_results['security_issues'] = issues

        # Calculate risk score
        security_results['risk_score'] = self._calculate_security_risk_score(security_results)

        return security_results

    async def validate_yaml_security(self, yaml_content: str, template_type: str) -> dict[str, Any]:
        """Validate generated YAML for security issues."""
        validation_results = {
            'security_warnings': [],
            'recommendations': [],
            'risk_level': 'low'
        }

        # Check for common security issues
        if template_type == 'kubernetes':
            validation_results.update(await self._validate_kubernetes_security(yaml_content))
        elif template_type == 'docker_compose':
            validation_results.update(await self._validate_docker_compose_security(yaml_content))
        elif template_type in ['github_actions', 'gitlab_ci']:
            validation_results.update(await self._validate_ci_cd_security(yaml_content))

        return validation_results

    async def _scan_for_secrets(self, repo_path: str) -> list[dict[str, Any]]:
        """Scan repository for secrets."""
        secrets = []

        # Use security analyzer to scan for secrets
        scan_result = await self.security_analyzer.scan_directory(
            directory=repo_path,
            scan_types=['secrets']
        )

        for finding in scan_result.findings:
            if finding.type == 'secret':
                secrets.append({
                    'type': finding.subtype,
                    'file': finding.file_path,
                    'line': finding.line_number,
                    'description': finding.description,
                    'severity': finding.severity
                })

        return secrets

    async def _scan_for_vulnerabilities(self, repo_path: str) -> list[dict[str, Any]]:
        """Scan repository for vulnerabilities."""
        vulnerabilities = []

        # Use security analyzer to scan for vulnerabilities
        scan_result = await self.security_analyzer.scan_directory(
            directory=repo_path,
            scan_types=['vulnerabilities']
        )

        for finding in scan_result.findings:
            if finding.type == 'vulnerability':
                vulnerabilities.append({
                    'cve_id': finding.cve_id,
                    'package': finding.package_name,
                    'version': finding.package_version,
                    'severity': finding.severity,
                    'description': finding.description,
                    'fix_version': finding.fix_version
                })

        return vulnerabilities

    async def _scan_for_security_issues(self, repo_path: str) -> list[dict[str, Any]]:
        """Scan repository for security issues."""
        issues = []

        # Use security analyzer to scan for security issues
        scan_result = await self.security_analyzer.scan_directory(
            directory=repo_path,
            scan_types=['security_issues']
        )

        for finding in scan_result.findings:
            if finding.type == 'security_issue':
                issues.append({
                    'rule_id': finding.rule_id,
                    'file': finding.file_path,
                    'line': finding.line_number,
                    'severity': finding.severity,
                    'description': finding.description,
                    'recommendation': finding.recommendation
                })

        return issues

    def _calculate_security_risk_score(self, security_results: dict[str, Any]) -> float:
        """Calculate overall security risk score."""
        score = 0.0

        # Weight different types of findings
        secrets_weight = 0.4
        vulnerabilities_weight = 0.4
        issues_weight = 0.2

        # Calculate scores for each category
        secrets_score = min(1.0, len(security_results['secrets_detected']) * 0.2)

        vuln_score = 0.0
        for vuln in security_results['vulnerabilities']:
            severity_scores = {'low': 0.1, 'medium': 0.3, 'high': 0.6, 'critical': 1.0}
            vuln_score += severity_scores.get(vuln['severity'], 0.1)
        vuln_score = min(1.0, vuln_score)

        issues_score = min(1.0, len(security_results['security_issues']) * 0.1)

        # Calculate weighted score
        score = (secrets_score * secrets_weight +
                vuln_score * vulnerabilities_weight +
                issues_score * issues_weight)

        return score

    async def _validate_kubernetes_security(self, yaml_content: str) -> dict[str, Any]:
        """Validate Kubernetes YAML security."""
        warnings = []
        recommendations = []

        # Parse YAML and check for security issues
        try:
            import yaml
            docs = yaml.safe_load_all(yaml_content)

            for doc in docs:
                if doc and doc.get('kind') == 'Deployment':
                    # Check for security context
                    containers = doc.get('spec', {}).get('template', {}).get('spec', {}).get('containers', [])

                    for container in containers:
                        security_context = container.get('securityContext', {})

                        if not security_context.get('runAsNonRoot'):
                            warnings.append("Container may run as root user")
                            recommendations.append("Set runAsNonRoot: true in securityContext")

                        if not security_context.get('readOnlyRootFilesystem'):
                            warnings.append("Container filesystem is writable")
                            recommendations.append("Set readOnlyRootFilesystem: true in securityContext")

                        if not container.get('resources'):
                            warnings.append("No resource limits specified")
                            recommendations.append("Add resource limits and requests")

        except Exception as e:
            warnings.append(f"Failed to parse YAML: {e}")

        risk_level = 'high' if len(warnings) > 3 else 'medium' if len(warnings) > 1 else 'low'

        return {
            'security_warnings': warnings,
            'recommendations': recommendations,
            'risk_level': risk_level
        }

    async def _validate_docker_compose_security(self, yaml_content: str) -> dict[str, Any]:
        """Validate Docker Compose YAML security."""
        warnings = []
        recommendations = []

        try:
            import yaml
            compose_data = yaml.safe_load(yaml_content)

            services = compose_data.get('services', {})

            for service_name, service_config in services.items():
                # Check for privileged mode
                if service_config.get('privileged'):
                    warnings.append(f"Service {service_name} runs in privileged mode")
                    recommendations.append(f"Remove privileged mode from {service_name}")

                # Check for host network mode
                if service_config.get('network_mode') == 'host':
                    warnings.append(f"Service {service_name} uses host network")
                    recommendations.append(f"Use bridge network instead of host for {service_name}")

                # Check for volume mounts
                volumes = service_config.get('volumes', [])
                for volume in volumes:
                    if isinstance(volume, str) and volume.startswith('/'):
                        warnings.append(f"Service {service_name} mounts host path {volume}")
                        recommendations.append(f"Use named volumes instead of host paths for {service_name}")

        except Exception as e:
            warnings.append(f"Failed to parse Docker Compose YAML: {e}")

        risk_level = 'high' if len(warnings) > 2 else 'medium' if len(warnings) > 0 else 'low'

        return {
            'security_warnings': warnings,
            'recommendations': recommendations,
            'risk_level': risk_level
        }

    async def _validate_ci_cd_security(self, yaml_content: str) -> dict[str, Any]:
        """Validate CI/CD YAML security."""
        warnings = []
        recommendations = []

        # Check for common CI/CD security issues
        if 'secrets.' in yaml_content.lower() or 'env:' in yaml_content.lower():
            warnings.append("Potential secrets exposure in CI/CD configuration")
            recommendations.append("Use secure secret management for sensitive data")

        if 'sudo' in yaml_content.lower():
            warnings.append("CI/CD pipeline uses sudo commands")
            recommendations.append("Avoid using sudo in CI/CD pipelines")

        if 'curl' in yaml_content.lower() and 'http://' in yaml_content.lower():
            warnings.append("Insecure HTTP requests in CI/CD pipeline")
            recommendations.append("Use HTTPS for all external requests")

        risk_level = 'medium' if len(warnings) > 0 else 'low'

        return {
            'security_warnings': warnings,
            'recommendations': recommendations,
            'risk_level': risk_level
        }
```

## Event System Integration

### Event-Driven Communication

The orchestrator integrates with OpenHands event system:

```python
# openhands/agenthub/orchestrator_agent/event_integration.py
from openhands.events.action import Action, MessageAction
from openhands.events.observation import Observation, MessageObservation
from openhands.events.stream import EventStream
from .types import OrchestrationWorkflow, WorkflowStep

class OrchestratorEventIntegration:
    """Integration with OpenHands event system."""

    def __init__(self, event_stream: EventStream):
        self.event_stream = event_stream
        self.workflow_events: dict[str, list[dict]] = {}

    async def emit_workflow_started(self, workflow: OrchestrationWorkflow):
        """Emit workflow started event."""
        event = {
            'type': 'orchestrator.workflow.started',
            'workflow_id': workflow.workflow_id,
            'task_type': workflow.task.task_type,
            'repositories': workflow.task.repositories,
            'template_types': workflow.task.template_types,
            'timestamp': datetime.utcnow().isoformat()
        }

        await self.event_stream.add_event(event)
        self._add_workflow_event(workflow.workflow_id, event)

    async def emit_workflow_progress(self, workflow_id: str, step: WorkflowStep, progress: float):
        """Emit workflow progress event."""
        event = {
            'type': 'orchestrator.workflow.progress',
            'workflow_id': workflow_id,
            'current_step': step.step_type,
            'step_status': step.status,
            'progress': progress,
            'timestamp': datetime.utcnow().isoformat()
        }

        await self.event_stream.add_event(event)
        self._add_workflow_event(workflow_id, event)

    async def emit_workflow_completed(self, workflow: OrchestrationWorkflow):
        """Emit workflow completed event."""
        event = {
            'type': 'orchestrator.workflow.completed',
            'workflow_id': workflow.workflow_id,
            'status': workflow.status,
            'results_summary': self._create_results_summary(workflow.results),
            'duration': self._calculate_duration(workflow),
            'timestamp': datetime.utcnow().isoformat()
        }

        await self.event_stream.add_event(event)
        self._add_workflow_event(workflow.workflow_id, event)

    async def emit_workflow_error(self, workflow_id: str, error: str, step: WorkflowStep = None):
        """Emit workflow error event."""
        event = {
            'type': 'orchestrator.workflow.error',
            'workflow_id': workflow_id,
            'error': error,
            'failed_step': step.step_type if step else None,
            'timestamp': datetime.utcnow().isoformat()
        }

        await self.event_stream.add_event(event)
        self._add_workflow_event(workflow_id, event)

    async def emit_analysis_completed(self, workflow_id: str, repository: str, analysis: TechStackAnalysis):
        """Emit analysis completed event."""
        event = {
            'type': 'orchestrator.analysis.completed',
            'workflow_id': workflow_id,
            'repository': repository,
            'languages': analysis.languages,
            'frameworks': analysis.frameworks,
            'confidence_score': analysis.confidence_score,
            'timestamp': datetime.utcnow().isoformat()
        }

        await self.event_stream.add_event(event)
        self._add_workflow_event(workflow_id, event)

    async def emit_generation_completed(self, workflow_id: str, template_type: str, result: YamlGenerationResult):
        """Emit generation completed event."""
        event = {
            'type': 'orchestrator.generation.completed',
            'workflow_id': workflow_id,
            'template_type': template_type,
            'files_generated': len(result.files),
            'success': result.success,
            'timestamp': datetime.utcnow().isoformat()
        }

        await self.event_stream.add_event(event)
        self._add_workflow_event(workflow_id, event)

    def _add_workflow_event(self, workflow_id: str, event: dict):
        """Add event to workflow event history."""
        if workflow_id not in self.workflow_events:
            self.workflow_events[workflow_id] = []

        self.workflow_events[workflow_id].append(event)

    def _create_results_summary(self, results: dict[str, Any]) -> dict[str, Any]:
        """Create summary of workflow results."""
        summary = {
            'repositories_analyzed': 0,
            'templates_generated': 0,
            'total_files': 0,
            'success_rate': 0.0
        }

        if 'analyses' in results:
            summary['repositories_analyzed'] = len(results['analyses'])

        if 'yaml_files' in results:
            summary['total_files'] = len(results['yaml_files'])
            summary['templates_generated'] = len(set(
                file.get('template_type') for file in results['yaml_files']
            ))

        # Calculate success rate
        total_operations = summary['repositories_analyzed'] + summary['templates_generated']
        if total_operations > 0:
            # Simplified success rate calculation
            summary['success_rate'] = 1.0  # Assume success if completed

        return summary

    def _calculate_duration(self, workflow: OrchestrationWorkflow) -> float:
        """Calculate workflow duration in seconds."""
        if workflow.created_at and workflow.completed_at:
            start = datetime.fromisoformat(workflow.created_at.replace('Z', '+00:00'))
            end = datetime.fromisoformat(workflow.completed_at.replace('Z', '+00:00'))
            return (end - start).total_seconds()

        return 0.0

    async def get_workflow_events(self, workflow_id: str) -> list[dict]:
        """Get all events for a workflow."""
        return self.workflow_events.get(workflow_id, [])

    async def cleanup_workflow_events(self, workflow_id: str):
        """Cleanup workflow events."""
        if workflow_id in self.workflow_events:
            del self.workflow_events[workflow_id]
```

## Configuration Integration

### Configuration System Integration

The orchestrator integrates with OpenHands configuration system:

```python
# openhands/agenthub/orchestrator_agent/config_integration.py
from openhands.core.config import AgentConfig, LLMConfig
from dataclasses import dataclass, field
from typing import Optional, Dict, Any, List

@dataclass
class OrchestratorConfig:
    """Configuration for orchestrator agent."""

    # Analysis configuration
    analysis_timeout: int = 300  # 5 minutes
    max_concurrent_analyses: int = 5
    enable_security_scan: bool = True
    enable_dependency_analysis: bool = True

    # Generation configuration
    generation_timeout: int = 180  # 3 minutes
    max_templates_per_request: int = 10
    enable_template_validation: bool = True

    # Repository configuration
    max_repository_size_mb: int = 1000  # 1GB
    supported_providers: List[str] = field(default_factory=lambda: [
        'github', 'gitlab', 'bitbucket', 'azure_devops'
    ])
    clone_timeout: int = 120  # 2 minutes

    # Cache configuration
    enable_analysis_cache: bool = True
    cache_ttl_hours: int = 24
    max_cache_size_mb: int = 500

    # LLM configuration
    analysis_model: Optional[str] = None
    generation_model: Optional[str] = None
    fallback_model: str = 'gpt-3.5-turbo'

    # Security configuration
    enable_secret_scanning: bool = True
    enable_vulnerability_scanning: bool = True
    max_risk_score: float = 0.8

    # Workflow configuration
    max_workflow_duration_minutes: int = 60
    enable_parallel_execution: bool = True
    max_retry_attempts: int = 3

    # Plugin configuration
    enable_plugins: bool = True
    plugin_timeout: int = 60
    max_plugin_memory_mb: int = 256

class OrchestratorConfigManager:
    """Manage orchestrator configuration."""

    def __init__(self, agent_config: AgentConfig):
        self.agent_config = agent_config
        self.orchestrator_config = self._load_orchestrator_config()

    def _load_orchestrator_config(self) -> OrchestratorConfig:
        """Load orchestrator-specific configuration."""
        # Get orchestrator config from agent config
        orchestrator_settings = getattr(self.agent_config, 'orchestrator', {})

        # Create orchestrator config with defaults
        config = OrchestratorConfig()

        # Override with settings from agent config
        for key, value in orchestrator_settings.items():
            if hasattr(config, key):
                setattr(config, key, value)

        # Override with environment variables
        config = self._apply_environment_overrides(config)

        return config

    def _apply_environment_overrides(self, config: OrchestratorConfig) -> OrchestratorConfig:
        """Apply environment variable overrides."""
        import os

        env_mappings = {
            'ORCHESTRATOR_ANALYSIS_TIMEOUT': ('analysis_timeout', int),
            'ORCHESTRATOR_MAX_CONCURRENT_ANALYSES': ('max_concurrent_analyses', int),
            'ORCHESTRATOR_ENABLE_SECURITY_SCAN': ('enable_security_scan', bool),
            'ORCHESTRATOR_GENERATION_TIMEOUT': ('generation_timeout', int),
            'ORCHESTRATOR_MAX_TEMPLATES': ('max_templates_per_request', int),
            'ORCHESTRATOR_MAX_REPO_SIZE_MB': ('max_repository_size_mb', int),
            'ORCHESTRATOR_CACHE_TTL_HOURS': ('cache_ttl_hours', int),
            'ORCHESTRATOR_ANALYSIS_MODEL': ('analysis_model', str),
            'ORCHESTRATOR_GENERATION_MODEL': ('generation_model', str),
            'ORCHESTRATOR_MAX_RISK_SCORE': ('max_risk_score', float),
            'ORCHESTRATOR_MAX_WORKFLOW_DURATION': ('max_workflow_duration_minutes', int),
            'ORCHESTRATOR_ENABLE_PLUGINS': ('enable_plugins', bool)
        }

        for env_var, (attr_name, attr_type) in env_mappings.items():
            env_value = os.getenv(env_var)
            if env_value is not None:
                try:
                    if attr_type == bool:
                        value = env_value.lower() in ('true', '1', 'yes', 'on')
                    else:
                        value = attr_type(env_value)

                    setattr(config, attr_name, value)
                except (ValueError, TypeError) as e:
                    logger.warning(f"Invalid value for {env_var}: {env_value}, error: {e}")

        return config

    def get_analysis_llm_config(self) -> LLMConfig:
        """Get LLM config for analysis tasks."""
        model = self.orchestrator_config.analysis_model or self.agent_config.llm_config.model

        return LLMConfig(
            model=model,
            temperature=0.1,  # Low temperature for consistent analysis
            max_tokens=4000,
            timeout=self.orchestrator_config.analysis_timeout
        )

    def get_generation_llm_config(self) -> LLMConfig:
        """Get LLM config for generation tasks."""
        model = self.orchestrator_config.generation_model or self.agent_config.llm_config.model

        return LLMConfig(
            model=model,
            temperature=0.3,  # Higher temperature for creative generation
            max_tokens=8000,
            timeout=self.orchestrator_config.generation_timeout
        )

    def validate_config(self) -> List[str]:
        """Validate orchestrator configuration."""
        errors = []

        # Validate timeouts
        if self.orchestrator_config.analysis_timeout <= 0:
            errors.append("analysis_timeout must be positive")

        if self.orchestrator_config.generation_timeout <= 0:
            errors.append("generation_timeout must be positive")

        # Validate limits
        if self.orchestrator_config.max_concurrent_analyses <= 0:
            errors.append("max_concurrent_analyses must be positive")

        if self.orchestrator_config.max_templates_per_request <= 0:
            errors.append("max_templates_per_request must be positive")

        if self.orchestrator_config.max_repository_size_mb <= 0:
            errors.append("max_repository_size_mb must be positive")

        # Validate risk score
        if not 0.0 <= self.orchestrator_config.max_risk_score <= 1.0:
            errors.append("max_risk_score must be between 0.0 and 1.0")

        # Validate cache settings
        if self.orchestrator_config.cache_ttl_hours <= 0:
            errors.append("cache_ttl_hours must be positive")

        if self.orchestrator_config.max_cache_size_mb <= 0:
            errors.append("max_cache_size_mb must be positive")

        return errors

    def get_repository_config(self) -> Dict[str, Any]:
        """Get repository-specific configuration."""
        return {
            'max_size_mb': self.orchestrator_config.max_repository_size_mb,
            'supported_providers': self.orchestrator_config.supported_providers,
            'clone_timeout': self.orchestrator_config.clone_timeout
        }

    def get_security_config(self) -> Dict[str, Any]:
        """Get security-specific configuration."""
        return {
            'enable_secret_scanning': self.orchestrator_config.enable_secret_scanning,
            'enable_vulnerability_scanning': self.orchestrator_config.enable_vulnerability_scanning,
            'max_risk_score': self.orchestrator_config.max_risk_score
        }

    def get_workflow_config(self) -> Dict[str, Any]:
        """Get workflow-specific configuration."""
        return {
            'max_duration_minutes': self.orchestrator_config.max_workflow_duration_minutes,
            'enable_parallel_execution': self.orchestrator_config.enable_parallel_execution,
            'max_retry_attempts': self.orchestrator_config.max_retry_attempts
        }
```

## Conclusion

The Orchestrator Agent system is comprehensively integrated with all major OpenHands components, providing seamless operation within the existing ecosystem while adding powerful multi-agent coordination capabilities. The integration follows OpenHands patterns and conventions, ensuring consistency and maintainability.

Key integration benefits:

1. **Seamless Operation**: Works with existing OpenHands infrastructure
2. **Consistent Patterns**: Follows established OpenHands conventions
3. **Scalable Architecture**: Leverages OpenHands scaling capabilities
4. **Security Integration**: Uses OpenHands security framework
5. **Configuration Management**: Integrates with OpenHands configuration system
6. **Event-Driven Communication**: Uses OpenHands event system
7. **Storage Integration**: Leverages OpenHands storage capabilities
8. **Frontend Integration**: Provides rich React-based user interface

This comprehensive integration ensures that the orchestrator system enhances OpenHands capabilities while maintaining the platform's core principles of modularity, scalability, and enterprise readiness.
