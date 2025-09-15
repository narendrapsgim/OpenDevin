# OpenHands Implementation Guide

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Core Components](#core-components)
3. [Backend Architecture](#backend-architecture)
4. [Frontend Architecture](#frontend-architecture)
5. [VSCode Extension](#vscode-extension)
6. [Data Flow and Communication](#data-flow-and-communication)
7. [Development Workflow](#development-workflow)
8. [Testing Strategy](#testing-strategy)
9. [Configuration Management](#configuration-management)
10. [Deployment](#deployment)
11. [Adding New Features](#adding-new-features)
12. [Security Considerations](#security-considerations)

## Architecture Overview

OpenHands is a comprehensive AI-powered software development platform consisting of three main components:

### High-Level Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │    Backend      │    │  VSCode Ext    │
│   (React)       │◄──►│   (FastAPI)     │    │  (TypeScript)   │
│                 │    │                 │    │                 │
│ - UI Components │    │ - Agent Hub     │    │ - Integration   │
│ - State Mgmt    │    │ - Runtime       │    │ - Commands      │
│ - API Client    │    │ - Event System  │    │ - UI Elements   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └──────────────►│   Docker        │◄─────────────┘
                        │   Runtime       │
                        │   Environment   │
                        └─────────────────┘
```

### Technology Stack
- **Backend**: Python 3.12+, FastAPI, Poetry, Docker
- **Frontend**: React 19, TypeScript, TanStack Query, Redux Toolkit, Vite
- **VSCode Extension**: TypeScript, VSCode Extension API
- **Runtime**: Docker containers, tmux sessions
- **Database**: File-based storage with optional cloud backends
- **Communication**: WebSockets, REST APIs, Server-Sent Events

## Core Components

### 1. Agent System (`openhands/agenthub/`)
The agent system is the core AI component that executes tasks:

#### Available Agents
- **CodeAct Agent**: General-purpose agent for code editing and execution
- **Browsing Agent**: Specialized for web browsing tasks
- **Visual Browsing Agent**: Enhanced browsing with visual capabilities
- **LOC Agent**: Lines-of-code focused agent
- **ReadOnly Agent**: Safe agent for read-only operations
- **Dummy Agent**: Testing and development agent

#### Agent Architecture
```python
# Base agent structure
class Agent:
    def __init__(self, llm: LLM):
        self.llm = llm
        self.memory = ConversationMemory()

    async def step(self, state: AgentState) -> Action:
        # Process current state and return next action
        pass
```

### 2. Event System (`openhands/events/`)
Events are the fundamental communication mechanism:

#### Event Types
- **Actions**: Commands that agents execute
  - `CmdRunAction`: Execute bash commands
  - `FileEditAction`: Edit files
  - `BrowseInteractiveAction`: Browser interactions
  - `MessageAction`: Send messages
  - `MCPAction`: Model Context Protocol actions

- **Observations**: Results from action execution
  - `CmdOutputObservation`: Command execution results
  - `FileReadObservation`: File content
  - `BrowserOutputObservation`: Browser interaction results
  - `ErrorObservation`: Error information

#### Event Flow
```
User Input → Action → Runtime Execution → Observation → Agent Processing → Next Action
```

### 3. Runtime System (`openhands/runtime/`)
Manages execution environments:

#### Runtime Types
- **Local Runtime**: Direct execution on host machine
- **Docker Runtime**: Containerized execution environment
- **E2B Runtime**: Cloud-based execution via E2B
- **Modal Runtime**: Serverless execution via Modal
- **Remote Runtime**: Custom remote execution environments

#### Runtime Components
- **Action Execution Server**: REST API for executing actions
- **File Viewer Server**: Serves files for browser viewing
- **Browser Integration**: BrowserGym for web interactions
- **MCP Integration**: Model Context Protocol support

### 4. Memory System (`openhands/memory/`)
Manages conversation history and context:

#### Memory Components
- **Conversation Memory**: Stores full conversation history
- **Condenser**: Summarizes long conversations to fit token limits
- **Memory View**: Provides filtered views of conversation history

#### Condenser Strategies
- **Truncation**: Simple removal of old messages
- **Summarization**: AI-powered conversation summarization
- **Selective Retention**: Keep important messages, summarize others

### 5. Server System (`openhands/server/`)
FastAPI-based backend server:

#### Key Components
- **Conversation Manager**: Handles conversation lifecycle
- **Session Management**: Manages user sessions and agent instances
- **WebSocket Handler**: Real-time communication with frontend
- **File Management**: Handles file operations and serving
- **Settings Management**: User preferences and configuration

## Backend Architecture

### Directory Structure
```
openhands/
├── agenthub/           # Agent implementations
├── cli/                # Command-line interface
├── controller/         # Agent control logic
├── core/               # Core utilities and schemas
├── events/             # Event system (Actions/Observations)
├── integrations/       # External service integrations
├── llm/                # Language model interfaces
├── memory/             # Conversation memory management
├── microagent/         # Microagent system
├── resolver/           # Issue resolution system
├── runtime/            # Execution environments
├── security/           # Security analysis and controls
├── server/             # FastAPI web server
├── storage/            # Data persistence layer
└── utils/              # Utility functions
```

### Key Backend Patterns

#### 1. Configuration Management
```python
# Configuration hierarchy
@dataclass
class OpenHandsConfig:
    core: CoreConfig
    llm: LLMConfig
    agent: AgentConfig
    runtime: RuntimeConfig
    security: SecurityConfig
```

#### 2. Event-Driven Architecture
```python
# Event processing pipeline
async def process_event(event: Event) -> List[Event]:
    if isinstance(event, Action):
        observation = await runtime.execute(event)
        return [observation]
    return []
```

#### 3. Plugin System
```python
# Runtime plugins
class RuntimePlugin:
    def initialize(self, runtime: Runtime) -> None:
        pass

    def finalize(self, runtime: Runtime) -> None:
        pass
```

### Database and Storage

#### Storage Backends
- **Local Storage**: File-based storage for development
- **S3 Storage**: AWS S3 for production deployments
- **Google Cloud Storage**: GCS for cloud deployments
- **Memory Storage**: In-memory for testing

#### Data Models
```python
# Core data models
@dataclass
class ConversationInfo:
    conversation_id: str
    title: str
    created_at: datetime
    last_updated_at: datetime
    status: ConversationStatus
```

## Frontend Architecture

### Directory Structure
```
frontend/src/
├── api/                # API client functions
├── components/         # Reusable UI components
├── hooks/              # Custom React hooks
├── routes/             # Page components and routing
├── services/           # Business logic services
├── state/              # Redux state management
├── types/              # TypeScript type definitions
├── utils/              # Utility functions
└── i18n/               # Internationalization
```

### State Management

#### Redux Store Structure
```typescript
interface RootState {
  agent: AgentState;           // Agent status and info
  browser: BrowserState;       // Browser tab state
  code: CodeState;             // Code editor state
  command: CommandState;       // Terminal state
  file: FileState;             // File explorer state
  jupyter: JupyterState;       // Jupyter notebook state
  metrics: MetricsState;       // Usage metrics
  security: SecurityState;     // Security analysis
  status: StatusState;         // Application status
}
```

#### TanStack Query Integration
```typescript
// Data fetching patterns
export const useConversations = () => {
  return useQuery({
    queryKey: ['conversations'],
    queryFn: () => OpenHandsApi.getConversations(),
  });
};

export const useCreateConversation = () => {
  return useMutation({
    mutationFn: OpenHandsApi.createConversation,
    onSuccess: () => {
      queryClient.invalidateQueries(['conversations']);
    },
  });
};
```

### Component Architecture

#### Component Hierarchy
```
App
├── RootLayout
│   ├── Header
│   ├── Sidebar
│   └── MainContent
│       ├── ConversationPanel
│       ├── TerminalTab
│       ├── BrowserTab
│       ├── JupyterTab
│       └── ChangesTab
└── SettingsModal
    ├── LLMSettings
    ├── APIKeysSettings
    ├── MCPSettings
    └── UserSettings
```

#### Key Frontend Patterns

1. **Custom Hooks for Business Logic**
```typescript
export const useConversationSubscription = (conversationId: string) => {
  const dispatch = useAppDispatch();

  useEffect(() => {
    const ws = new WebSocket(`/ws/${conversationId}`);
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      dispatch(addEvent(data));
    };
    return () => ws.close();
  }, [conversationId]);
};
```

2. **Component Composition**
```typescript
interface ActionMessageProps {
  action: Action;
  isLast: boolean;
}

export const ActionMessage: React.FC<ActionMessageProps> = ({ action, isLast }) => {
  return (
    <div className="action-message">
      <ActionHeader action={action} />
      <ActionContent action={action} />
      {isLast && <ActionStatus />}
    </div>
  );
};
```

### Routing and Navigation

#### Route Structure
```typescript
// React Router configuration
const routes = [
  {
    path: "/",
    element: <RootLayout />,
    children: [
      { index: true, element: <Home /> },
      { path: "conversation/:id", element: <Conversation /> },
      { path: "settings", element: <Settings /> },
      { path: "api-keys", element: <APIKeys /> },
      { path: "billing", element: <Billing /> },
    ],
  },
];
```

## VSCode Extension

### Extension Structure
```
openhands/integrations/vscode/
├── src/
│   ├── extension.ts        # Main extension entry point
│   └── test/               # Extension tests
├── package.json            # Extension manifest
├── tsconfig.json          # TypeScript configuration
└── README.md              # Extension documentation
```

### Extension Features
- **Command Integration**: Execute OpenHands commands from VSCode
- **Status Bar Integration**: Show OpenHands status
- **Output Channel**: Display OpenHands logs
- **Configuration**: Manage OpenHands settings

### Extension Architecture
```typescript
export function activate(context: vscode.ExtensionContext) {
  // Register commands
  const disposable = vscode.commands.registerCommand(
    'openhands.start',
    () => {
      // Start OpenHands session
    }
  );

  context.subscriptions.push(disposable);
}
```

## Data Flow and Communication

### WebSocket Communication
```
Frontend ←→ WebSocket ←→ Backend ←→ Agent ←→ Runtime
```

#### Message Types
1. **User Messages**: User input and commands
2. **Agent Actions**: Actions to be executed
3. **Observations**: Results from action execution
4. **Status Updates**: System status changes
5. **Error Messages**: Error information

### REST API Endpoints
```
GET    /api/conversations              # List conversations
POST   /api/conversations              # Create conversation
GET    /api/conversations/{id}         # Get conversation
DELETE /api/conversations/{id}         # Delete conversation
GET    /api/conversations/{id}/events  # Get conversation events
POST   /api/conversations/{id}/events  # Add event to conversation

GET    /api/settings                   # Get user settings
PUT    /api/settings                   # Update user settings

GET    /api/files                      # List files
GET    /api/files/{path}               # Get file content
PUT    /api/files/{path}               # Update file content
```

### Event Processing Pipeline
```python
# Simplified event processing
async def process_user_message(message: str, conversation_id: str):
    # 1. Create user message event
    user_event = MessageAction(content=message)

    # 2. Store event
    await event_store.add_event(conversation_id, user_event)

    # 3. Get agent response
    agent_action = await agent.step(user_event)

    # 4. Execute action in runtime
    observation = await runtime.execute(agent_action)

    # 5. Store results
    await event_store.add_event(conversation_id, agent_action)
    await event_store.add_event(conversation_id, observation)

    # 6. Broadcast to clients
    await websocket_manager.broadcast(conversation_id, {
        'action': agent_action,
        'observation': observation
    })
```

## Development Workflow

### Setup and Installation
```bash
# 1. Clone repository
git clone https://github.com/All-Hands-AI/OpenHands.git
cd OpenHands

# 2. Install dependencies and build
make build

# 3. Install pre-commit hooks
make install-pre-commit-hooks

# 4. Run application
make run
```

### Development Commands
```bash
# Backend development
poetry run uvicorn openhands.server.listen:app --reload

# Frontend development
cd frontend && npm run dev

# Run tests
poetry run pytest tests/unit/
cd frontend && npm test

# Linting
make lint
```

### Code Quality Standards

#### Pre-commit Hooks
- **Ruff**: Python linting and formatting
- **MyPy**: Python type checking
- **ESLint**: JavaScript/TypeScript linting
- **Prettier**: Code formatting
- **Type checking**: TypeScript validation

#### Testing Requirements
- **Unit Tests**: All new functions must have unit tests
- **Integration Tests**: API endpoints must have integration tests
- **E2E Tests**: Critical user flows must have end-to-end tests
- **Coverage**: Minimum 80% code coverage for new code

## Testing Strategy

### Test Structure
```
tests/
├── unit/                   # Unit tests
│   ├── agenthub/          # Agent tests
│   ├── events/            # Event system tests
│   ├── runtime/           # Runtime tests
│   └── server/            # Server tests
├── runtime/               # Runtime integration tests
└── e2e/                   # End-to-end tests
```

### Testing Patterns

#### Backend Testing
```python
# Unit test example
@pytest.mark.asyncio
async def test_agent_step():
    agent = CodeActAgent(llm=MockLLM())
    action = await agent.step(AgentState())
    assert isinstance(action, Action)

# Integration test example
@pytest.mark.asyncio
async def test_conversation_api():
    async with AsyncClient(app=app) as client:
        response = await client.post("/api/conversations")
        assert response.status_code == 201
```

#### Frontend Testing
```typescript
// Component test example
test('renders conversation list', () => {
  render(<ConversationList conversations={mockConversations} />);
  expect(screen.getByText('My Conversation')).toBeInTheDocument();
});

// Hook test example
test('useConversations fetches data', async () => {
  const { result } = renderHook(() => useConversations());
  await waitFor(() => {
    expect(result.current.data).toBeDefined();
  });
});
```

#### E2E Testing
```typescript
// Playwright test example
test('create and run conversation', async ({ page }) => {
  await page.goto('/');
  await page.click('[data-testid="new-conversation"]');
  await page.fill('[data-testid="message-input"]', 'Hello, world!');
  await page.click('[data-testid="send-button"]');
  await expect(page.locator('[data-testid="agent-response"]')).toBeVisible();
});
```

## Configuration Management

### Configuration Hierarchy
1. **Default Configuration**: Built-in defaults
2. **Config File**: `config.toml` file
3. **Environment Variables**: Runtime overrides
4. **CLI Arguments**: Command-line overrides
5. **UI Settings**: User interface settings

### Configuration Files

#### Main Configuration (`config.toml`)
```toml
[core]
workspace_base = "./workspace"
max_iterations = 100
cache_dir = "./.cache"

[llm]
model = "gpt-4o"
api_key = "your-api-key"
base_url = "https://api.openai.com/v1"
temperature = 0.0

[agent]
name = "CodeActAgent"
memory_enabled = true
max_memory_length = 10000

[runtime]
container_image = "docker.all-hands.dev/all-hands-ai/runtime:latest"
timeout = 120
enable_auto_lint = true

[security]
enable_security_analysis = true
confirmation_mode = false
```

#### Environment Variables
```bash
# Core settings
export WORKSPACE_BASE="/path/to/workspace"
export MAX_ITERATIONS=100

# LLM settings
export LLM_MODEL="gpt-4o"
export LLM_API_KEY="your-api-key"
export LLM_BASE_URL="https://api.openai.com/v1"

# Runtime settings
export RUNTIME="docker"
export SANDBOX_CONTAINER_IMAGE="custom-image:latest"

# Server settings
export BACKEND_HOST="0.0.0.0"
export BACKEND_PORT="3000"
export FRONTEND_PORT="3001"
```

## Deployment

### Local Development
```bash
# Standard development setup
make build
make run

# Docker development
make docker-dev

# Production-like local setup
make docker-run
```

### Production Deployment

#### Docker Compose
```yaml
services:
  openhands:
    image: openhands:latest
    ports:
      - "3000:3000"
    environment:
      - SANDBOX_RUNTIME_CONTAINER_IMAGE=runtime:latest
      - WORKSPACE_MOUNT_PATH=/workspace
    volumes:
      - /var/run/docker.sock:/var/run/docker.sock
      - ./workspace:/opt/workspace_base
      - ~/.openhands:/.openhands
```

#### Kubernetes Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: openhands
spec:
  replicas: 3
  selector:
    matchLabels:
      app: openhands
  template:
    metadata:
      labels:
        app: openhands
    spec:
      containers:
      - name: openhands
        image: openhands:latest
        ports:
        - containerPort: 3000
        env:
        - name: RUNTIME
          value: "kubernetes"
```

### Environment-Specific Configurations

#### Development
- Local runtime for fast iteration
- Debug logging enabled
- Hot reloading for frontend
- Mock services for external dependencies

#### Staging
- Docker runtime for consistency
- Production-like data volumes
- Integration with external services
- Performance monitoring

#### Production
- Kubernetes runtime for scalability
- Persistent storage for conversations
- Load balancing and auto-scaling
- Comprehensive monitoring and alerting

## Adding New Features

### 1. Adding a New Agent

#### Step 1: Create Agent Class
```python
# openhands/agenthub/my_agent/my_agent.py
from openhands.controller.agent import Agent
from openhands.core.schema import AgentState
from openhands.events.action import Action

class MyAgent(Agent):
    VERSION = "1.0"

    def __init__(self, llm):
        super().__init__(llm)
        self.specialized_capability = True

    async def step(self, state: AgentState) -> Action:
        # Implement agent logic
        return await self._generate_action(state)
```

#### Step 2: Register Agent
```python
# openhands/agenthub/my_agent/__init__.py
from .my_agent import MyAgent

__all__ = ["MyAgent"]
```

#### Step 3: Add to Agent Registry
```python
# openhands/agenthub/__init__.py
from .my_agent import MyAgent

AGENT_CLS_TO_FAKE_USER_RESPONSE_FN = {
    # ... existing agents
    "MyAgent": MyAgent,
}
```

### 2. Adding a New Action Type

#### Step 1: Define Action Class
```python
# openhands/events/action/my_action.py
from dataclasses import dataclass
from openhands.events.action.action import Action

@dataclass
class MyAction(Action):
    action: str = "my_action"
    parameter1: str = ""
    parameter2: int = 0

    @property
    def message(self) -> str:
        return f"Executing my action with {self.parameter1}"
```

#### Step 2: Define Observation Class
```python
# openhands/events/observation/my_observation.py
from dataclasses import dataclass
from openhands.events.observation.observation import Observation

@dataclass
class MyObservation(Observation):
    observation: str = "my_observation"
    result: str = ""
    success: bool = True

    @property
    def message(self) -> str:
        return f"My action result: {self.result}"
```

#### Step 3: Implement Runtime Handler
```python
# openhands/runtime/impl/action_handlers.py
async def handle_my_action(action: MyAction) -> MyObservation:
    try:
        # Implement action execution logic
        result = await execute_my_logic(action.parameter1, action.parameter2)
        return MyObservation(result=result, success=True)
    except Exception as e:
        return MyObservation(result=str(e), success=False)
```

#### Step 4: Register Action Handler
```python
# openhands/runtime/base.py
ACTION_HANDLERS = {
    # ... existing handlers
    "my_action": handle_my_action,
}
```

### 3. Adding Frontend Components

#### Step 1: Create Component
```typescript
// frontend/src/components/my-component.tsx
interface MyComponentProps {
  data: MyData;
  onAction: (action: string) => void;
}

export const MyComponent: React.FC<MyComponentProps> = ({ data, onAction }) => {
  return (
    <div className="my-component">
      <h3>{data.title}</h3>
      <button onClick={() => onAction('execute')}>
        Execute Action
      </button>
    </div>
  );
};
```

#### Step 2: Add to Action Handling
```typescript
// frontend/src/state/my-slice.ts
interface MyState {
  data: MyData[];
  loading: boolean;
  error: string | null;
}

const mySlice = createSlice({
  name: 'my',
  initialState,
  reducers: {
    setData: (state, action) => {
      state.data = action.payload;
    },
    setLoading: (state, action) => {
      state.loading = action.payload;
    },
  },
});
```

#### Step 3: Add API Integration
```typescript
// frontend/src/api/my-api.ts
export const MyApi = {
  getData: async (): Promise<MyData[]> => {
    const response = await openHandsAxios.get('/api/my-data');
    return response.data;
  },

  executeAction: async (action: string): Promise<void> => {
    await openHandsAxios.post('/api/my-action', { action });
  },
};
```

### 4. Adding New Settings

#### Step 1: Backend Settings Model
```python
# openhands/storage/data_models/settings.py
@dataclass
class Settings:
    # ... existing settings
    my_new_setting: bool = False
    my_setting_value: str = "default"
```

#### Step 2: Frontend Settings Types
```typescript
// frontend/src/types/settings.ts
export interface Settings {
  // ... existing settings
  myNewSetting: boolean;
  mySettingValue: string;
}

export interface ApiSettings {
  // ... existing settings
  my_new_setting: boolean;
  my_setting_value: string;
}
```

#### Step 3: Settings UI Component
```typescript
// frontend/src/routes/my-settings.tsx
export const MySettings: React.FC = () => {
  const { data: settings } = useSettings();
  const { mutate: saveSettings } = useSaveSettings();

  return (
    <div className="settings-section">
      <h2>My Settings</h2>
      <Switch
        isSelected={settings?.myNewSetting}
        onValueChange={(value) =>
          saveSettings({ ...settings, myNewSetting: value })
        }
      >
        Enable My Feature
      </Switch>
    </div>
  );
};
```

### 5. Adding New LLM Models

#### Step 1: Frontend Model Arrays
```typescript
// frontend/src/utils/verified-models.ts
export const VERIFIED_MODELS = [
  // ... existing models
  'my-provider/my-model',
];

export const VERIFIED_MY_PROVIDER_MODELS = [
  'my-model-1',
  'my-model-2',
];
```

#### Step 2: Backend Model Configuration
```python
# openhands/llm/llm.py
FUNCTION_CALLING_SUPPORTED_MODELS = [
    # ... existing models
    'my-provider/my-model',
]

# openhands/utils/llm.py
openhands_models = [
    # ... existing models
    'openhands/my-model',
]
```

#### Step 3: CLI Integration
```python
# openhands/cli/utils.py
VERIFIED_MY_PROVIDER_MODELS = [
    'my-model-1',
    'my-model-2',
]
```

## Security Considerations

### Security Analysis System
OpenHands includes a comprehensive security analysis system:

#### Security Analyzer
```python
# openhands/security/analyzer.py
class SecurityAnalyzer:
    def analyze_action(self, action: Action) -> SecurityRisk:
        # Analyze action for security risks
        pass

    def get_security_report(self) -> SecurityReport:
        # Generate security report
        pass
```

#### Security Policies
- **Confirmation Mode**: Require user confirmation for risky actions
- **Sandbox Isolation**: Execute code in isolated containers
- **File System Restrictions**: Limit file system access
- **Network Restrictions**: Control network access from runtime

### Best Practices

#### Input Validation
```python
# Always validate user inputs
def validate_file_path(path: str) -> bool:
    # Check for path traversal attacks
    if '..' in path or path.startswith('/'):
        return False
    return True
```

#### Secure Communication
```typescript
// Use secure WebSocket connections
const wsProtocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
const ws = new WebSocket(`${wsProtocol}//${host}/ws`);
```

#### Container Security
```dockerfile
# Use non-root user in containers
RUN useradd -m -s /bin/bash openhands
USER openhands
```

### Security Configuration
```toml
[security]
enable_security_analysis = true
confirmation_mode = true
allowed_file_extensions = [".py", ".js", ".ts", ".md"]
blocked_commands = ["rm -rf", "sudo", "chmod 777"]
max_file_size = 10485760  # 10MB
```

## Performance Optimization

### Backend Performance
- **Async/Await**: Use asynchronous programming throughout
- **Connection Pooling**: Reuse database and HTTP connections
- **Caching**: Cache frequently accessed data
- **Background Tasks**: Use background tasks for long-running operations

### Frontend Performance
- **Code Splitting**: Split code into smaller chunks
- **Lazy Loading**: Load components on demand
- **Memoization**: Use React.memo and useMemo for expensive operations
- **Virtual Scrolling**: Handle large lists efficiently

### Runtime Performance
- **Container Reuse**: Reuse containers when possible
- **Resource Limits**: Set appropriate CPU and memory limits
- **Cleanup**: Properly clean up resources after use

## Monitoring and Observability

### Logging
```python
# Structured logging
import logging
from openhands.core.logger import openhands_logger

openhands_logger.info("Action executed", extra={
    "action_type": action.action,
    "conversation_id": conversation_id,
    "duration_ms": duration
})
```

### Metrics
```python
# Performance metrics
from openhands.llm.metrics import LLMMetrics

metrics = LLMMetrics()
metrics.log_completion(
    model=model_name,
    prompt_tokens=prompt_tokens,
    completion_tokens=completion_tokens,
    duration=duration
)
```

### Health Checks
```python
# Health check endpoints
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow(),
        "version": __version__
    }
```

## Troubleshooting Guide

### Common Issues

#### 1. Build Failures
```bash
# Clear caches and rebuild
make clean
make build

# Check dependencies
make check-dependencies
```

#### 2. Runtime Issues
```bash
# Check Docker status
docker ps
docker logs openhands-runtime

# Reset runtime environment
docker system prune -f
```

#### 3. Frontend Issues
```bash
# Clear node modules and reinstall
cd frontend
rm -rf node_modules package-lock.json
npm install

# Check for TypeScript errors
npm run typecheck
```

#### 4. WebSocket Connection Issues
- Check firewall settings
- Verify backend is running
- Check browser console for errors
- Ensure WebSocket endpoint is accessible

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG
make run

# Run with verbose output
make run VERBOSE=1
```

## Contributing Guidelines

### Code Style
- Follow existing code patterns and conventions
- Use type hints in Python code
- Use TypeScript for all frontend code
- Write comprehensive docstrings and comments

### Pull Request Process
1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Run linting and tests
5. Submit pull request with description
6. Address review feedback

### Testing Requirements
- All new features must include tests
- Maintain or improve code coverage
- Test edge cases and error conditions
- Include integration tests for API changes

This implementation guide provides a comprehensive overview of the OpenHands architecture and development practices. Use it as a reference when adding new features or modifying existing functionality to ensure consistency and maintainability.
