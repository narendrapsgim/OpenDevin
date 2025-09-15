"""
Tests for TechStackAnalyzerAgent
"""

from unittest.mock import Mock, patch

import pytest

from openhands.agenthub.orchestrator_agent.tech_stack_analyzer import (
    TechStackAnalyzerAgent,
)
from openhands.agenthub.orchestrator_agent.types import (
    RepositoryInfo,
    RepositoryProvider,
    TechStackAnalysis,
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
def analyzer(mock_config, mock_llm_registry):
    """Create a TechStackAnalyzerAgent instance."""
    return TechStackAnalyzerAgent(mock_config, mock_llm_registry)


@pytest.mark.asyncio
async def test_analyze_repository_success(analyzer):
    """Test successful repository analysis."""
    # Mock repository client methods
    with (
        patch.object(analyzer.repo_client, 'get_repository_info') as mock_get_info,
        patch.object(analyzer, '_get_repository_content') as mock_get_content,
        patch.object(analyzer, '_analyze_repository_content') as mock_analyze,
    ):
        # Setup mocks
        mock_get_info.return_value = RepositoryInfo(
            name='test/repo',
            full_name='test/repo',
            provider=RepositoryProvider.GITHUB,
            url='https://github.com/test/repo',
            clone_url='https://github.com/test/repo.git',
            default_branch='main',
            description='Test repository',
            language='Python',
            size=1024,
            private=False,
        )

        mock_get_content.return_value = '/tmp/test-repo'

        mock_analyze.return_value = TechStackAnalysis(
            repository='test/repo',
            project_name='test/repo',
            languages=['python', 'javascript'],
            frameworks=['django', 'express'],
            dependencies={'django': '4.2.0', 'express': '^4.18.0'},
            config_files=['requirements.txt', 'package.json'],
            environment_variables={'PORT': '8000'},
            detected_ports=[8000, 3000],
            build_commands=['pip install -r requirements.txt'],
            start_commands=['python manage.py runserver'],
            confidence_score=0.9,
        )

        # Run analysis
        result = await analyzer.analyze_repository('test/repo')

        # Assertions
        assert isinstance(result, TechStackAnalysis)
        assert result.project_name == 'test/repo'
        assert 'python' in result.languages
        assert 'javascript' in result.languages
        assert 'django' in result.frameworks
        assert 'express' in result.frameworks
        assert 3000 in result.detected_ports
        assert 8000 in result.detected_ports


@pytest.mark.asyncio
async def test_detect_languages_from_files(analyzer):
    """Test language detection from file extensions."""
    files = [
        'main.py',
        'app.js',
        'component.tsx',
        'service.java',
        'main.go',
        'lib.rs',
        'index.php',
        'app.rb',
        'Program.cs',
        'main.cpp',
    ]

    languages = analyzer._detect_languages_from_files(files)

    expected_languages = {
        'python',
        'javascript',
        'typescript',
        'java',
        'go',
        'rust',
        'php',
        'ruby',
        'csharp',
        'cpp',
    }

    assert languages == expected_languages


@pytest.mark.asyncio
async def test_detect_frameworks_from_package_json(analyzer):
    """Test framework detection from package.json."""
    package_json_content = """
    {
        "dependencies": {
            "react": "^18.0.0",
            "express": "^4.18.0",
            "vue": "^3.0.0",
            "angular": "^15.0.0",
            "next": "^13.0.0"
        },
        "devDependencies": {
            "jest": "^29.0.0",
            "webpack": "^5.0.0"
        }
    }
    """

    frameworks = analyzer._detect_frameworks_from_package_json(package_json_content)

    expected_frameworks = {'react', 'express', 'vue', 'angular', 'next'}
    assert frameworks == expected_frameworks


@pytest.mark.asyncio
async def test_detect_frameworks_from_requirements_txt(analyzer):
    """Test framework detection from requirements.txt."""
    requirements_content = """
    django==4.2.0
    flask==2.3.0
    fastapi==0.100.0
    pytest==7.4.0
    requests==2.31.0
    """

    frameworks = analyzer._detect_frameworks_from_requirements_txt(requirements_content)

    expected_frameworks = {'django', 'flask', 'fastapi'}
    assert frameworks == expected_frameworks


@pytest.mark.asyncio
async def test_detect_ports_from_dockerfile(analyzer):
    """Test port detection from Dockerfile."""
    dockerfile_content = """
    FROM node:18
    WORKDIR /app
    COPY . .
    EXPOSE 3000
    EXPOSE 8080
    EXPOSE 9000/tcp
    CMD ["npm", "start"]
    """

    ports = analyzer._detect_ports_from_dockerfile(dockerfile_content)

    expected_ports = {3000, 8080, 9000}
    assert ports == expected_ports


@pytest.mark.asyncio
async def test_detect_environment_variables(analyzer):
    """Test environment variable detection."""
    dockerfile_content = """
    FROM node:18
    ENV NODE_ENV=production
    ENV PORT=3000
    ENV DATABASE_URL=postgres://localhost:5432/db
    """

    docker_compose_content = """
    version: '3.8'
    services:
      app:
        environment:
          - REDIS_URL=redis://localhost:6379
          - API_KEY=secret
    """

    env_vars = analyzer._detect_environment_variables(
        dockerfile_content, docker_compose_content
    )

    expected_vars = {
        'NODE_ENV': 'production',
        'PORT': '3000',
        'DATABASE_URL': 'postgres://localhost:5432/db',
        'REDIS_URL': 'redis://localhost:6379',
        'API_KEY': 'secret',
    }

    assert env_vars == expected_vars


@pytest.mark.asyncio
async def test_detect_secrets(analyzer):
    """Test secret detection in files."""
    files_content = {
        '.env': 'API_KEY=sk-1234567890abcdef\nSECRET_TOKEN=ghp_abcdefghijklmnop',
        'config.py': "PASSWORD = 'hardcoded_password'\nAPI_SECRET = 'secret123'",
        'README.md': 'This is a normal file without secrets',
    }

    secrets_detected = analyzer._detect_secrets(files_content)

    assert secrets_detected is True


@pytest.mark.asyncio
async def test_detect_database_technologies(analyzer):
    """Test database technology detection."""
    files_content = {
        'requirements.txt': 'psycopg2==2.9.0\nmysqlclient==2.2.0\npymongo==4.5.0',
        'package.json': '{"dependencies": {"pg": "^8.0.0", "mysql2": "^3.0.0", "redis": "^4.0.0"}}',
        'docker-compose.yml': """
        services:
          postgres:
            image: postgres:15
          redis:
            image: redis:7
        """,
    }

    db_technologies = analyzer._detect_database_technologies(files_content)

    expected_technologies = {'postgresql', 'mysql', 'mongodb', 'redis'}
    assert db_technologies == expected_technologies


@pytest.mark.asyncio
async def test_get_accessible_repositories(analyzer):
    """Test getting accessible repositories."""
    with patch.object(analyzer.repo_client, 'get_user_repositories') as mock_get_repos:
        mock_get_repos.return_value = [
            RepositoryInfo(
                name='repo1',
                full_name='user/repo1',
                description='First repo',
                private=False,
                url='https://github.com/user/repo1',
                default_branch='main',
                language='Python',
                size_kb=512,
                created_at='2023-01-01T00:00:00Z',
                updated_at='2023-12-01T00:00:00Z',
            ),
            RepositoryInfo(
                name='repo2',
                full_name='user/repo2',
                description='Second repo',
                private=True,
                url='https://github.com/user/repo2',
                default_branch='main',
                language='JavaScript',
                size_kb=1024,
                created_at='2023-01-01T00:00:00Z',
                updated_at='2023-12-01T00:00:00Z',
            ),
        ]

        repositories = await analyzer.get_accessible_repositories()

        assert len(repositories) == 2
        assert 'user/repo1' in repositories
        assert 'user/repo2' in repositories


@pytest.mark.asyncio
async def test_analyze_repository_error_handling(analyzer):
    """Test error handling in repository analysis."""
    with patch.object(analyzer.repo_client, 'get_repository_info') as mock_get_info:
        mock_get_info.side_effect = Exception('Repository not found')

        with pytest.raises(Exception, match='Repository not found'):
            await analyzer.analyze_repository('nonexistent/repo')


@pytest.mark.asyncio
async def test_detect_build_tools(analyzer):
    """Test build tool detection."""
    files = [
        'package.json',
        'requirements.txt',
        'pom.xml',
        'build.gradle',
        'Cargo.toml',
        'go.mod',
        'composer.json',
        'Gemfile',
        'Makefile',
        'CMakeLists.txt',
    ]

    build_tools = analyzer._detect_build_tools(files)

    expected_tools = {
        'npm',
        'pip',
        'maven',
        'gradle',
        'cargo',
        'go',
        'composer',
        'bundler',
        'make',
        'cmake',
    }

    assert build_tools == expected_tools


@pytest.mark.asyncio
async def test_detect_testing_frameworks(analyzer):
    """Test testing framework detection."""
    files_content = {
        'package.json': '{"devDependencies": {"jest": "^29.0.0", "mocha": "^10.0.0", "cypress": "^12.0.0"}}',
        'requirements.txt': 'pytest==7.4.0\nunittest2==1.1.0',
        'pom.xml': '<dependency><groupId>junit</groupId><artifactId>junit</artifactId></dependency>',
    }

    testing_frameworks = analyzer._detect_testing_frameworks(files_content)

    expected_frameworks = {'jest', 'mocha', 'cypress', 'pytest', 'unittest', 'junit'}
    assert testing_frameworks == expected_frameworks


@pytest.mark.asyncio
async def test_detect_ci_cd_tools(analyzer):
    """Test CI/CD tool detection."""
    files = [
        '.github/workflows/ci.yml',
        '.gitlab-ci.yml',
        '.circleci/config.yml',
        'Jenkinsfile',
        '.travis.yml',
        'azure-pipelines.yml',
    ]

    ci_cd_tools = analyzer._detect_ci_cd_tools(files)

    expected_tools = {
        'github_actions',
        'gitlab_ci',
        'circleci',
        'jenkins',
        'travis_ci',
        'azure_pipelines',
    }

    assert ci_cd_tools == expected_tools
