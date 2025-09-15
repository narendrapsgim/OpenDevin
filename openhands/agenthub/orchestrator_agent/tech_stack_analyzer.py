"""
Tech Stack Analyzer Agent for repository analysis.

This agent analyzes repositories to extract tech stack information,
dependencies, configuration patterns, and generates parameters for YAML templates.
"""

import json
import os
import re
from datetime import datetime

from openhands.controller.agent import Agent
from openhands.controller.state.state import State
from openhands.core.config import AgentConfig
from openhands.core.logger import openhands_logger as logger
from openhands.events.action import Action, MessageAction
from openhands.llm.llm_registry import LLMRegistry

from .repository_client import RepositoryClient
from .types import (
    RepositoryAccessError,
    RepositoryInfo,
    TechStackAnalysis,
    TechStackAnalysisError,
)


class TechStackAnalyzerAgent(Agent):
    """
    Agent specialized in analyzing repository tech stacks.

    Capabilities:
    - Repository access and cloning
    - Language and framework detection
    - Dependency analysis
    - Configuration file parsing
    - Build system detection
    - Environment variable extraction
    - Port and service detection
    """

    VERSION = '1.0'

    def __init__(self, config: AgentConfig, llm_registry: LLMRegistry):
        """Initialize the tech stack analyzer agent."""
        super().__init__(config, llm_registry)
        self.repo_client = RepositoryClient()
        self.analysis_cache: dict[str, TechStackAnalysis] = {}

        # File patterns for different technologies
        self.language_patterns = {
            'python': [
                r'\.py$',
                r'requirements\.txt$',
                r'setup\.py$',
                r'pyproject\.toml$',
            ],
            'javascript': [r'\.js$', r'\.mjs$', r'package\.json$'],
            'typescript': [r'\.ts$', r'\.tsx$', r'tsconfig\.json$'],
            'java': [r'\.java$', r'pom\.xml$', r'build\.gradle$'],
            'go': [r'\.go$', r'go\.mod$', r'go\.sum$'],
            'rust': [r'\.rs$', r'Cargo\.toml$', r'Cargo\.lock$'],
            'php': [r'\.php$', r'composer\.json$'],
            'ruby': [r'\.rb$', r'Gemfile$', r'\.gemspec$'],
            'csharp': [r'\.cs$', r'\.csproj$', r'\.sln$'],
            'cpp': [r'\.cpp$', r'\.hpp$', r'CMakeLists\.txt$'],
            'shell': [r'\.sh$', r'\.bash$', r'\.zsh$'],
        }

        self.framework_patterns = {
            'react': [r'react', r'@types/react'],
            'vue': [r'vue', r'@vue/'],
            'angular': [r'@angular/', r'angular'],
            'express': [r'express'],
            'fastapi': [r'fastapi', r'uvicorn'],
            'django': [r'django', r'Django'],
            'flask': [r'flask', r'Flask'],
            'spring': [r'spring-', r'springframework'],
            'gin': [r'gin-gonic'],
            'fiber': [r'gofiber'],
            'laravel': [r'laravel/'],
            'rails': [r'rails', r'actionpack'],
            'dotnet': [r'Microsoft\.AspNetCore'],
        }

        self.config_file_patterns = [
            r'\.env$',
            r'\.env\..*$',
            r'config\..*$',
            r'\.config\..*$',
            r'docker-compose\.ya?ml$',
            r'Dockerfile$',
            r'\.dockerignore$',
            r'kubernetes\.ya?ml$',
            r'k8s\.ya?ml$',
            r'helm\.ya?ml$',
            r'\.github/workflows/.*\.ya?ml$',
            r'\.gitlab-ci\.ya?ml$',
            r'terraform\.tf$',
            r'\.tf$',
            r'ansible\.ya?ml$',
            r'nginx\.conf$',
            r'apache\.conf$',
            r'\.htaccess$',
        ]

    def step(self, state: State) -> Action:
        """Execute one step of tech stack analysis."""
        return MessageAction(
            content='Tech Stack Analyzer ready for repository analysis.'
        )

    async def analyze_repository(self, repository: str) -> TechStackAnalysis:
        """
        Analyze a repository's tech stack.

        Args:
            repository: Repository name or URL

        Returns:
            Tech stack analysis results
        """
        try:
            # Check cache first
            if repository in self.analysis_cache:
                logger.info(f'Using cached analysis for {repository}')
                return self.analysis_cache[repository]

            logger.info(f'Starting tech stack analysis for {repository}')

            # Get repository information
            repo_info = await self.repo_client.get_repository_info(repository)

            # Clone or access repository
            repo_path = await self._get_repository_content(repo_info)

            # Perform analysis
            analysis = await self._analyze_repository_content(repo_info, repo_path)

            # Cache results
            self.analysis_cache[repository] = analysis

            logger.info(f'Completed tech stack analysis for {repository}')
            return analysis

        except Exception as e:
            logger.error(f'Error analyzing repository {repository}: {e}')
            raise TechStackAnalysisError(f'Failed to analyze {repository}: {str(e)}')

    async def get_accessible_repositories(self) -> list[str]:
        """
        Get list of repositories accessible to the user.

        Returns:
            List of accessible repository names
        """
        try:
            return await self.repo_client.get_accessible_repositories()
        except Exception as e:
            logger.error(f'Error getting accessible repositories: {e}')
            return []

    async def can_access_repository(self, repository: str) -> bool:
        """
        Check if the user can access a specific repository.

        Args:
            repository: Repository name

        Returns:
            True if accessible, False otherwise
        """
        try:
            return await self.repo_client.can_access_repository(repository)
        except Exception as e:
            logger.error(f'Error checking repository access for {repository}: {e}')
            return False

    async def _get_repository_content(self, repo_info: RepositoryInfo) -> str:
        """
        Get repository content (clone or download).

        Args:
            repo_info: Repository information

        Returns:
            Path to repository content
        """
        # Create temporary directory for repository
        temp_dir = f'/tmp/repo_analysis_{repo_info.name}_{datetime.now().strftime("%Y%m%d_%H%M%S")}'
        os.makedirs(temp_dir, exist_ok=True)

        try:
            # Clone repository
            clone_result = await self.repo_client.clone_repository(repo_info, temp_dir)
            if clone_result:
                return temp_dir
            else:
                raise RepositoryAccessError(
                    f'Failed to clone repository {repo_info.name}'
                )

        except Exception as e:
            logger.error(f'Error getting repository content: {e}')
            raise

    async def _analyze_repository_content(
        self, repo_info: RepositoryInfo, repo_path: str
    ) -> TechStackAnalysis:
        """
        Analyze repository content to extract tech stack information.

        Args:
            repo_info: Repository information
            repo_path: Path to repository content

        Returns:
            Tech stack analysis results
        """
        analysis = TechStackAnalysis(
            repository=repo_info.name,
            project_name=repo_info.name.split('/')[-1]
            if '/' in repo_info.name
            else repo_info.name,
            analysis_timestamp=datetime.now().isoformat(),
        )

        # Get all files in repository
        all_files = await self._get_all_files(repo_path)

        # Analyze languages
        analysis.languages = await self._detect_languages(all_files)

        # Analyze dependencies and frameworks
        (
            analysis.dependencies,
            analysis.dev_dependencies,
        ) = await self._analyze_dependencies(repo_path, all_files)
        analysis.frameworks = await self._detect_frameworks(
            analysis.dependencies, analysis.dev_dependencies
        )

        # Analyze configuration files
        analysis.config_files = await self._find_config_files(all_files)
        analysis.docker_files = await self._find_docker_files(all_files)
        analysis.ci_cd_files = await self._find_ci_cd_files(all_files)

        # Extract build and runtime information
        analysis.build_tools = await self._detect_build_tools(all_files)
        analysis.runtime_versions = await self._detect_runtime_versions(
            repo_path, all_files
        )
        analysis.build_commands = await self._extract_build_commands(
            repo_path, all_files
        )
        analysis.test_commands = await self._extract_test_commands(repo_path, all_files)
        analysis.start_commands = await self._extract_start_commands(
            repo_path, all_files
        )

        # Analyze environment and configuration
        analysis.environment_variables = await self._extract_environment_variables(
            repo_path, all_files
        )
        analysis.detected_ports = await self._detect_ports(repo_path, all_files)

        # Security and monitoring
        analysis.security_configs = await self._find_security_configs(all_files)
        analysis.monitoring_configs = await self._find_monitoring_configs(all_files)
        analysis.secrets_detected = await self._detect_secrets(repo_path, all_files)

        # Calculate confidence score
        analysis.confidence_score = await self._calculate_confidence_score(analysis)

        return analysis

    async def _get_all_files(self, repo_path: str) -> list[str]:
        """Get list of all files in repository."""
        all_files = []
        for root, dirs, files in os.walk(repo_path):
            # Skip hidden directories and common ignore patterns
            dirs[:] = [
                d
                for d in dirs
                if not d.startswith('.')
                and d not in ['node_modules', '__pycache__', 'target', 'build']
            ]

            for file in files:
                if not file.startswith('.'):
                    rel_path = os.path.relpath(os.path.join(root, file), repo_path)
                    all_files.append(rel_path)

        return all_files

    async def _detect_languages(self, files: list[str]) -> list[str]:
        """Detect programming languages used in the repository."""
        detected_languages = set()

        for file in files:
            for language, patterns in self.language_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, file, re.IGNORECASE):
                        detected_languages.add(language)
                        break

        return list(detected_languages)

    async def _analyze_dependencies(
        self, repo_path: str, files: list[str]
    ) -> tuple[dict[str, str], dict[str, str]]:
        """Analyze project dependencies."""
        dependencies = {}
        dev_dependencies = {}

        # Python dependencies
        if 'requirements.txt' in files:
            deps = await self._parse_requirements_txt(
                os.path.join(repo_path, 'requirements.txt')
            )
            dependencies.update(deps)

        if 'pyproject.toml' in files:
            deps, dev_deps = await self._parse_pyproject_toml(
                os.path.join(repo_path, 'pyproject.toml')
            )
            dependencies.update(deps)
            dev_dependencies.update(dev_deps)

        # Node.js dependencies
        if 'package.json' in files:
            deps, dev_deps = await self._parse_package_json(
                os.path.join(repo_path, 'package.json')
            )
            dependencies.update(deps)
            dev_dependencies.update(dev_deps)

        # Java dependencies
        if 'pom.xml' in files:
            deps = await self._parse_pom_xml(os.path.join(repo_path, 'pom.xml'))
            dependencies.update(deps)

        # Go dependencies
        if 'go.mod' in files:
            deps = await self._parse_go_mod(os.path.join(repo_path, 'go.mod'))
            dependencies.update(deps)

        # Rust dependencies
        if 'Cargo.toml' in files:
            deps, dev_deps = await self._parse_cargo_toml(
                os.path.join(repo_path, 'Cargo.toml')
            )
            dependencies.update(deps)
            dev_dependencies.update(dev_deps)

        return dependencies, dev_dependencies

    async def _detect_frameworks(
        self, dependencies: dict[str, str], dev_dependencies: dict[str, str]
    ) -> list[str]:
        """Detect frameworks based on dependencies."""
        frameworks = set()
        all_deps = {**dependencies, **dev_dependencies}

        for framework, patterns in self.framework_patterns.items():
            for pattern in patterns:
                for dep_name in all_deps.keys():
                    if re.search(pattern, dep_name, re.IGNORECASE):
                        frameworks.add(framework)
                        break

        return list(frameworks)

    async def _find_config_files(self, files: list[str]) -> list[str]:
        """Find configuration files."""
        config_files = []

        for file in files:
            for pattern in self.config_file_patterns:
                if re.search(pattern, file, re.IGNORECASE):
                    config_files.append(file)
                    break

        return config_files

    async def _find_docker_files(self, files: list[str]) -> list[str]:
        """Find Docker-related files."""
        docker_files = []
        docker_patterns = [
            r'Dockerfile',
            r'\.dockerfile$',
            r'docker-compose\.ya?ml$',
            r'\.dockerignore$',
        ]

        for file in files:
            for pattern in docker_patterns:
                if re.search(pattern, file, re.IGNORECASE):
                    docker_files.append(file)
                    break

        return docker_files

    async def _find_ci_cd_files(self, files: list[str]) -> list[str]:
        """Find CI/CD configuration files."""
        ci_cd_files = []
        ci_cd_patterns = [
            r'\.github/workflows/.*\.ya?ml$',
            r'\.gitlab-ci\.ya?ml$',
            r'\.travis\.yml$',
            r'\.circleci/config\.yml$',
            r'azure-pipelines\.ya?ml$',
            r'Jenkinsfile$',
        ]

        for file in files:
            for pattern in ci_cd_patterns:
                if re.search(pattern, file, re.IGNORECASE):
                    ci_cd_files.append(file)
                    break

        return ci_cd_files

    async def _detect_build_tools(self, files: list[str]) -> list[str]:
        """Detect build tools used in the project."""
        build_tools = set()

        build_tool_files = {
            'maven': ['pom.xml'],
            'gradle': ['build.gradle', 'build.gradle.kts'],
            'npm': ['package.json'],
            'yarn': ['yarn.lock'],
            'pip': ['requirements.txt', 'setup.py'],
            'poetry': ['pyproject.toml'],
            'cargo': ['Cargo.toml'],
            'go': ['go.mod'],
            'make': ['Makefile', 'makefile'],
            'cmake': ['CMakeLists.txt'],
            'webpack': ['webpack.config.js'],
            'vite': ['vite.config.js', 'vite.config.ts'],
        }

        for tool, tool_files in build_tool_files.items():
            for tool_file in tool_files:
                if tool_file in files:
                    build_tools.add(tool)
                    break

        return list(build_tools)

    async def _detect_runtime_versions(
        self, repo_path: str, files: list[str]
    ) -> dict[str, str]:
        """Detect runtime versions specified in the project."""
        versions = {}

        # Check .nvmrc for Node.js version
        if '.nvmrc' in files:
            try:
                with open(os.path.join(repo_path, '.nvmrc'), 'r') as f:
                    versions['node'] = f.read().strip()
            except Exception:
                pass

        # Check .python-version for Python version
        if '.python-version' in files:
            try:
                with open(os.path.join(repo_path, '.python-version'), 'r') as f:
                    versions['python'] = f.read().strip()
            except Exception:
                pass

        # Check Dockerfile for runtime versions
        dockerfile_paths = [
            f for f in files if f.lower() == 'dockerfile' or f.endswith('.dockerfile')
        ]
        for dockerfile_path in dockerfile_paths:
            try:
                with open(os.path.join(repo_path, dockerfile_path), 'r') as f:
                    content = f.read()
                    # Extract FROM statements
                    from_matches = re.findall(
                        r'FROM\s+([^\s]+)', content, re.IGNORECASE
                    )
                    for from_match in from_matches:
                        if ':' in from_match:
                            image, tag = from_match.split(':', 1)
                            if 'node' in image.lower():
                                versions['node'] = tag
                            elif 'python' in image.lower():
                                versions['python'] = tag
                            elif 'openjdk' in image.lower() or 'java' in image.lower():
                                versions['java'] = tag
            except Exception:
                pass

        return versions

    async def _extract_build_commands(
        self, repo_path: str, files: list[str]
    ) -> list[str]:
        """Extract build commands from various configuration files."""
        build_commands = []

        # Check package.json scripts
        if 'package.json' in files:
            try:
                with open(os.path.join(repo_path, 'package.json'), 'r') as f:
                    package_data = json.load(f)
                    scripts = package_data.get('scripts', {})
                    if 'build' in scripts:
                        build_commands.append('npm run build')
                    if 'compile' in scripts:
                        build_commands.append('npm run compile')
            except Exception:
                pass

        # Check Makefile
        if 'Makefile' in files or 'makefile' in files:
            makefile_path = 'Makefile' if 'Makefile' in files else 'makefile'
            try:
                with open(os.path.join(repo_path, makefile_path), 'r') as f:
                    content = f.read()
                    if 'build:' in content:
                        build_commands.append('make build')
                    if 'compile:' in content:
                        build_commands.append('make compile')
            except Exception:
                pass

        # Check for common build patterns
        if 'pom.xml' in files:
            build_commands.append('mvn compile')
        if 'build.gradle' in files:
            build_commands.append('./gradlew build')
        if 'Cargo.toml' in files:
            build_commands.append('cargo build')
        if 'go.mod' in files:
            build_commands.append('go build')

        return build_commands

    async def _extract_test_commands(
        self, repo_path: str, files: list[str]
    ) -> list[str]:
        """Extract test commands from configuration files."""
        test_commands = []

        # Check package.json scripts
        if 'package.json' in files:
            try:
                with open(os.path.join(repo_path, 'package.json'), 'r') as f:
                    package_data = json.load(f)
                    scripts = package_data.get('scripts', {})
                    if 'test' in scripts:
                        test_commands.append('npm test')
                    if 'test:unit' in scripts:
                        test_commands.append('npm run test:unit')
            except Exception:
                pass

        # Check for common test patterns
        if 'pytest.ini' in files or 'pyproject.toml' in files:
            test_commands.append('pytest')
        if 'pom.xml' in files:
            test_commands.append('mvn test')
        if 'build.gradle' in files:
            test_commands.append('./gradlew test')
        if 'Cargo.toml' in files:
            test_commands.append('cargo test')
        if 'go.mod' in files:
            test_commands.append('go test')

        return test_commands

    async def _extract_start_commands(
        self, repo_path: str, files: list[str]
    ) -> list[str]:
        """Extract start/run commands from configuration files."""
        start_commands = []

        # Check package.json scripts
        if 'package.json' in files:
            try:
                with open(os.path.join(repo_path, 'package.json'), 'r') as f:
                    package_data = json.load(f)
                    scripts = package_data.get('scripts', {})
                    if 'start' in scripts:
                        start_commands.append('npm start')
                    if 'dev' in scripts:
                        start_commands.append('npm run dev')
                    if 'serve' in scripts:
                        start_commands.append('npm run serve')
            except Exception:
                pass

        # Check for common start patterns
        if 'main.py' in files:
            start_commands.append('python main.py')
        if 'app.py' in files:
            start_commands.append('python app.py')
        if 'manage.py' in files:
            start_commands.append('python manage.py runserver')

        return start_commands

    async def _extract_environment_variables(
        self, repo_path: str, files: list[str]
    ) -> dict[str, str]:
        """Extract environment variables from configuration files."""
        env_vars = {}

        # Check .env files
        env_files = [f for f in files if f.startswith('.env')]
        for env_file in env_files:
            try:
                with open(os.path.join(repo_path, env_file), 'r') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            env_vars[key.strip()] = value.strip()
            except Exception:
                pass

        return env_vars

    async def _detect_ports(self, repo_path: str, files: list[str]) -> list[int]:
        """Detect ports used by the application."""
        ports = set()

        # Common port patterns in code
        port_patterns = [
            r'port[:\s]*=?\s*(\d+)',
            r'PORT[:\s]*=?\s*(\d+)',
            r'listen\s*\(\s*(\d+)',
            r"bind\s*\(\s*['\"].*?:(\d+)",
        ]

        # Check common configuration files
        config_files_to_check = [
            f
            for f in files
            if any(
                pattern in f.lower() for pattern in ['config', 'server', 'app', 'main']
            )
            and f.endswith(('.py', '.js', '.ts', '.json', '.yml', '.yaml'))
        ]

        for config_file in config_files_to_check[
            :10
        ]:  # Limit to avoid too many file reads
            try:
                with open(os.path.join(repo_path, config_file), 'r') as f:
                    content = f.read()
                    for pattern in port_patterns:
                        matches = re.findall(pattern, content, re.IGNORECASE)
                        for match in matches:
                            try:
                                port = int(match)
                                if 1000 <= port <= 65535:  # Valid port range
                                    ports.add(port)
                            except ValueError:
                                pass
            except Exception:
                pass

        return sorted(list(ports))

    async def _find_security_configs(self, files: list[str]) -> list[str]:
        """Find security-related configuration files."""
        security_files = []
        security_patterns = [
            r'\.security\.ya?ml$',
            r'security\.json$',
            r'\.secrets\.ya?ml$',
            r'vault\.ya?ml$',
            r'auth\.ya?ml$',
            r'rbac\.ya?ml$',
        ]

        for file in files:
            for pattern in security_patterns:
                if re.search(pattern, file, re.IGNORECASE):
                    security_files.append(file)
                    break

        return security_files

    async def _find_monitoring_configs(self, files: list[str]) -> list[str]:
        """Find monitoring and observability configuration files."""
        monitoring_files = []
        monitoring_patterns = [
            r'prometheus\.ya?ml$',
            r'grafana\.ya?ml$',
            r'monitoring\.ya?ml$',
            r'metrics\.ya?ml$',
            r'logging\.ya?ml$',
            r'jaeger\.ya?ml$',
            r'zipkin\.ya?ml$',
        ]

        for file in files:
            for pattern in monitoring_patterns:
                if re.search(pattern, file, re.IGNORECASE):
                    monitoring_files.append(file)
                    break

        return monitoring_files

    async def _detect_secrets(self, repo_path: str, files: list[str]) -> list[str]:
        """Detect potential secrets in configuration files (for security awareness)."""
        secrets_detected = []

        # Patterns that might indicate secrets (for awareness, not extraction)
        secret_patterns = [
            r'api[_-]?key',
            r'secret[_-]?key',
            r'password',
            r'token',
            r'credential',
            r'private[_-]?key',
        ]

        # Check only configuration files to avoid false positives
        config_files_to_check = [
            f
            for f in files
            if f.endswith(('.env', '.json', '.yml', '.yaml', '.toml'))
            and not f.startswith('.')  # Skip hidden files for now
        ]

        for config_file in config_files_to_check[
            :5
        ]:  # Limit to avoid performance issues
            try:
                with open(os.path.join(repo_path, config_file), 'r') as f:
                    content = f.read().lower()
                    for pattern in secret_patterns:
                        if re.search(pattern, content):
                            secrets_detected.append(
                                f'Potential secrets in {config_file}'
                            )
                            break
            except Exception:
                pass

        return secrets_detected

    async def _calculate_confidence_score(self, analysis: TechStackAnalysis) -> float:
        """Calculate confidence score for the analysis."""
        score = 0.0
        max_score = 10.0

        # Language detection confidence
        if analysis.languages:
            score += min(len(analysis.languages) * 0.5, 2.0)

        # Framework detection confidence
        if analysis.frameworks:
            score += min(len(analysis.frameworks) * 0.3, 1.5)

        # Dependencies confidence
        if analysis.dependencies:
            score += min(len(analysis.dependencies) * 0.1, 2.0)

        # Configuration files confidence
        if analysis.config_files:
            score += min(len(analysis.config_files) * 0.2, 1.5)

        # Build tools confidence
        if analysis.build_tools:
            score += min(len(analysis.build_tools) * 0.3, 1.0)

        # Runtime information confidence
        if analysis.runtime_versions:
            score += min(len(analysis.runtime_versions) * 0.5, 1.0)

        # Commands confidence
        if analysis.build_commands or analysis.test_commands or analysis.start_commands:
            score += 1.0

        return min(score / max_score, 1.0)

    # Dependency parsing methods
    async def _parse_requirements_txt(self, file_path: str) -> dict[str, str]:
        """Parse Python requirements.txt file."""
        dependencies = {}
        try:
            with open(file_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        # Handle different requirement formats
                        if '==' in line:
                            name, version = line.split('==', 1)
                            dependencies[name.strip()] = version.strip()
                        elif '>=' in line:
                            name, version = line.split('>=', 1)
                            dependencies[name.strip()] = f'>={version.strip()}'
                        else:
                            dependencies[line] = 'latest'
        except Exception as e:
            logger.error(f'Error parsing requirements.txt: {e}')

        return dependencies

    async def _parse_package_json(
        self, file_path: str
    ) -> tuple[dict[str, str], dict[str, str]]:
        """Parse Node.js package.json file."""
        dependencies = {}
        dev_dependencies = {}

        try:
            with open(file_path, 'r') as f:
                package_data = json.load(f)
                dependencies = package_data.get('dependencies', {})
                dev_dependencies = package_data.get('devDependencies', {})
        except Exception as e:
            logger.error(f'Error parsing package.json: {e}')

        return dependencies, dev_dependencies

    async def _parse_pyproject_toml(
        self, file_path: str
    ) -> tuple[dict[str, str], dict[str, str]]:
        """Parse Python pyproject.toml file."""
        dependencies = {}
        dev_dependencies = {}

        try:
            import toml

            with open(file_path, 'r') as f:
                pyproject_data = toml.load(f)

                # Poetry dependencies
                if 'tool' in pyproject_data and 'poetry' in pyproject_data['tool']:
                    poetry_deps = pyproject_data['tool']['poetry'].get(
                        'dependencies', {}
                    )
                    poetry_dev_deps = (
                        pyproject_data['tool']['poetry']
                        .get('group', {})
                        .get('dev', {})
                        .get('dependencies', {})
                    )
                    dependencies.update(poetry_deps)
                    dev_dependencies.update(poetry_dev_deps)

                # PEP 621 dependencies
                if 'project' in pyproject_data:
                    project_deps = pyproject_data['project'].get('dependencies', [])
                    for dep in project_deps:
                        if isinstance(dep, str):
                            name = (
                                dep.split('>=')[0]
                                .split('==')[0]
                                .split('>')[0]
                                .split('<')[0]
                                .strip()
                            )
                            dependencies[name] = dep
        except Exception as e:
            logger.error(f'Error parsing pyproject.toml: {e}')

        return dependencies, dev_dependencies

    async def _parse_pom_xml(self, file_path: str) -> dict[str, str]:
        """Parse Java pom.xml file."""
        dependencies = {}

        try:
            import xml.etree.ElementTree as ET

            tree = ET.parse(file_path)
            root = tree.getroot()

            # Handle namespace
            namespace = {'maven': 'http://maven.apache.org/POM/4.0.0'}
            if root.tag.startswith('{'):
                namespace_uri = root.tag.split('}')[0][1:]
                namespace = {'maven': namespace_uri}

            # Find dependencies
            deps_element = root.find('.//maven:dependencies', namespace)
            if deps_element is not None:
                for dep in deps_element.findall('maven:dependency', namespace):
                    group_id = dep.find('maven:groupId', namespace)
                    artifact_id = dep.find('maven:artifactId', namespace)
                    version = dep.find('maven:version', namespace)

                    if group_id is not None and artifact_id is not None:
                        group_text = group_id.text or ''
                        artifact_text = artifact_id.text or ''
                        name = f'{group_text}:{artifact_text}'
                        version_text = (
                            version.text
                            if version is not None and version.text
                            else 'latest'
                        )
                        dependencies[name] = version_text
        except Exception as e:
            logger.error(f'Error parsing pom.xml: {e}')

        return dependencies

    async def _parse_go_mod(self, file_path: str) -> dict[str, str]:
        """Parse Go go.mod file."""
        dependencies = {}

        try:
            with open(file_path, 'r') as f:
                content = f.read()

                # Parse require block
                require_match = re.search(r'require\s*\((.*?)\)', content, re.DOTALL)
                if require_match:
                    require_block = require_match.group(1)
                    for line in require_block.split('\n'):
                        line = line.strip()
                        if line and not line.startswith('//'):
                            parts = line.split()
                            if len(parts) >= 2:
                                name = parts[0]
                                version = parts[1]
                                dependencies[name] = version

                # Parse single require statements
                single_requires = re.findall(r'require\s+(\S+)\s+(\S+)', content)
                for name, version in single_requires:
                    dependencies[name] = version
        except Exception as e:
            logger.error(f'Error parsing go.mod: {e}')

        return dependencies

    async def _parse_cargo_toml(
        self, file_path: str
    ) -> tuple[dict[str, str], dict[str, str]]:
        """Parse Rust Cargo.toml file."""
        dependencies = {}
        dev_dependencies = {}

        try:
            import toml

            with open(file_path, 'r') as f:
                cargo_data = toml.load(f)
                dependencies = cargo_data.get('dependencies', {})
                dev_dependencies = cargo_data.get('dev-dependencies', {})
        except Exception as e:
            logger.error(f'Error parsing Cargo.toml: {e}')

        return dependencies, dev_dependencies
