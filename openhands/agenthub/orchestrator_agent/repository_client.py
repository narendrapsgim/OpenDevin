"""
Repository Client for accessing GitHub, GitLab, and other Git providers.

This module handles repository access, cloning, and metadata retrieval
across different Git hosting platforms.
"""

import asyncio
import os
from typing import Optional
from urllib.parse import urlparse

import aiohttp

from openhands.core.logger import openhands_logger as logger

from .types import (
    RepositoryAccessError,
    RepositoryInfo,
    RepositoryProvider,
)


class RepositoryClient:
    """
    Client for interacting with various Git repository providers.

    Supports:
    - GitHub (public and private repositories)
    - GitLab (public and private repositories)
    - Bitbucket (basic support)
    - Generic Git repositories
    """

    def __init__(self):
        """Initialize the repository client."""
        self.github_token = os.getenv('GITHUB_TOKEN')
        self.gitlab_token = os.getenv('GITLAB_TOKEN')
        self.bitbucket_token = os.getenv('BITBUCKET_TOKEN')

        self.session: Optional[aiohttp.ClientSession] = None

        # API endpoints
        self.github_api_base = 'https://api.github.com'
        self.gitlab_api_base = 'https://gitlab.com/api/v4'
        self.bitbucket_api_base = 'https://api.bitbucket.org/2.0'

    async def __aenter__(self):
        """Async context manager entry."""
        self.session = aiohttp.ClientSession()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        if self.session:
            await self.session.close()

    async def get_repository_info(self, repository: str) -> RepositoryInfo:
        """
        Get repository information from the provider.

        Args:
            repository: Repository identifier (owner/repo or URL)

        Returns:
            Repository information
        """
        provider, owner, repo = self._parse_repository_identifier(repository)

        if provider == RepositoryProvider.GITHUB:
            return await self._get_github_repo_info(owner, repo)
        elif provider == RepositoryProvider.GITLAB:
            return await self._get_gitlab_repo_info(owner, repo)
        elif provider == RepositoryProvider.BITBUCKET:
            return await self._get_bitbucket_repo_info(owner, repo)
        else:
            # Generic Git repository
            return RepositoryInfo(
                name=repository,
                full_name=repository,
                provider=RepositoryProvider.GITHUB,  # Default
                url=repository,
                clone_url=repository,
            )

    async def get_accessible_repositories(self) -> list[str]:
        """
        Get list of repositories accessible to the user.

        Returns:
            List of repository names
        """
        repositories = []

        # Get GitHub repositories
        if self.github_token:
            github_repos = await self._get_github_accessible_repos()
            repositories.extend(github_repos)

        # Get GitLab repositories
        if self.gitlab_token:
            gitlab_repos = await self._get_gitlab_accessible_repos()
            repositories.extend(gitlab_repos)

        # Get Bitbucket repositories
        if self.bitbucket_token:
            bitbucket_repos = await self._get_bitbucket_accessible_repos()
            repositories.extend(bitbucket_repos)

        return repositories

    async def can_access_repository(self, repository: str) -> bool:
        """
        Check if the user can access a specific repository.

        Args:
            repository: Repository identifier

        Returns:
            True if accessible, False otherwise
        """
        try:
            provider, owner, repo = self._parse_repository_identifier(repository)

            if provider == RepositoryProvider.GITHUB and self.github_token:
                return await self._check_github_access(owner, repo)
            elif provider == RepositoryProvider.GITLAB and self.gitlab_token:
                return await self._check_gitlab_access(owner, repo)
            elif provider == RepositoryProvider.BITBUCKET and self.bitbucket_token:
                return await self._check_bitbucket_access(owner, repo)
            else:
                # For public repositories or generic Git URLs, assume accessible
                return True

        except Exception as e:
            logger.error(f'Error checking repository access: {e}')
            return False

    async def clone_repository(
        self, repo_info: RepositoryInfo, target_dir: str
    ) -> bool:
        """
        Clone a repository to the target directory.

        Args:
            repo_info: Repository information
            target_dir: Target directory for cloning

        Returns:
            True if successful, False otherwise
        """
        try:
            # Prepare clone URL with authentication if needed
            clone_url = await self._prepare_clone_url(repo_info)

            # Clone repository
            cmd = ['git', 'clone', '--depth', '1', clone_url, target_dir]

            process = await asyncio.create_subprocess_exec(
                *cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
            )

            stdout, stderr = await process.communicate()

            if process.returncode == 0:
                logger.info(f'Successfully cloned repository {repo_info.name}')
                return True
            else:
                logger.error(
                    f'Failed to clone repository {repo_info.name}: {stderr.decode()}'
                )
                return False

        except Exception as e:
            logger.error(f'Error cloning repository {repo_info.name}: {e}')
            return False

    def _parse_repository_identifier(
        self, repository: str
    ) -> tuple[RepositoryProvider, str, str]:
        """
        Parse repository identifier to extract provider, owner, and repo name.

        Args:
            repository: Repository identifier

        Returns:
            Tuple of (provider, owner, repo_name)
        """
        if repository.startswith('http'):
            # Parse URL
            parsed = urlparse(repository)
            hostname = (parsed.hostname or '').lower()

            if 'github.com' in hostname:
                provider = RepositoryProvider.GITHUB
            elif 'gitlab.com' in hostname:
                provider = RepositoryProvider.GITLAB
            elif 'bitbucket.org' in hostname:
                provider = RepositoryProvider.BITBUCKET
            else:
                provider = RepositoryProvider.GITHUB  # Default

            # Extract owner/repo from path
            path_parts = parsed.path.strip('/').split('/')
            if len(path_parts) >= 2:
                owner = path_parts[0]
                repo = path_parts[1].replace('.git', '')
            else:
                raise ValueError(f'Invalid repository URL: {repository}')

        else:
            # Assume format: owner/repo
            if '/' in repository:
                owner, repo = repository.split('/', 1)
                provider = RepositoryProvider.GITHUB  # Default
            else:
                raise ValueError(f'Invalid repository identifier: {repository}')

        return provider, owner, repo

    async def _prepare_clone_url(self, repo_info: RepositoryInfo) -> str:
        """
        Prepare clone URL with authentication if needed.

        Args:
            repo_info: Repository information

        Returns:
            Clone URL with authentication
        """
        clone_url = repo_info.clone_url

        if repo_info.provider == RepositoryProvider.GITHUB and self.github_token:
            # Add GitHub token to URL
            if clone_url.startswith('https://github.com/'):
                clone_url = clone_url.replace(
                    'https://github.com/', f'https://{self.github_token}@github.com/'
                )
        elif repo_info.provider == RepositoryProvider.GITLAB and self.gitlab_token:
            # Add GitLab token to URL
            if clone_url.startswith('https://gitlab.com/'):
                clone_url = clone_url.replace(
                    'https://gitlab.com/',
                    f'https://oauth2:{self.gitlab_token}@gitlab.com/',
                )
        elif (
            repo_info.provider == RepositoryProvider.BITBUCKET and self.bitbucket_token
        ):
            # Add Bitbucket token to URL
            if clone_url.startswith('https://bitbucket.org/'):
                clone_url = clone_url.replace(
                    'https://bitbucket.org/',
                    f'https://x-token-auth:{self.bitbucket_token}@bitbucket.org/',
                )

        return clone_url

    # GitHub API methods
    async def _get_github_repo_info(self, owner: str, repo: str) -> RepositoryInfo:
        """Get GitHub repository information."""
        if not self.session:
            self.session = aiohttp.ClientSession()

        headers = {}
        if self.github_token:
            headers['Authorization'] = f'token {self.github_token}'

        url = f'{self.github_api_base}/repos/{owner}/{repo}'

        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return RepositoryInfo(
                        name=data['name'],
                        full_name=data['full_name'],
                        provider=RepositoryProvider.GITHUB,
                        url=data['html_url'],
                        clone_url=data['clone_url'],
                        default_branch=data['default_branch'],
                        description=data.get('description'),
                        topics=data.get('topics', []),
                        language=data.get('language'),
                        size=data.get('size', 0),
                        private=data.get('private', False),
                    )
                else:
                    raise RepositoryAccessError(f'GitHub API error: {response.status}')

        except Exception as e:
            logger.error(f'Error getting GitHub repo info: {e}')
            raise RepositoryAccessError(
                f'Failed to get GitHub repository info: {str(e)}'
            )

    async def _get_github_accessible_repos(self) -> list[str]:
        """Get accessible GitHub repositories."""
        if not self.session:
            self.session = aiohttp.ClientSession()

        headers = {'Authorization': f'token {self.github_token}'}
        repositories = []

        # Get user repositories
        url = f'{self.github_api_base}/user/repos'
        params = {'per_page': 100, 'sort': 'updated'}

        try:
            async with self.session.get(
                url, headers=headers, params=params
            ) as response:
                if response.status == 200:
                    repos = await response.json()
                    for repo in repos:
                        repositories.append(repo['full_name'])

        except Exception as e:
            logger.error(f'Error getting GitHub repositories: {e}')

        return repositories

    async def _check_github_access(self, owner: str, repo: str) -> bool:
        """Check GitHub repository access."""
        try:
            await self._get_github_repo_info(owner, repo)
            return True
        except RepositoryAccessError:
            return False

    # GitLab API methods
    async def _get_gitlab_repo_info(self, owner: str, repo: str) -> RepositoryInfo:
        """Get GitLab repository information."""
        if not self.session:
            self.session = aiohttp.ClientSession()

        headers = {}
        if self.gitlab_token:
            headers['Authorization'] = f'Bearer {self.gitlab_token}'

        # GitLab uses project ID or URL-encoded path
        project_path = f'{owner}/{repo}'.replace('/', '%2F')
        url = f'{self.gitlab_api_base}/projects/{project_path}'

        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    return RepositoryInfo(
                        name=data['name'],
                        full_name=data['path_with_namespace'],
                        provider=RepositoryProvider.GITLAB,
                        url=data['web_url'],
                        clone_url=data['http_url_to_repo'],
                        default_branch=data['default_branch'],
                        description=data.get('description'),
                        topics=data.get('topics', []),
                        language=None,  # GitLab doesn't provide primary language in this API
                        size=0,  # GitLab doesn't provide size in this API
                        private=data.get('visibility') == 'private',
                    )
                else:
                    raise RepositoryAccessError(f'GitLab API error: {response.status}')

        except Exception as e:
            logger.error(f'Error getting GitLab repo info: {e}')
            raise RepositoryAccessError(
                f'Failed to get GitLab repository info: {str(e)}'
            )

    async def _get_gitlab_accessible_repos(self) -> list[str]:
        """Get accessible GitLab repositories."""
        if not self.session:
            self.session = aiohttp.ClientSession()

        headers = {'Authorization': f'Bearer {self.gitlab_token}'}
        repositories = []

        # Get user projects
        url = f'{self.gitlab_api_base}/projects'
        params = {'membership': 'true', 'per_page': 100, 'order_by': 'updated_at'}

        try:
            async with self.session.get(
                url, headers=headers, params=params
            ) as response:
                if response.status == 200:
                    projects = await response.json()
                    for project in projects:
                        repositories.append(project['path_with_namespace'])

        except Exception as e:
            logger.error(f'Error getting GitLab repositories: {e}')

        return repositories

    async def _check_gitlab_access(self, owner: str, repo: str) -> bool:
        """Check GitLab repository access."""
        try:
            await self._get_gitlab_repo_info(owner, repo)
            return True
        except RepositoryAccessError:
            return False

    # Bitbucket API methods
    async def _get_bitbucket_repo_info(self, owner: str, repo: str) -> RepositoryInfo:
        """Get Bitbucket repository information."""
        if not self.session:
            self.session = aiohttp.ClientSession()

        headers = {}
        if self.bitbucket_token:
            headers['Authorization'] = f'Bearer {self.bitbucket_token}'

        url = f'{self.bitbucket_api_base}/repositories/{owner}/{repo}'

        try:
            async with self.session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    clone_links = data.get('links', {}).get('clone', [])
                    https_clone = next(
                        (
                            link['href']
                            for link in clone_links
                            if link['name'] == 'https'
                        ),
                        '',
                    )

                    return RepositoryInfo(
                        name=data['name'],
                        full_name=data['full_name'],
                        provider=RepositoryProvider.BITBUCKET,
                        url=data['links']['html']['href'],
                        clone_url=https_clone,
                        default_branch=data.get('mainbranch', {}).get('name', 'main'),
                        description=data.get('description'),
                        topics=[],  # Bitbucket doesn't have topics in this API
                        language=data.get('language'),
                        size=data.get('size', 0),
                        private=data.get('is_private', False),
                    )
                else:
                    raise RepositoryAccessError(
                        f'Bitbucket API error: {response.status}'
                    )

        except Exception as e:
            logger.error(f'Error getting Bitbucket repo info: {e}')
            raise RepositoryAccessError(
                f'Failed to get Bitbucket repository info: {str(e)}'
            )

    async def _get_bitbucket_accessible_repos(self) -> list[str]:
        """Get accessible Bitbucket repositories."""
        if not self.session:
            self.session = aiohttp.ClientSession()

        headers = {'Authorization': f'Bearer {self.bitbucket_token}'}
        repositories = []

        # Get user repositories
        url = f'{self.bitbucket_api_base}/repositories'
        params = {'role': 'member', 'pagelen': 100}

        try:
            async with self.session.get(
                url, headers=headers, params=params
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    for repo in data.get('values', []):
                        repositories.append(repo['full_name'])

        except Exception as e:
            logger.error(f'Error getting Bitbucket repositories: {e}')

        return repositories

    async def _check_bitbucket_access(self, owner: str, repo: str) -> bool:
        """Check Bitbucket repository access."""
        try:
            await self._get_bitbucket_repo_info(owner, repo)
            return True
        except RepositoryAccessError:
            return False
