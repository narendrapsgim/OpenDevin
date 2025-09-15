"""
MCP (Model Context Protocol) Integration for external data sources.

This module provides integration with external data sources and services
through the Model Context Protocol to enrich tech stack analysis and
YAML template generation.
"""

from typing import Any, Optional

from openhands.core.logger import openhands_logger as logger

from .types import TechStackAnalysis


class MCPIntegration:
    """
    MCP integration for accessing external data sources.

    This class provides methods to enrich tech stack analysis and YAML
    generation with data from external sources like documentation,
    best practices databases, and configuration repositories.
    """

    def __init__(self):
        """Initialize MCP integration."""
        self.enabled_sources = {
            'documentation': True,
            'best_practices': True,
            'security_guidelines': True,
            'performance_metrics': True,
            'compliance_standards': True,
        }

        # Mock external data sources for demonstration
        self.external_sources = {
            'kubernetes_best_practices': self._get_kubernetes_best_practices,
            'security_guidelines': self._get_security_guidelines,
            'performance_recommendations': self._get_performance_recommendations,
            'compliance_standards': self._get_compliance_standards,
            'framework_documentation': self._get_framework_documentation,
        }

    async def enrich_analysis_data(
        self, template_type: str, analysis_results: dict[str, TechStackAnalysis]
    ) -> dict[str, dict[str, Any]]:
        """
        Enrich tech stack analysis with external data.

        Args:
            template_type: Type of YAML template being generated
            analysis_results: Original analysis results

        Returns:
            Enriched analysis data
        """
        enriched_data = {}

        try:
            for repo_name, analysis in analysis_results.items():
                logger.info(f'Enriching analysis for {repo_name}')

                repo_enrichment = {}

                # Get template-specific best practices
                if template_type:
                    best_practices = await self._get_template_best_practices(
                        template_type, analysis
                    )
                    repo_enrichment['best_practices'] = best_practices

                # Get security recommendations
                security_data = await self._get_security_recommendations(analysis)
                repo_enrichment['security'] = security_data

                # Get performance recommendations
                performance_data = await self._get_performance_data(analysis)
                repo_enrichment['performance'] = performance_data

                # Get compliance information
                compliance_data = await self._get_compliance_data(
                    template_type, analysis
                )
                repo_enrichment['compliance'] = compliance_data

                # Get framework-specific recommendations
                framework_data = await self._get_framework_recommendations(analysis)
                repo_enrichment['frameworks'] = framework_data

                enriched_data[repo_name] = repo_enrichment

        except Exception as e:
            logger.error(f'Error enriching analysis data: {e}')

        return enriched_data

    async def get_template_recommendations(
        self, template_type: str, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """
        Get template-specific recommendations.

        Args:
            template_type: Type of template
            analysis: Tech stack analysis

        Returns:
            Template recommendations
        """
        recommendations: dict[str, Any] = {}

        try:
            if template_type == 'kubernetes':
                recommendations = await self._get_kubernetes_recommendations(analysis)
            elif template_type == 'helm':
                recommendations = await self._get_helm_recommendations(analysis)
            elif template_type == 'github_actions':
                recommendations = await self._get_github_actions_recommendations(
                    analysis
                )
            elif template_type == 'docker_compose':
                recommendations = await self._get_docker_compose_recommendations(
                    analysis
                )
            else:
                recommendations = await self._get_generic_recommendations(analysis)

        except Exception as e:
            logger.error(f'Error getting template recommendations: {e}')

        return recommendations

    async def validate_configuration(
        self, template_type: str, generated_config: dict[str, str]
    ) -> dict[str, Any]:
        """
        Validate generated configuration against best practices.

        Args:
            template_type: Type of template
            generated_config: Generated configuration

        Returns:
            Validation results
        """
        validation_results: dict[str, Any] = {
            'valid': True,
            'warnings': [],
            'errors': [],
            'suggestions': [],
        }

        try:
            # Validate based on template type
            if template_type == 'kubernetes':
                validation_results = await self._validate_kubernetes_config(
                    generated_config
                )
            elif template_type == 'docker_compose':
                validation_results = await self._validate_docker_compose_config(
                    generated_config
                )
            elif template_type in ['github_actions', 'gitlab_ci']:
                validation_results = await self._validate_ci_cd_config(generated_config)

        except Exception as e:
            logger.error(f'Error validating configuration: {e}')
            validation_results['valid'] = False
            validation_results['errors'].append(f'Validation error: {str(e)}')

        return validation_results

    async def get_external_documentation(
        self, technology: str, topic: str
    ) -> Optional[dict[str, Any]]:
        """
        Get external documentation for a technology/topic.

        Args:
            technology: Technology name
            topic: Specific topic

        Returns:
            Documentation data
        """
        try:
            # This would integrate with external documentation sources
            # For now, we'll return mock data
            return {
                'technology': technology,
                'topic': topic,
                'documentation_url': f'https://docs.{technology.lower()}.io/{topic}',
                'summary': f'Documentation for {technology} {topic}',
                'examples': [],
                'best_practices': [],
            }

        except Exception as e:
            logger.error(f'Error getting external documentation: {e}')
            return None

    # Template-specific recommendation methods
    async def _get_template_best_practices(
        self, template_type: str, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get best practices for specific template type."""
        if template_type in self.external_sources:
            source_func = self.external_sources.get(f'{template_type}_best_practices')
            if source_func and callable(source_func):
                return await source_func(analysis)

        return await self._get_generic_best_practices(template_type, analysis)

    async def _get_kubernetes_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get Kubernetes-specific recommendations."""
        recommendations: dict[str, Any] = {
            'resource_limits': {
                'cpu_request': '100m',
                'memory_request': '128Mi',
                'cpu_limit': '500m',
                'memory_limit': '512Mi',
            },
            'security': {
                'run_as_non_root': True,
                'read_only_root_filesystem': True,
                'drop_capabilities': ['ALL'],
            },
            'health_checks': {
                'liveness_probe': True,
                'readiness_probe': True,
                'startup_probe': False,
            },
            'networking': {'network_policy': True, 'service_mesh': False},
        }

        # Adjust based on detected languages/frameworks
        if 'java' in analysis.languages:
            recommendations['resource_limits']['memory_request'] = '256Mi'
            recommendations['resource_limits']['memory_limit'] = '1Gi'
            recommendations['health_checks']['startup_probe'] = True

        if 'node' in analysis.languages:
            recommendations['resource_limits']['cpu_request'] = '50m'
            recommendations['resource_limits']['memory_request'] = '64Mi'

        return recommendations

    async def _get_helm_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get Helm-specific recommendations."""
        return {
            'chart_structure': {
                'use_subchart': len(analysis.dependencies) > 20,
                'include_tests': True,
                'include_notes': True,
            },
            'values': {
                'use_global_values': True,
                'environment_specific': True,
                'secret_management': 'external',
            },
            'templates': {
                'use_helpers': True,
                'validate_required': True,
                'include_rbac': True,
            },
        }

    async def _get_github_actions_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get GitHub Actions-specific recommendations."""
        recommendations: dict[str, Any] = {
            'workflow_structure': {
                'use_matrix_strategy': len(analysis.languages) > 1,
                'cache_dependencies': True,
                'parallel_jobs': True,
            },
            'security': {
                'use_secrets': True,
                'limit_permissions': True,
                'pin_action_versions': True,
            },
            'performance': {
                'use_cache': True,
                'optimize_checkout': True,
                'conditional_steps': True,
            },
        }

        # Language-specific recommendations
        if 'node' in analysis.languages:
            recommendations['node'] = {
                'cache_strategy': 'npm',
                'node_versions': ['18', '20'],
                'use_npm_ci': True,
            }

        if 'python' in analysis.languages:
            recommendations['python'] = {
                'cache_strategy': 'pip',
                'python_versions': ['3.9', '3.10', '3.11'],
                'use_poetry': 'poetry' in analysis.build_tools,
            }

        return recommendations

    async def _get_docker_compose_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get Docker Compose-specific recommendations."""
        return {
            'services': {
                'use_healthchecks': True,
                'restart_policy': 'unless-stopped',
                'resource_limits': True,
            },
            'networking': {'custom_network': True, 'isolate_services': True},
            'volumes': {'named_volumes': True, 'backup_strategy': True},
            'security': {
                'non_root_user': True,
                'read_only_filesystem': True,
                'secrets_management': True,
            },
        }

    async def _get_generic_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get generic recommendations."""
        return {
            'general': {
                'use_version_pinning': True,
                'include_documentation': True,
                'follow_naming_conventions': True,
            },
            'security': {
                'scan_vulnerabilities': True,
                'use_secrets_management': True,
                'apply_least_privilege': True,
            },
            'monitoring': {
                'include_health_checks': True,
                'add_logging': True,
                'metrics_collection': True,
            },
        }

    # Security and compliance methods
    async def _get_security_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get security recommendations based on analysis."""
        security_data: dict[str, Any] = {
            'vulnerabilities': [],
            'recommendations': [],
            'compliance': [],
        }

        # Check for common security issues
        if analysis.secrets_detected:
            security_data['vulnerabilities'].extend(
                [
                    'Potential secrets detected in configuration files',
                    'Review and move secrets to secure storage',
                ]
            )

        # Framework-specific security recommendations
        for framework in analysis.frameworks:
            if framework == 'express':
                security_data['recommendations'].extend(
                    [
                        'Use helmet.js for security headers',
                        'Implement rate limiting',
                        'Validate input data',
                    ]
                )
            elif framework == 'django':
                security_data['recommendations'].extend(
                    [
                        'Enable CSRF protection',
                        'Use HTTPS in production',
                        'Configure secure session settings',
                    ]
                )

        return security_data

    async def _get_performance_data(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get performance recommendations."""
        performance_data: dict[str, Any] = {
            'recommendations': [],
            'metrics': {},
            'optimizations': [],
        }

        # Language-specific performance recommendations
        if 'python' in analysis.languages:
            performance_data['recommendations'].extend(
                [
                    'Use async/await for I/O operations',
                    'Implement connection pooling',
                    'Consider using Gunicorn with multiple workers',
                ]
            )

        if 'node' in analysis.languages:
            performance_data['recommendations'].extend(
                [
                    'Use clustering for CPU-intensive tasks',
                    'Implement caching strategies',
                    'Optimize bundle size',
                ]
            )

        # Resource recommendations based on detected ports/services
        if analysis.detected_ports:
            performance_data['metrics']['recommended_resources'] = {
                'cpu': '100m-500m',
                'memory': '128Mi-512Mi',
                'replicas': 2 if len(analysis.detected_ports) > 1 else 1,
            }

        return performance_data

    async def _get_compliance_data(
        self, template_type: str, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get compliance recommendations."""
        compliance_data: dict[str, Any] = {
            'standards': [],
            'requirements': [],
            'recommendations': [],
        }

        # Add common compliance standards
        compliance_data['standards'].extend(['SOC 2', 'ISO 27001', 'GDPR'])

        # Template-specific compliance
        if template_type == 'kubernetes':
            compliance_data['requirements'].extend(
                ['Pod Security Standards', 'Network Policies', 'RBAC Configuration']
            )

        return compliance_data

    async def _get_framework_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get framework-specific recommendations."""
        framework_data = {}

        for framework in analysis.frameworks:
            framework_data[framework] = await self._get_framework_specific_data(
                framework, analysis
            )

        return framework_data

    async def _get_framework_specific_data(
        self, framework: str, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get specific data for a framework."""
        framework_recommendations: dict[str, Any] = {
            'react': {
                'build_optimization': [
                    'Use React.memo',
                    'Implement code splitting',
                    'Optimize bundle size',
                ],
                'security': [
                    'Sanitize user input',
                    'Use HTTPS',
                    'Implement CSP headers',
                ],
                'performance': [
                    'Use React DevTools',
                    'Implement lazy loading',
                    'Optimize re-renders',
                ],
            },
            'express': {
                'middleware': ['helmet', 'cors', 'compression', 'morgan'],
                'security': ['Rate limiting', 'Input validation', 'Error handling'],
                'performance': ['Connection pooling', 'Caching', 'Clustering'],
            },
            'django': {
                'settings': [
                    'DEBUG=False in production',
                    'Use environment variables',
                    'Configure logging',
                ],
                'security': [
                    'CSRF protection',
                    'SQL injection prevention',
                    'XSS protection',
                ],
                'performance': [
                    'Database optimization',
                    'Caching',
                    'Static file serving',
                ],
            },
        }

        return framework_recommendations.get(
            framework,
            {
                'general': [
                    'Follow framework best practices',
                    'Keep dependencies updated',
                    'Use official documentation',
                ]
            },
        )

    # Validation methods
    async def _validate_kubernetes_config(
        self, config: dict[str, str]
    ) -> dict[str, Any]:
        """Validate Kubernetes configuration."""
        validation: dict[str, Any] = {
            'valid': True,
            'warnings': [],
            'errors': [],
            'suggestions': [],
        }

        # This would perform actual YAML validation
        # For now, we'll add some basic checks
        validation['suggestions'].extend(
            [
                'Consider adding resource limits',
                'Include health checks',
                "Use specific image tags instead of 'latest'",
            ]
        )

        return validation

    async def _validate_docker_compose_config(
        self, config: dict[str, str]
    ) -> dict[str, Any]:
        """Validate Docker Compose configuration."""
        validation: dict[str, Any] = {
            'valid': True,
            'warnings': [],
            'errors': [],
            'suggestions': [],
        }

        validation['suggestions'].extend(
            [
                'Use named volumes for persistent data',
                'Add health checks to services',
                'Consider using secrets for sensitive data',
            ]
        )

        return validation

    async def _validate_ci_cd_config(self, config: dict[str, str]) -> dict[str, Any]:
        """Validate CI/CD configuration."""
        validation: dict[str, Any] = {
            'valid': True,
            'warnings': [],
            'errors': [],
            'suggestions': [],
        }

        validation['suggestions'].extend(
            [
                'Use caching to speed up builds',
                'Pin action versions for security',
                'Add security scanning steps',
            ]
        )

        return validation

    # Mock external data source methods
    async def _get_kubernetes_best_practices(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Mock Kubernetes best practices from external source."""
        return {
            'source': 'kubernetes.io/docs/concepts/configuration/best-practices/',
            'practices': [
                'Use specific image tags',
                'Set resource requests and limits',
                'Use health checks',
                'Implement proper logging',
            ],
        }

    async def _get_security_guidelines(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Mock security guidelines from external source."""
        return {
            'source': 'owasp.org',
            'guidelines': [
                'Input validation',
                'Authentication and authorization',
                'Secure communication',
                'Error handling',
            ],
        }

    async def _get_performance_recommendations(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Mock performance recommendations from external source."""
        return {
            'source': 'web.dev/performance',
            'recommendations': [
                'Optimize images',
                'Minimize HTTP requests',
                'Use caching',
                'Compress resources',
            ],
        }

    async def _get_compliance_standards(
        self, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Mock compliance standards from external source."""
        return {
            'source': 'compliance-database.com',
            'standards': {
                'SOC2': ['Access controls', 'System monitoring', 'Data protection'],
                'GDPR': ['Data minimization', 'Consent management', 'Right to erasure'],
                'HIPAA': ['Data encryption', 'Access logging', 'Audit trails'],
            },
        }

    async def _get_framework_documentation(self, framework: str) -> dict[str, Any]:
        """Mock framework documentation from external source."""
        return {
            'framework': framework,
            'documentation_url': f'https://{framework}.dev/docs',
            'version': 'latest',
            'key_concepts': [],
            'examples': [],
        }

    async def _get_generic_best_practices(
        self, template_type: str, analysis: TechStackAnalysis
    ) -> dict[str, Any]:
        """Get generic best practices for any template type."""
        return {
            'template_type': template_type,
            'general_practices': [
                'Use version control',
                'Document configuration',
                'Follow naming conventions',
                'Implement monitoring',
            ],
            'security_practices': [
                'Use secrets management',
                'Apply least privilege',
                'Regular security updates',
                'Audit access logs',
            ],
        }
