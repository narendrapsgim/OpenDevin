# Orchestrator Feature Extension Guide

## Overview

This guide provides detailed instructions for extending the OpenHands Orchestrator Agent system with new features, capabilities, and integrations. The orchestrator system is designed with extensibility in mind, allowing developers to add new analysis capabilities, template types, repository providers, and workflow steps.

## Table of Contents

1. [Extension Architecture](#extension-architecture)
2. [Adding New Analysis Capabilities](#adding-new-analysis-capabilities)
3. [Creating Custom Templates](#creating-custom-templates)
4. [Adding Repository Providers](#adding-repository-providers)
5. [Extending Workflow Steps](#extending-workflow-steps)
6. [Frontend Extensions](#frontend-extensions)
7. [API Extensions](#api-extensions)
8. [Testing Extensions](#testing-extensions)
9. [Best Practices](#best-practices)
10. [Examples](#examples)

## Extension Architecture

### Plugin System Design

The orchestrator system uses a modular plugin architecture that allows for easy extension without modifying core components:

```
┌─────────────────────────────────────────────────────────────────┐
│                    Extension Points                             │
├─────────────────────────────────────────────────────────────────┤
│  Analysis Plugins                                               │
│  ├── Language Detectors                                         │
│  ├── Framework Analyzers                                        │
│  ├── Security Scanners                                          │
│  └── Custom Analyzers                                           │
├─────────────────────────────────────────────────────────────────┤
│  Template Plugins                                               │
│  ├── Template Definitions                                       │
│  ├── Parameter Extractors                                       │
│  ├── Validators                                                 │
│  └── Post-processors                                            │
├─────────────────────────────────────────────────────────────────┤
│  Provider Plugins                                               │
│  ├── Repository Clients                                         │
│  ├── Authentication Handlers                                    │
│  └── API Integrations                                           │
├─────────────────────────────────────────────────────────────────┤
│  Workflow Plugins                                               │
│  ├── Custom Steps                                               │
│  ├── Parallel Executors                                         │
│  └── Result Processors                                          │
└─────────────────────────────────────────────────────────────────┘
```

### Extension Registration

Extensions are registered through a plugin registry system:

```python
# openhands/agenthub/orchestrator_agent/plugins/registry.py
class PluginRegistry:
    """Registry for orchestrator plugins."""

    def __init__(self):
        self.analyzers: dict[str, Type[AnalyzerPlugin]] = {}
        self.templates: dict[str, Type[TemplatePlugin]] = {}
        self.providers: dict[str, Type[ProviderPlugin]] = {}
        self.workflow_steps: dict[str, Type[WorkflowStepPlugin]] = {}

    def register_analyzer(self, name: str, plugin_class: Type[AnalyzerPlugin]):
        """Register an analysis plugin."""
        self.analyzers[name] = plugin_class

    def register_template(self, name: str, plugin_class: Type[TemplatePlugin]):
        """Register a template plugin."""
        self.templates[name] = plugin_class

    def register_provider(self, name: str, plugin_class: Type[ProviderPlugin]):
        """Register a repository provider plugin."""
        self.providers[name] = plugin_class

    def register_workflow_step(self, name: str, plugin_class: Type[WorkflowStepPlugin]):
        """Register a workflow step plugin."""
        self.workflow_steps[name] = plugin_class

# Global plugin registry
plugin_registry = PluginRegistry()
```

## Adding New Analysis Capabilities

### 1. Creating Analysis Plugins

Analysis plugins extend the tech stack analyzer with new capabilities:

```python
# openhands/agenthub/orchestrator_agent/plugins/analyzers/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict, List
from ..types import TechStackAnalysis, RepositoryInfo

class AnalyzerPlugin(ABC):
    """Base class for analysis plugins."""

    def __init__(self, config: dict[str, Any] = None):
        self.config = config or {}

    @abstractmethod
    async def analyze(self, repo_info: RepositoryInfo, repo_path: str) -> dict[str, Any]:
        """
        Perform analysis on the repository.

        Args:
            repo_info: Repository metadata
            repo_path: Local path to repository

        Returns:
            Analysis results dictionary
        """
        pass

    @abstractmethod
    def get_supported_languages(self) -> list[str]:
        """Return list of supported programming languages."""
        pass

    @abstractmethod
    def get_confidence_score(self, analysis_result: dict[str, Any]) -> float:
        """Calculate confidence score for the analysis."""
        pass
```

### 2. Example: Security Scanner Plugin

```python
# openhands/agenthub/orchestrator_agent/plugins/analyzers/security_scanner.py
import os
import subprocess
from typing import Any, Dict, List
from .base import AnalyzerPlugin
from ..types import RepositoryInfo

class SecurityScannerPlugin(AnalyzerPlugin):
    """Plugin for security vulnerability scanning."""

    def __init__(self, config: dict[str, Any] = None):
        super().__init__(config)
        self.scanners = {
            'python': ['bandit', 'safety'],
            'javascript': ['npm audit', 'snyk'],
            'java': ['spotbugs', 'dependency-check'],
            'go': ['gosec', 'nancy']
        }

    async def analyze(self, repo_info: RepositoryInfo, repo_path: str) -> dict[str, Any]:
        """Perform security analysis."""
        results = {
            'vulnerabilities': [],
            'security_issues': [],
            'recommendations': [],
            'risk_score': 0.0
        }

        # Detect languages in repository
        languages = await self._detect_languages(repo_path)

        for language in languages:
            if language in self.scanners:
                lang_results = await self._scan_language(repo_path, language)
                results['vulnerabilities'].extend(lang_results.get('vulnerabilities', []))
                results['security_issues'].extend(lang_results.get('issues', []))

        # Calculate risk score
        results['risk_score'] = self._calculate_risk_score(results)

        # Generate recommendations
        results['recommendations'] = self._generate_recommendations(results)

        return results

    async def _detect_languages(self, repo_path: str) -> list[str]:
        """Detect programming languages in repository."""
        languages = []

        for root, dirs, files in os.walk(repo_path):
            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext == '.py':
                    languages.append('python')
                elif ext in ['.js', '.jsx']:
                    languages.append('javascript')
                elif ext == '.java':
                    languages.append('java')
                elif ext == '.go':
                    languages.append('go')

        return list(set(languages))

    async def _scan_language(self, repo_path: str, language: str) -> dict[str, Any]:
        """Scan specific language for security issues."""
        results = {'vulnerabilities': [], 'issues': []}

        scanners = self.scanners.get(language, [])

        for scanner in scanners:
            try:
                # Run security scanner
                result = subprocess.run(
                    scanner.split(),
                    cwd=repo_path,
                    capture_output=True,
                    text=True,
                    timeout=300
                )

                if result.returncode == 0:
                    # Parse scanner output
                    parsed_results = self._parse_scanner_output(scanner, result.stdout)
                    results['vulnerabilities'].extend(parsed_results.get('vulnerabilities', []))
                    results['issues'].extend(parsed_results.get('issues', []))

            except (subprocess.TimeoutExpired, FileNotFoundError):
                # Scanner not available or timed out
                continue

        return results

    def _parse_scanner_output(self, scanner: str, output: str) -> dict[str, Any]:
        """Parse scanner output into structured format."""
        # Implementation depends on specific scanner format
        return {'vulnerabilities': [], 'issues': []}

    def _calculate_risk_score(self, results: dict[str, Any]) -> float:
        """Calculate overall risk score."""
        vuln_count = len(results['vulnerabilities'])
        issue_count = len(results['security_issues'])

        # Simple scoring algorithm
        risk_score = min(1.0, (vuln_count * 0.3 + issue_count * 0.1))
        return risk_score

    def _generate_recommendations(self, results: dict[str, Any]) -> list[str]:
        """Generate security recommendations."""
        recommendations = []

        if results['vulnerabilities']:
            recommendations.append("Update dependencies to fix known vulnerabilities")

        if results['security_issues']:
            recommendations.append("Review and fix security issues in code")

        if results['risk_score'] > 0.7:
            recommendations.append("Consider comprehensive security audit")

        return recommendations

    def get_supported_languages(self) -> list[str]:
        """Return supported languages."""
        return list(self.scanners.keys())

    def get_confidence_score(self, analysis_result: dict[str, Any]) -> float:
        """Calculate confidence score."""
        # Higher confidence if multiple scanners were used
        vuln_count = len(analysis_result.get('vulnerabilities', []))
        issue_count = len(analysis_result.get('security_issues', []))

        if vuln_count > 0 or issue_count > 0:
            return 0.9  # High confidence in findings
        else:
            return 0.7  # Medium confidence in clean results

# Register the plugin
from ..plugins.registry import plugin_registry
plugin_registry.register_analyzer('security_scanner', SecurityScannerPlugin)
```

### 3. Integrating Analysis Plugins

Update the tech stack analyzer to use plugins:

```python
# openhands/agenthub/orchestrator_agent/tech_stack_analyzer.py
from .plugins.registry import plugin_registry

class TechStackAnalyzerAgent:
    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        # ... existing initialization ...

        # Load analysis plugins
        self.analysis_plugins = {}
        for name, plugin_class in plugin_registry.analyzers.items():
            self.analysis_plugins[name] = plugin_class(config.get('plugins', {}).get(name, {}))

    async def _analyze_repository_content(self, repo_info: RepositoryInfo, repo_path: str) -> TechStackAnalysis:
        """Enhanced analysis with plugins."""
        # ... existing analysis logic ...

        # Run analysis plugins
        plugin_results = {}
        for name, plugin in self.analysis_plugins.items():
            try:
                result = await plugin.analyze(repo_info, repo_path)
                plugin_results[name] = result
            except Exception as e:
                logger.warning(f"Plugin {name} failed: {e}")

        # Integrate plugin results into main analysis
        analysis = self._integrate_plugin_results(base_analysis, plugin_results)

        return analysis

    def _integrate_plugin_results(self, base_analysis: TechStackAnalysis, plugin_results: dict[str, Any]) -> TechStackAnalysis:
        """Integrate plugin results into main analysis."""
        # Security scanner results
        if 'security_scanner' in plugin_results:
            security_results = plugin_results['security_scanner']
            base_analysis.security_configs.extend(security_results.get('recommendations', []))
            base_analysis.secrets_detected.extend(security_results.get('vulnerabilities', []))

        # Add other plugin integrations...

        return base_analysis
```

## Creating Custom Templates

### 1. Template Plugin Architecture

```python
# openhands/agenthub/orchestrator_agent/plugins/templates/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict, List
from ..types import TechStackAnalysis, YamlGenerationResult

class TemplatePlugin(ABC):
    """Base class for template plugins."""

    def __init__(self, config: dict[str, Any] = None):
        self.config = config or {}

    @abstractmethod
    def get_template_info(self) -> dict[str, Any]:
        """Return template metadata."""
        pass

    @abstractmethod
    def extract_parameters(self, analysis: TechStackAnalysis) -> dict[str, Any]:
        """Extract parameters from tech stack analysis."""
        pass

    @abstractmethod
    def validate_parameters(self, parameters: dict[str, Any]) -> list[str]:
        """Validate parameters and return list of errors."""
        pass

    @abstractmethod
    async def generate(self, parameters: dict[str, Any]) -> YamlGenerationResult:
        """Generate YAML from parameters."""
        pass

    @abstractmethod
    def get_supported_languages(self) -> list[str]:
        """Return supported programming languages."""
        pass
```

### 2. Example: Istio Service Mesh Template

```python
# openhands/agenthub/orchestrator_agent/plugins/templates/istio_service_mesh.py
from typing import Any, Dict, List
from jinja2 import Template
from .base import TemplatePlugin
from ..types import TechStackAnalysis, YamlGenerationResult, GeneratedFile

class IstioServiceMeshPlugin(TemplatePlugin):
    """Plugin for generating Istio service mesh configurations."""

    def __init__(self, config: dict[str, Any] = None):
        super().__init__(config)
        self.templates = self._load_templates()

    def get_template_info(self) -> dict[str, Any]:
        """Return template metadata."""
        return {
            'name': 'Istio Service Mesh',
            'description': 'Generate Istio service mesh configuration for microservices',
            'version': '1.0.0',
            'author': 'OpenHands',
            'tags': ['istio', 'service-mesh', 'kubernetes', 'microservices'],
            'supported_languages': ['python', 'java', 'go', 'javascript', 'csharp'],
            'parameters': {
                'service_name': {
                    'type': 'string',
                    'required': True,
                    'description': 'Name of the service'
                },
                'namespace': {
                    'type': 'string',
                    'required': False,
                    'default': 'default',
                    'description': 'Kubernetes namespace'
                },
                'port': {
                    'type': 'integer',
                    'required': True,
                    'description': 'Service port'
                },
                'enable_mtls': {
                    'type': 'boolean',
                    'required': False,
                    'default': True,
                    'description': 'Enable mutual TLS'
                },
                'traffic_policy': {
                    'type': 'string',
                    'required': False,
                    'default': 'round_robin',
                    'enum': ['round_robin', 'least_conn', 'random', 'passthrough'],
                    'description': 'Load balancing policy'
                },
                'circuit_breaker': {
                    'type': 'object',
                    'required': False,
                    'properties': {
                        'max_connections': {'type': 'integer', 'default': 100},
                        'max_requests': {'type': 'integer', 'default': 10},
                        'max_retries': {'type': 'integer', 'default': 3}
                    }
                }
            }
        }

    def extract_parameters(self, analysis: TechStackAnalysis) -> dict[str, Any]:
        """Extract parameters from tech stack analysis."""
        parameters = {}

        # Extract service name from project name
        if analysis.project_name:
            parameters['service_name'] = analysis.project_name.lower().replace('_', '-')

        # Extract port from detected ports
        if analysis.detected_ports:
            parameters['port'] = analysis.detected_ports[0]
        else:
            # Default ports based on framework
            if 'django' in analysis.frameworks or 'flask' in analysis.frameworks:
                parameters['port'] = 8000
            elif 'express' in analysis.frameworks or 'react' in analysis.frameworks:
                parameters['port'] = 3000
            elif 'spring' in analysis.frameworks:
                parameters['port'] = 8080
            else:
                parameters['port'] = 8080

        # Enable mTLS by default for production services
        parameters['enable_mtls'] = True

        # Set traffic policy based on service type
        if 'database' in analysis.frameworks or 'redis' in analysis.frameworks:
            parameters['traffic_policy'] = 'least_conn'
        else:
            parameters['traffic_policy'] = 'round_robin'

        # Configure circuit breaker based on service complexity
        complexity_score = len(analysis.dependencies) + len(analysis.frameworks)
        if complexity_score > 10:
            parameters['circuit_breaker'] = {
                'max_connections': 50,
                'max_requests': 5,
                'max_retries': 2
            }
        else:
            parameters['circuit_breaker'] = {
                'max_connections': 100,
                'max_requests': 10,
                'max_retries': 3
            }

        return parameters

    def validate_parameters(self, parameters: dict[str, Any]) -> list[str]:
        """Validate parameters."""
        errors = []

        # Validate required parameters
        if not parameters.get('service_name'):
            errors.append("service_name is required")

        if not parameters.get('port'):
            errors.append("port is required")

        # Validate parameter types and values
        if 'port' in parameters:
            port = parameters['port']
            if not isinstance(port, int) or port < 1 or port > 65535:
                errors.append("port must be an integer between 1 and 65535")

        if 'traffic_policy' in parameters:
            valid_policies = ['round_robin', 'least_conn', 'random', 'passthrough']
            if parameters['traffic_policy'] not in valid_policies:
                errors.append(f"traffic_policy must be one of: {', '.join(valid_policies)}")

        # Validate service name format
        if 'service_name' in parameters:
            service_name = parameters['service_name']
            if not isinstance(service_name, str) or not service_name.replace('-', '').replace('_', '').isalnum():
                errors.append("service_name must contain only alphanumeric characters, hyphens, and underscores")

        return errors

    async def generate(self, parameters: dict[str, Any]) -> YamlGenerationResult:
        """Generate Istio configuration YAML."""
        try:
            generated_files = []

            # Generate VirtualService
            virtual_service = self._generate_virtual_service(parameters)
            generated_files.append(GeneratedFile(
                filename=f"{parameters['service_name']}-virtualservice.yaml",
                content=virtual_service,
                description="Istio VirtualService configuration"
            ))

            # Generate DestinationRule
            destination_rule = self._generate_destination_rule(parameters)
            generated_files.append(GeneratedFile(
                filename=f"{parameters['service_name']}-destinationrule.yaml",
                content=destination_rule,
                description="Istio DestinationRule configuration"
            ))

            # Generate PeerAuthentication if mTLS is enabled
            if parameters.get('enable_mtls', True):
                peer_auth = self._generate_peer_authentication(parameters)
                generated_files.append(GeneratedFile(
                    filename=f"{parameters['service_name']}-peerauthentication.yaml",
                    content=peer_auth,
                    description="Istio PeerAuthentication configuration"
                ))

            # Generate ServiceEntry if external dependencies detected
            if self._has_external_dependencies(parameters):
                service_entry = self._generate_service_entry(parameters)
                generated_files.append(GeneratedFile(
                    filename=f"{parameters['service_name']}-serviceentry.yaml",
                    content=service_entry,
                    description="Istio ServiceEntry configuration"
                ))

            return YamlGenerationResult(
                template_type='istio_service_mesh',
                files=generated_files,
                parameters_used=parameters,
                success=True
            )

        except Exception as e:
            return YamlGenerationResult(
                template_type='istio_service_mesh',
                files=[],
                parameters_used=parameters,
                success=False,
                errors=[f"Template generation failed: {str(e)}"]
            )

    def _load_templates(self) -> dict[str, Template]:
        """Load Jinja2 templates."""
        templates = {}

        # VirtualService template
        templates['virtual_service'] = Template('''
apiVersion: networking.istio.io/v1beta1
kind: VirtualService
metadata:
  name: {{ service_name }}
  namespace: {{ namespace }}
spec:
  hosts:
  - {{ service_name }}
  http:
  - match:
    - uri:
        prefix: /
    route:
    - destination:
        host: {{ service_name }}
        port:
          number: {{ port }}
    retries:
      attempts: {{ circuit_breaker.max_retries }}
      perTryTimeout: 30s
    timeout: 60s
'''.strip())

        # DestinationRule template
        templates['destination_rule'] = Template('''
apiVersion: networking.istio.io/v1beta1
kind: DestinationRule
metadata:
  name: {{ service_name }}
  namespace: {{ namespace }}
spec:
  host: {{ service_name }}
  trafficPolicy:
    loadBalancer:
      simple: {{ traffic_policy.upper() }}
    connectionPool:
      tcp:
        maxConnections: {{ circuit_breaker.max_connections }}
      http:
        http1MaxPendingRequests: {{ circuit_breaker.max_requests }}
        maxRequestsPerConnection: {{ circuit_breaker.max_requests }}
    outlierDetection:
      consecutiveErrors: 3
      interval: 30s
      baseEjectionTime: 30s
      maxEjectionPercent: 50
'''.strip())

        # PeerAuthentication template
        templates['peer_authentication'] = Template('''
apiVersion: security.istio.io/v1beta1
kind: PeerAuthentication
metadata:
  name: {{ service_name }}
  namespace: {{ namespace }}
spec:
  selector:
    matchLabels:
      app: {{ service_name }}
  mtls:
    mode: STRICT
'''.strip())

        return templates

    def _generate_virtual_service(self, parameters: dict[str, Any]) -> str:
        """Generate VirtualService YAML."""
        return self.templates['virtual_service'].render(**parameters)

    def _generate_destination_rule(self, parameters: dict[str, Any]) -> str:
        """Generate DestinationRule YAML."""
        return self.templates['destination_rule'].render(**parameters)

    def _generate_peer_authentication(self, parameters: dict[str, Any]) -> str:
        """Generate PeerAuthentication YAML."""
        return self.templates['peer_authentication'].render(**parameters)

    def _generate_service_entry(self, parameters: dict[str, Any]) -> str:
        """Generate ServiceEntry YAML for external dependencies."""
        # Implementation for external service entries
        return ""

    def _has_external_dependencies(self, parameters: dict[str, Any]) -> bool:
        """Check if service has external dependencies."""
        # Logic to detect external dependencies
        return False

    def get_supported_languages(self) -> list[str]:
        """Return supported languages."""
        return ['python', 'java', 'go', 'javascript', 'csharp']

# Register the plugin
from ..plugins.registry import plugin_registry
plugin_registry.register_template('istio_service_mesh', IstioServiceMeshPlugin)
```

### 3. Template Registry Integration

Update the template registry to support plugins:

```python
# openhands/agenthub/orchestrator_agent/template_registry.py
from .plugins.registry import plugin_registry

class TemplateRegistry:
    def __init__(self):
        # ... existing initialization ...

        # Load template plugins
        self.template_plugins = {}
        for name, plugin_class in plugin_registry.templates.items():
            self.template_plugins[name] = plugin_class()

    def get_available_templates(self) -> dict[str, dict[str, Any]]:
        """Get all available templates including plugins."""
        templates = dict(self.builtin_templates)

        # Add plugin templates
        for name, plugin in self.template_plugins.items():
            templates[name] = plugin.get_template_info()

        return templates

    async def generate_yaml(self, template_type: str, parameters: dict[str, Any]) -> YamlGenerationResult:
        """Generate YAML using builtin or plugin templates."""
        if template_type in self.template_plugins:
            # Use plugin template
            plugin = self.template_plugins[template_type]

            # Validate parameters
            errors = plugin.validate_parameters(parameters)
            if errors:
                return YamlGenerationResult(
                    template_type=template_type,
                    success=False,
                    errors=errors
                )

            # Generate YAML
            return await plugin.generate(parameters)
        else:
            # Use builtin template
            return await self._generate_builtin_yaml(template_type, parameters)
```

## Adding Repository Providers

### 1. Provider Plugin Architecture

```python
# openhands/agenthub/orchestrator_agent/plugins/providers/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from ..types import RepositoryInfo, RepositoryProvider

class ProviderPlugin(ABC):
    """Base class for repository provider plugins."""

    def __init__(self, config: dict[str, Any] = None):
        self.config = config or {}

    @abstractmethod
    def get_provider_info(self) -> dict[str, Any]:
        """Return provider metadata."""
        pass

    @abstractmethod
    async def get_repository_info(self, repository: str) -> RepositoryInfo:
        """Get repository information."""
        pass

    @abstractmethod
    async def get_accessible_repositories(self) -> list[str]:
        """Get list of accessible repositories."""
        pass

    @abstractmethod
    async def can_access_repository(self, repository: str) -> bool:
        """Check if repository is accessible."""
        pass

    @abstractmethod
    async def clone_repository(self, repo_info: RepositoryInfo, target_dir: str) -> str:
        """Clone repository to local directory."""
        pass

    @abstractmethod
    def supports_authentication(self) -> list[str]:
        """Return supported authentication methods."""
        pass
```

### 2. Example: Azure DevOps Provider

```python
# openhands/agenthub/orchestrator_agent/plugins/providers/azure_devops.py
import os
import base64
from typing import Any, Dict, List, Optional
import aiohttp
from .base import ProviderPlugin
from ..types import RepositoryInfo, RepositoryProvider

class AzureDevOpsProviderPlugin(ProviderPlugin):
    """Plugin for Azure DevOps repository access."""

    def __init__(self, config: dict[str, Any] = None):
        super().__init__(config)
        self.personal_access_token = os.getenv('AZURE_DEVOPS_PAT')
        self.organization = config.get('organization') if config else None
        self.api_base = 'https://dev.azure.com'

    def get_provider_info(self) -> dict[str, Any]:
        """Return provider metadata."""
        return {
            'name': 'Azure DevOps',
            'provider': RepositoryProvider.AZURE_DEVOPS,
            'description': 'Microsoft Azure DevOps Services',
            'supported_auth': ['personal_access_token', 'oauth'],
            'api_version': '6.0',
            'features': [
                'repository_access',
                'pull_requests',
                'work_items',
                'pipelines',
                'artifacts'
            ]
        }

    async def get_repository_info(self, repository: str) -> RepositoryInfo:
        """Get repository information from Azure DevOps."""
        org, project, repo = self._parse_repository_identifier(repository)

        url = f"{self.api_base}/{org}/{project}/_apis/git/repositories/{repo}"

        async with aiohttp.ClientSession() as session:
            headers = self._get_auth_headers()

            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return self._parse_repository_data(data)
                elif response.status == 404:
                    raise RepositoryNotFoundError(f"Repository {repository} not found")
                elif response.status == 403:
                    raise RepositoryAccessError(f"Access denied to repository {repository}")
                else:
                    raise RepositoryAccessError(f"Failed to access repository: {response.status}")

    async def get_accessible_repositories(self) -> list[str]:
        """Get list of accessible repositories."""
        if not self.organization:
            # Get all organizations for the user
            orgs = await self._get_user_organizations()
        else:
            orgs = [self.organization]

        repositories = []

        for org in orgs:
            org_repos = await self._get_organization_repositories(org)
            repositories.extend(org_repos)

        return repositories

    async def can_access_repository(self, repository: str) -> bool:
        """Check if repository is accessible."""
        try:
            await self.get_repository_info(repository)
            return True
        except (RepositoryNotFoundError, RepositoryAccessError):
            return False

    async def clone_repository(self, repo_info: RepositoryInfo, target_dir: str) -> str:
        """Clone repository using Git."""
        import subprocess

        # Prepare clone URL with authentication
        clone_url = self._prepare_clone_url(repo_info)

        # Clone repository
        result = subprocess.run([
            'git', 'clone', clone_url, target_dir
        ], capture_output=True, text=True)

        if result.returncode != 0:
            raise RepositoryAccessError(f"Failed to clone repository: {result.stderr}")

        return target_dir

    def supports_authentication(self) -> list[str]:
        """Return supported authentication methods."""
        return ['personal_access_token', 'oauth']

    def _parse_repository_identifier(self, repository: str) -> tuple[str, str, str]:
        """Parse Azure DevOps repository identifier."""
        # Format: organization/project/repository
        parts = repository.split('/')
        if len(parts) != 3:
            raise ValueError(f"Invalid Azure DevOps repository format: {repository}")

        return parts[0], parts[1], parts[2]

    def _get_auth_headers(self) -> dict[str, str]:
        """Get authentication headers."""
        if self.personal_access_token:
            # Encode PAT for basic auth
            auth_string = f":{self.personal_access_token}"
            encoded_auth = base64.b64encode(auth_string.encode()).decode()

            return {
                'Authorization': f'Basic {encoded_auth}',
                'Content-Type': 'application/json'
            }
        else:
            raise RepositoryAccessError("No authentication token provided")

    def _parse_repository_data(self, data: dict[str, Any]) -> RepositoryInfo:
        """Parse Azure DevOps repository data."""
        return RepositoryInfo(
            name=data['name'],
            full_name=f"{data['project']['name']}/{data['name']}",
            provider=RepositoryProvider.AZURE_DEVOPS,
            url=data['webUrl'],
            clone_url=data['remoteUrl'],
            default_branch=data.get('defaultBranch', 'refs/heads/main').replace('refs/heads/', ''),
            description=data.get('description'),
            private=not data.get('isPublic', False),
            size=data.get('size', 0)
        )

    def _prepare_clone_url(self, repo_info: RepositoryInfo) -> str:
        """Prepare clone URL with authentication."""
        if self.personal_access_token:
            # Insert PAT into clone URL
            clone_url = repo_info.clone_url
            if clone_url.startswith('https://'):
                # Insert credentials
                clone_url = clone_url.replace('https://', f'https://:{self.personal_access_token}@')
            return clone_url
        else:
            return repo_info.clone_url

    async def _get_user_organizations(self) -> list[str]:
        """Get organizations accessible to the user."""
        url = f"{self.api_base}/_apis/accounts"

        async with aiohttp.ClientSession() as session:
            headers = self._get_auth_headers()

            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return [account['accountName'] for account in data['value']]
                else:
                    return []

    async def _get_organization_repositories(self, organization: str) -> list[str]:
        """Get repositories for an organization."""
        url = f"{self.api_base}/{organization}/_apis/git/repositories"

        async with aiohttp.ClientSession() as session:
            headers = self._get_auth_headers()

            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return [
                        f"{organization}/{repo['project']['name']}/{repo['name']}"
                        for repo in data['value']
                    ]
                else:
                    return []

# Register the plugin
from ..plugins.registry import plugin_registry
plugin_registry.register_provider('azure_devops', AzureDevOpsProviderPlugin)
```

### 3. Repository Client Integration

Update the repository client to use provider plugins:

```python
# openhands/agenthub/orchestrator_agent/repository_client.py
from .plugins.registry import plugin_registry

class RepositoryClient:
    def __init__(self):
        # ... existing initialization ...

        # Load provider plugins
        self.provider_plugins = {}
        for name, plugin_class in plugin_registry.providers.items():
            self.provider_plugins[name] = plugin_class()

    async def get_repository_info(self, repository: str) -> RepositoryInfo:
        """Get repository info using appropriate provider."""
        provider = self._detect_provider(repository)

        if provider in self.provider_plugins:
            # Use plugin provider
            plugin = self.provider_plugins[provider]
            return await plugin.get_repository_info(repository)
        else:
            # Use builtin provider
            return await self._get_builtin_repository_info(repository)

    def _detect_provider(self, repository: str) -> str:
        """Detect repository provider from URL or format."""
        if 'dev.azure.com' in repository or len(repository.split('/')) == 3:
            return 'azure_devops'
        elif 'github.com' in repository:
            return 'github'
        elif 'gitlab.com' in repository:
            return 'gitlab'
        elif 'bitbucket.org' in repository:
            return 'bitbucket'
        else:
            return 'unknown'
```

## Extending Workflow Steps

### 1. Workflow Step Plugin Architecture

```python
# openhands/agenthub/orchestrator_agent/plugins/workflow_steps/base.py
from abc import ABC, abstractmethod
from typing import Any, Dict
from ..types import WorkflowStep

class WorkflowStepPlugin(ABC):
    """Base class for workflow step plugins."""

    def __init__(self, config: dict[str, Any] = None):
        self.config = config or {}

    @abstractmethod
    def get_step_info(self) -> dict[str, Any]:
        """Return step metadata."""
        pass

    @abstractmethod
    async def execute(self, step: WorkflowStep, context: dict[str, Any]) -> dict[str, Any]:
        """Execute the workflow step."""
        pass

    @abstractmethod
    def validate_parameters(self, parameters: dict[str, Any]) -> list[str]:
        """Validate step parameters."""
        pass

    @abstractmethod
    def get_required_context(self) -> list[str]:
        """Return required context keys."""
        pass
```

### 2. Example: Notification Step Plugin

```python
# openhands/agenthub/orchestrator_agent/plugins/workflow_steps/notification.py
import aiohttp
from typing import Any, Dict
from .base import WorkflowStepPlugin
from ..types import WorkflowStep

class NotificationStepPlugin(WorkflowStepPlugin):
    """Plugin for sending notifications during workflow execution."""

    def get_step_info(self) -> dict[str, Any]:
        """Return step metadata."""
        return {
            'name': 'Notification Step',
            'description': 'Send notifications via various channels',
            'version': '1.0.0',
            'supported_channels': ['slack', 'email', 'webhook', 'teams'],
            'parameters': {
                'channel': {
                    'type': 'string',
                    'required': True,
                    'enum': ['slack', 'email', 'webhook', 'teams'],
                    'description': 'Notification channel'
                },
                'message': {
                    'type': 'string',
                    'required': True,
                    'description': 'Notification message'
                },
                'webhook_url': {
                    'type': 'string',
                    'required': False,
                    'description': 'Webhook URL for webhook channel'
                },
                'email_recipients': {
                    'type': 'array',
                    'items': {'type': 'string'},
                    'required': False,
                    'description': 'Email recipients'
                }
            }
        }

    async def execute(self, step: WorkflowStep, context: dict[str, Any]) -> dict[str, Any]:
        """Execute notification step."""
        parameters = step.parameters
        channel = parameters['channel']
        message = parameters['message']

        # Replace context variables in message
        formatted_message = self._format_message(message, context)

        try:
            if channel == 'slack':
                await self._send_slack_notification(formatted_message, parameters)
            elif channel == 'email':
                await self._send_email_notification(formatted_message, parameters)
            elif channel == 'webhook':
                await self._send_webhook_notification(formatted_message, parameters)
            elif channel == 'teams':
                await self._send_teams_notification(formatted_message, parameters)

            return {
                'status': 'success',
                'message': f'Notification sent via {channel}',
                'channel': channel
            }

        except Exception as e:
            return {
                'status': 'error',
                'message': f'Failed to send notification: {str(e)}',
                'channel': channel
            }

    def validate_parameters(self, parameters: dict[str, Any]) -> list[str]:
        """Validate step parameters."""
        errors = []

        if 'channel' not in parameters:
            errors.append("channel is required")
        elif parameters['channel'] not in ['slack', 'email', 'webhook', 'teams']:
            errors.append("channel must be one of: slack, email, webhook, teams")

        if 'message' not in parameters:
            errors.append("message is required")

        # Channel-specific validation
        channel = parameters.get('channel')
        if channel == 'webhook' and 'webhook_url' not in parameters:
            errors.append("webhook_url is required for webhook channel")

        if channel == 'email' and 'email_recipients' not in parameters:
            errors.append("email_recipients is required for email channel")

        return errors

    def get_required_context(self) -> list[str]:
        """Return required context keys."""
        return ['workflow_id', 'repository']

    def _format_message(self, message: str, context: dict[str, Any]) -> str:
        """Format message with context variables."""
        # Simple template variable replacement
        for key, value in context.items():
            message = message.replace(f'{{{key}}}', str(value))

        return message

    async def _send_slack_notification(self, message: str, parameters: dict[str, Any]):
        """Send Slack notification."""
        webhook_url = parameters.get('slack_webhook_url') or os.getenv('SLACK_WEBHOOK_URL')
        if not webhook_url:
            raise ValueError("Slack webhook URL not configured")

        payload = {
            'text': message,
            'username': 'OpenHands Orchestrator',
            'icon_emoji': ':robot_face:'
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as response:
                if response.status != 200:
                    raise Exception(f"Slack API error: {response.status}")

    async def _send_email_notification(self, message: str, parameters: dict[str, Any]):
        """Send email notification."""
        # Implementation depends on email service (SMTP, SendGrid, etc.)
        recipients = parameters['email_recipients']
        subject = parameters.get('email_subject', 'OpenHands Orchestrator Notification')

        # Placeholder for email sending logic
        print(f"Sending email to {recipients}: {subject} - {message}")

    async def _send_webhook_notification(self, message: str, parameters: dict[str, Any]):
        """Send webhook notification."""
        webhook_url = parameters['webhook_url']

        payload = {
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
            'source': 'openhands_orchestrator'
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as response:
                if response.status not in [200, 201, 202]:
                    raise Exception(f"Webhook error: {response.status}")

    async def _send_teams_notification(self, message: str, parameters: dict[str, Any]):
        """Send Microsoft Teams notification."""
        webhook_url = parameters.get('teams_webhook_url') or os.getenv('TEAMS_WEBHOOK_URL')
        if not webhook_url:
            raise ValueError("Teams webhook URL not configured")

        payload = {
            '@type': 'MessageCard',
            '@context': 'http://schema.org/extensions',
            'summary': 'OpenHands Orchestrator Notification',
            'themeColor': '0076D7',
            'sections': [{
                'activityTitle': 'OpenHands Orchestrator',
                'activitySubtitle': 'Workflow Notification',
                'text': message
            }]
        }

        async with aiohttp.ClientSession() as session:
            async with session.post(webhook_url, json=payload) as response:
                if response.status != 200:
                    raise Exception(f"Teams API error: {response.status}")

# Register the plugin
from ..plugins.registry import plugin_registry
plugin_registry.register_workflow_step('notification', NotificationStepPlugin)
```

### 3. Coordinator Integration

Update the coordinator to use workflow step plugins:

```python
# openhands/agenthub/orchestrator_agent/coordinator.py
from .plugins.registry import plugin_registry

class OrchestratorCoordinator:
    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        # ... existing initialization ...

        # Load workflow step plugins
        self.workflow_step_plugins = {}
        for name, plugin_class in plugin_registry.workflow_steps.items():
            self.workflow_step_plugins[name] = plugin_class()

    async def _execute_workflow_step(self, step: WorkflowStep, context: dict[str, Any]) -> dict[str, Any]:
        """Execute workflow step using plugins or builtin handlers."""
        if step.step_type in self.workflow_step_plugins:
            # Use plugin step
            plugin = self.workflow_step_plugins[step.step_type]

            # Validate parameters
            errors = plugin.validate_parameters(step.parameters)
            if errors:
                return {
                    'status': 'error',
                    'errors': errors
                }

            # Check required context
            required_context = plugin.get_required_context()
            missing_context = [key for key in required_context if key not in context]
            if missing_context:
                return {
                    'status': 'error',
                    'errors': [f"Missing required context: {', '.join(missing_context)}"]
                }

            # Execute step
            return await plugin.execute(step, context)
        else:
            # Use builtin step handler
            return await self._execute_builtin_step(step, context)
```

## Frontend Extensions

### 1. Component Extension Architecture

Create extensible React components for the orchestrator interface:

```typescript
// frontend/src/components/orchestrator/extensions/PluginRegistry.ts
interface PluginComponent {
  name: string;
  component: React.ComponentType<any>;
  props?: Record<string, any>;
}

interface AnalyzerPlugin {
  name: string;
  displayName: string;
  description: string;
  configComponent?: React.ComponentType<any>;
  resultComponent?: React.ComponentType<any>;
}

interface TemplatePlugin {
  name: string;
  displayName: string;
  description: string;
  parameterComponent?: React.ComponentType<any>;
  previewComponent?: React.ComponentType<any>;
}

class FrontendPluginRegistry {
  private analyzers: Map<string, AnalyzerPlugin> = new Map();
  private templates: Map<string, TemplatePlugin> = new Map();
  private components: Map<string, PluginComponent> = new Map();

  registerAnalyzer(plugin: AnalyzerPlugin) {
    this.analyzers.set(plugin.name, plugin);
  }

  registerTemplate(plugin: TemplatePlugin) {
    this.templates.set(plugin.name, plugin);
  }

  registerComponent(name: string, component: PluginComponent) {
    this.components.set(name, component);
  }

  getAnalyzers(): AnalyzerPlugin[] {
    return Array.from(this.analyzers.values());
  }

  getTemplates(): TemplatePlugin[] {
    return Array.from(this.templates.values());
  }

  getComponent(name: string): PluginComponent | undefined {
    return this.components.get(name);
  }
}

export const pluginRegistry = new FrontendPluginRegistry();
```

### 2. Example: Security Scanner UI Plugin

```typescript
// frontend/src/components/orchestrator/plugins/SecurityScannerPlugin.tsx
import React from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Shield, AlertTriangle, CheckCircle } from 'lucide-react';

interface SecurityScanResult {
  vulnerabilities: Array<{
    severity: 'low' | 'medium' | 'high' | 'critical';
    title: string;
    description: string;
    file?: string;
    line?: number;
  }>;
  security_issues: Array<{
    type: string;
    description: string;
    file: string;
    line: number;
  }>;
  recommendations: string[];
  risk_score: number;
}

interface SecurityScannerResultProps {
  result: SecurityScanResult;
}

const SecurityScannerResult: React.FC<SecurityScannerResultProps> = ({ result }) => {
  const getRiskColor = (score: number) => {
    if (score >= 0.8) return 'text-red-600';
    if (score >= 0.5) return 'text-yellow-600';
    return 'text-green-600';
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return 'bg-red-100 text-red-800';
      case 'high': return 'bg-orange-100 text-orange-800';
      case 'medium': return 'bg-yellow-100 text-yellow-800';
      case 'low': return 'bg-blue-100 text-blue-800';
      default: return 'bg-gray-100 text-gray-800';
    }
  };

  return (
    <Card className="w-full">
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Shield className="h-5 w-5" />
          Security Analysis Results
        </CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Risk Score */}
        <div className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
          <span className="font-medium">Overall Risk Score</span>
          <span className={`text-2xl font-bold ${getRiskColor(result.risk_score)}`}>
            {(result.risk_score * 100).toFixed(0)}%
          </span>
        </div>

        {/* Vulnerabilities */}
        {result.vulnerabilities.length > 0 && (
          <div>
            <h4 className="font-semibold mb-2 flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-red-500" />
              Vulnerabilities ({result.vulnerabilities.length})
            </h4>
            <div className="space-y-2">
              {result.vulnerabilities.map((vuln, index) => (
                <Alert key={index} className="border-l-4 border-l-red-500">
                  <AlertDescription>
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <div className="flex items-center gap-2 mb-1">
                          <Badge className={getSeverityColor(vuln.severity)}>
                            {vuln.severity.toUpperCase()}
                          </Badge>
                          <span className="font-medium">{vuln.title}</span>
                        </div>
                        <p className="text-sm text-gray-600 mb-1">{vuln.description}</p>
                        {vuln.file && (
                          <p className="text-xs text-gray-500">
                            {vuln.file}{vuln.line && `:${vuln.line}`}
                          </p>
                        )}
                      </div>
                    </div>
                  </AlertDescription>
                </Alert>
              ))}
            </div>
          </div>
        )}

        {/* Security Issues */}
        {result.security_issues.length > 0 && (
          <div>
            <h4 className="font-semibold mb-2 flex items-center gap-2">
              <AlertTriangle className="h-4 w-4 text-yellow-500" />
              Security Issues ({result.security_issues.length})
            </h4>
            <div className="space-y-2">
              {result.security_issues.map((issue, index) => (
                <div key={index} className="p-3 bg-yellow-50 border border-yellow-200 rounded">
                  <div className="flex items-center gap-2 mb-1">
                    <Badge variant="outline">{issue.type}</Badge>
                  </div>
                  <p className="text-sm mb-1">{issue.description}</p>
                  <p className="text-xs text-gray-500">{issue.file}:{issue.line}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Recommendations */}
        {result.recommendations.length > 0 && (
          <div>
            <h4 className="font-semibold mb-2 flex items-center gap-2">
              <CheckCircle className="h-4 w-4 text-green-500" />
              Recommendations
            </h4>
            <ul className="space-y-1">
              {result.recommendations.map((rec, index) => (
                <li key={index} className="flex items-start gap-2 text-sm">
                  <CheckCircle className="h-4 w-4 text-green-500 mt-0.5 flex-shrink-0" />
                  {rec}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Clean Result */}
        {result.vulnerabilities.length === 0 && result.security_issues.length === 0 && (
          <div className="text-center p-6 bg-green-50 rounded-lg">
            <CheckCircle className="h-12 w-12 text-green-500 mx-auto mb-2" />
            <h3 className="font-semibold text-green-800">No Security Issues Found</h3>
            <p className="text-sm text-green-600">Your repository appears to be secure!</p>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

// Configuration component for security scanner
const SecurityScannerConfig: React.FC<{ config: any; onChange: (config: any) => void }> = ({
  config,
  onChange
}) => {
  return (
    <div className="space-y-4">
      <div>
        <label className="block text-sm font-medium mb-1">
          Enable Vulnerability Scanning
        </label>
        <input
          type="checkbox"
          checked={config.enable_vulnerability_scan || false}
          onChange={(e) => onChange({
            ...config,
            enable_vulnerability_scan: e.target.checked
          })}
          className="rounded"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">
          Enable Code Security Analysis
        </label>
        <input
          type="checkbox"
          checked={config.enable_code_analysis || false}
          onChange={(e) => onChange({
            ...config,
            enable_code_analysis: e.target.checked
          })}
          className="rounded"
        />
      </div>

      <div>
        <label className="block text-sm font-medium mb-1">
          Severity Threshold
        </label>
        <select
          value={config.severity_threshold || 'medium'}
          onChange={(e) => onChange({
            ...config,
            severity_threshold: e.target.value
          })}
          className="w-full p-2 border rounded"
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="critical">Critical</option>
        </select>
      </div>
    </div>
  );
};

// Register the plugin
import { pluginRegistry } from '../extensions/PluginRegistry';

pluginRegistry.registerAnalyzer({
  name: 'security_scanner',
  displayName: 'Security Scanner',
  description: 'Scan for security vulnerabilities and issues',
  configComponent: SecurityScannerConfig,
  resultComponent: SecurityScannerResult
});
```

### 3. Dynamic Plugin Loading

```typescript
// frontend/src/components/orchestrator/PluginLoader.tsx
import React, { useEffect, useState } from 'react';
import { pluginRegistry } from './extensions/PluginRegistry';

interface PluginLoaderProps {
  pluginType: 'analyzer' | 'template';
  pluginName: string;
  props: Record<string, any>;
}

const PluginLoader: React.FC<PluginLoaderProps> = ({ pluginType, pluginName, props }) => {
  const [PluginComponent, setPluginComponent] = useState<React.ComponentType<any> | null>(null);

  useEffect(() => {
    const loadPlugin = async () => {
      if (pluginType === 'analyzer') {
        const analyzer = pluginRegistry.getAnalyzers().find(a => a.name === pluginName);
        if (analyzer?.resultComponent) {
          setPluginComponent(() => analyzer.resultComponent);
        }
      } else if (pluginType === 'template') {
        const template = pluginRegistry.getTemplates().find(t => t.name === pluginName);
        if (template?.previewComponent) {
          setPluginComponent(() => template.previewComponent);
        }
      }
    };

    loadPlugin();
  }, [pluginType, pluginName]);

  if (!PluginComponent) {
    return <div>Loading plugin...</div>;
  }

  return <PluginComponent {...props} />;
};

export default PluginLoader;
```

## Best Practices

### 1. Plugin Development Guidelines

- **Single Responsibility**: Each plugin should have a single, well-defined purpose
- **Error Handling**: Implement comprehensive error handling and graceful degradation
- **Configuration**: Support flexible configuration through environment variables and config files
- **Documentation**: Provide clear documentation and examples
- **Testing**: Include comprehensive unit and integration tests
- **Performance**: Optimize for performance and resource usage
- **Security**: Follow security best practices and validate all inputs

### 2. Code Quality Standards

- **Type Safety**: Use proper type annotations throughout
- **Code Style**: Follow established code formatting and style guidelines
- **Documentation**: Include docstrings and inline comments
- **Error Messages**: Provide clear, actionable error messages
- **Logging**: Use structured logging with appropriate levels
- **Validation**: Validate all inputs and parameters

### 3. Integration Patterns

- **Async/Await**: Use async/await for all I/O operations
- **Context Management**: Properly manage resources and cleanup
- **Caching**: Implement appropriate caching strategies
- **Rate Limiting**: Respect API rate limits and implement backoff
- **Monitoring**: Include metrics and health checks
- **Configuration**: Support environment-specific configuration

### 4. Testing Strategies

- **Unit Tests**: Test individual plugin components
- **Integration Tests**: Test plugin integration with core system
- **End-to-End Tests**: Test complete workflows with plugins
- **Performance Tests**: Validate performance characteristics
- **Security Tests**: Test security aspects and input validation
- **Compatibility Tests**: Test with different versions and configurations

## Examples

### Complete Plugin Example: Dependency Vulnerability Scanner

This example shows a complete plugin implementation with all components:

```python
# Backend Plugin
class DependencyVulnerabilityScanner(AnalyzerPlugin):
    """Scan dependencies for known vulnerabilities."""

    async def analyze(self, repo_info: RepositoryInfo, repo_path: str) -> dict[str, Any]:
        vulnerabilities = []

        # Scan Python dependencies
        if os.path.exists(os.path.join(repo_path, 'requirements.txt')):
            python_vulns = await self._scan_python_dependencies(repo_path)
            vulnerabilities.extend(python_vulns)

        # Scan Node.js dependencies
        if os.path.exists(os.path.join(repo_path, 'package.json')):
            node_vulns = await self._scan_node_dependencies(repo_path)
            vulnerabilities.extend(node_vulns)

        return {
            'vulnerabilities': vulnerabilities,
            'total_count': len(vulnerabilities),
            'high_severity_count': len([v for v in vulnerabilities if v['severity'] == 'high']),
            'scan_timestamp': datetime.utcnow().isoformat()
        }
```

```typescript
// Frontend Component
const DependencyVulnerabilityResult: React.FC<{ result: any }> = ({ result }) => {
  return (
    <Card>
      <CardHeader>
        <CardTitle>Dependency Vulnerabilities</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="grid grid-cols-3 gap-4 mb-4">
          <div className="text-center">
            <div className="text-2xl font-bold">{result.total_count}</div>
            <div className="text-sm text-gray-500">Total</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-red-600">{result.high_severity_count}</div>
            <div className="text-sm text-gray-500">High Severity</div>
          </div>
          <div className="text-center">
            <div className="text-2xl font-bold text-green-600">
              {result.total_count - result.high_severity_count}
            </div>
            <div className="text-sm text-gray-500">Low/Medium</div>
          </div>
        </div>

        {result.vulnerabilities.map((vuln: any, index: number) => (
          <Alert key={index} className="mb-2">
            <AlertDescription>
              <div className="flex justify-between items-start">
                <div>
                  <div className="font-medium">{vuln.package}</div>
                  <div className="text-sm text-gray-600">{vuln.description}</div>
                </div>
                <Badge variant={vuln.severity === 'high' ? 'destructive' : 'secondary'}>
                  {vuln.severity}
                </Badge>
              </div>
            </AlertDescription>
          </Alert>
        ))}
      </CardContent>
    </Card>
  );
};
```

This comprehensive guide provides the foundation for extending the OpenHands Orchestrator Agent system with new capabilities while maintaining code quality, security, and performance standards.
