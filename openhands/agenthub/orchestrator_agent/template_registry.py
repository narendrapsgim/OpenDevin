"""
Template Registry with default YAML templates.

This module provides a registry of pre-built YAML templates for various
technologies and platforms.
"""

from .types import TemplateParameter, TemplateRegistry, YamlTemplate, YamlTemplateType


def get_default_template_registry() -> TemplateRegistry:
    """Get the default template registry with built-in templates."""
    registry = TemplateRegistry()

    # Add all default templates
    registry.add_template(get_kubernetes_deployment_template())
    registry.add_template(get_kubernetes_service_template())
    registry.add_template(get_helm_chart_template())
    registry.add_template(get_github_actions_ci_template())
    registry.add_template(get_github_actions_cd_template())
    registry.add_template(get_gitlab_ci_template())
    registry.add_template(get_docker_compose_template())
    registry.add_template(get_keephq_workflow_template())
    registry.add_template(get_backstage_catalog_template())
    registry.add_template(get_terraform_aws_template())
    registry.add_template(get_ansible_playbook_template())

    return registry


def get_kubernetes_deployment_template() -> YamlTemplate:
    """Get Kubernetes deployment template."""
    content = """apiVersion: apps/v1
kind: Deployment
metadata:
  name: {{ app_name }}
  labels:
    app: {{ app_name }}
    version: {{ app_version | default('1.0.0') }}
spec:
  replicas: {{ replicas | default(3) }}
  selector:
    matchLabels:
      app: {{ app_name }}
  template:
    metadata:
      labels:
        app: {{ app_name }}
        version: {{ app_version | default('1.0.0') }}
    spec:
      containers:
      - name: {{ app_name }}
        image: {{ image_name }}:{{ image_tag | default('latest') }}
        ports:
        - containerPort: {{ container_port | default(8080) }}
        env:
        {% for key, value in env_vars.items() %}
        - name: {{ key }}
          value: "{{ value }}"
        {% endfor %}
        resources:
          requests:
            memory: {{ memory_request | default('128Mi') }}
            cpu: {{ cpu_request | default('100m') }}
          limits:
            memory: {{ memory_limit | default('512Mi') }}
            cpu: {{ cpu_limit | default('500m') }}
        livenessProbe:
          httpGet:
            path: {{ health_check_path | default('/health') }}
            port: {{ container_port | default(8080) }}
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: {{ readiness_check_path | default('/ready') }}
            port: {{ container_port | default(8080) }}
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: {{ app_name }}-service
  labels:
    app: {{ app_name }}
spec:
  selector:
    app: {{ app_name }}
  ports:
  - protocol: TCP
    port: {{ service_port | default(80) }}
    targetPort: {{ container_port | default(8080) }}
  type: {{ service_type | default('ClusterIP') }}
"""

    parameters = [
        TemplateParameter('app_name', 'string', 'Application name', True),
        TemplateParameter('image_name', 'string', 'Docker image name', True),
        TemplateParameter('image_tag', 'string', 'Docker image tag', False, 'latest'),
        TemplateParameter(
            'app_version', 'string', 'Application version', False, '1.0.0'
        ),
        TemplateParameter('replicas', 'int', 'Number of replicas', False, 3),
        TemplateParameter('container_port', 'int', 'Container port', False, 8080),
        TemplateParameter('service_port', 'int', 'Service port', False, 80),
        TemplateParameter('env_vars', 'dict', 'Environment variables', False, {}),
        TemplateParameter('memory_request', 'string', 'Memory request', False, '128Mi'),
        TemplateParameter('memory_limit', 'string', 'Memory limit', False, '512Mi'),
        TemplateParameter('cpu_request', 'string', 'CPU request', False, '100m'),
        TemplateParameter('cpu_limit', 'string', 'CPU limit', False, '500m'),
    ]

    return YamlTemplate(
        name='kubernetes_deployment',
        type=YamlTemplateType.KUBERNETES,
        description='Kubernetes deployment with service',
        content=content,
        parameters=parameters,
        output_files=['deployment.yaml'],
        tags=['kubernetes', 'deployment', 'service'],
    )


def get_kubernetes_service_template() -> YamlTemplate:
    """Get Kubernetes service template."""
    content = """apiVersion: v1
kind: Service
metadata:
  name: {{ service_name }}
  labels:
    app: {{ app_name }}
spec:
  selector:
    app: {{ app_name }}
  ports:
  - protocol: TCP
    port: {{ service_port | default(80) }}
    targetPort: {{ target_port | default(8080) }}
    {% if node_port %}
    nodePort: {{ node_port }}
    {% endif %}
  type: {{ service_type | default('ClusterIP') }}
"""

    parameters = [
        TemplateParameter('service_name', 'string', 'Service name', True),
        TemplateParameter('app_name', 'string', 'Application name', True),
        TemplateParameter('service_port', 'int', 'Service port', False, 80),
        TemplateParameter('target_port', 'int', 'Target port', False, 8080),
        TemplateParameter('service_type', 'string', 'Service type', False, 'ClusterIP'),
        TemplateParameter('node_port', 'int', 'Node port (for NodePort type)', False),
    ]

    return YamlTemplate(
        name='kubernetes_service',
        type=YamlTemplateType.KUBERNETES,
        description='Kubernetes service',
        content=content,
        parameters=parameters,
        output_files=['service.yaml'],
        tags=['kubernetes', 'service'],
    )


def get_helm_chart_template() -> YamlTemplate:
    """Get Helm chart values template."""
    content = """# Default values for {{ chart_name }}.
# This is a YAML-formatted file.
# Declare variables to be passed into your templates.

replicaCount: {{ replica_count | default(1) }}

image:
  repository: {{ image_repository }}
  pullPolicy: {{ image_pull_policy | default('IfNotPresent') }}
  tag: "{{ image_tag | default('latest') }}"

imagePullSecrets: []
nameOverride: ""
fullnameOverride: ""

serviceAccount:
  create: {{ create_service_account | default(true) }}
  annotations: {}
  name: ""

podAnnotations: {}

podSecurityContext: {}

securityContext: {}

service:
  type: {{ service_type | default('ClusterIP') }}
  port: {{ service_port | default(80) }}

ingress:
  enabled: {{ ingress_enabled | default(false) }}
  className: ""
  annotations: {}
  hosts:
    - host: {{ ingress_host | default('chart-example.local') }}
      paths:
        - path: /
          pathType: Prefix
  tls: []

resources:
  limits:
    cpu: {{ cpu_limit | default('500m') }}
    memory: {{ memory_limit | default('512Mi') }}
  requests:
    cpu: {{ cpu_request | default('100m') }}
    memory: {{ memory_request | default('128Mi') }}

autoscaling:
  enabled: {{ autoscaling_enabled | default(false) }}
  minReplicas: {{ min_replicas | default(1) }}
  maxReplicas: {{ max_replicas | default(100) }}
  targetCPUUtilizationPercentage: {{ target_cpu | default(80) }}

nodeSelector: {}

tolerations: []

affinity: {}

# Application specific configuration
config:
{% for key, value in app_config.items() %}
  {{ key }}: {{ value | to_yaml | indent(2) }}
{% endfor %}
"""

    parameters = [
        TemplateParameter('chart_name', 'string', 'Helm chart name', True),
        TemplateParameter(
            'image_repository', 'string', 'Docker image repository', True
        ),
        TemplateParameter('image_tag', 'string', 'Docker image tag', False, 'latest'),
        TemplateParameter('replica_count', 'int', 'Number of replicas', False, 1),
        TemplateParameter('service_port', 'int', 'Service port', False, 80),
        TemplateParameter('app_config', 'dict', 'Application configuration', False, {}),
    ]

    return YamlTemplate(
        name='helm_values',
        type=YamlTemplateType.HELM,
        description='Helm chart values file',
        content=content,
        parameters=parameters,
        output_files=['values.yaml'],
        tags=['helm', 'kubernetes', 'values'],
    )


def get_github_actions_ci_template() -> YamlTemplate:
    """Get GitHub Actions CI template."""
    content = """name: CI

on:
  push:
    branches: [ {{ default_branch | default('main') }} ]
  pull_request:
    branches: [ {{ default_branch | default('main') }} ]

jobs:
  test:
    runs-on: ubuntu-latest

    strategy:
      matrix:
        {% if 'node' in languages %}
        node-version: [{{ node_versions | join(', ') | default('18, 20') }}]
        {% endif %}
        {% if 'python' in languages %}
        python-version: [{{ python_versions | join(', ') | default('3.9, 3.10, 3.11') }}]
        {% endif %}

    steps:
    - uses: actions/checkout@v4

    {% if 'node' in languages %}
    - name: Use Node.js ${{ matrix.node-version }}
      uses: actions/setup-node@v4
      with:
        node-version: ${{ matrix.node-version }}
        cache: 'npm'

    - name: Install dependencies
      run: npm ci

    - name: Run tests
      run: {{ npm_test_command | default('npm test') }}

    - name: Build
      run: {{ npm_build_command | default('npm run build') }}
    {% endif %}

    {% if 'python' in languages %}
    - name: Set up Python ${{ matrix.python-version }}
      uses: actions/setup-python@v4
      with:
        python-version: ${{ matrix.python-version }}

    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        {% if 'poetry' in build_tools %}
        pip install poetry
        poetry install
        {% elif 'requirements.txt' in dependency_files %}
        pip install -r requirements.txt
        {% endif %}

    - name: Run tests
      run: {{ python_test_command | default('pytest') }}
    {% endif %}

    {% if 'java' in languages %}
    - name: Set up JDK
      uses: actions/setup-java@v4
      with:
        java-version: '{{ java_version | default('11') }}'
        distribution: 'temurin'

    - name: Cache Maven packages
      uses: actions/cache@v3
      with:
        path: ~/.m2
        key: ${{ runner.os }}-m2-${{ hashFiles('**/pom.xml') }}
        restore-keys: ${{ runner.os }}-m2

    - name: Run tests
      run: {{ maven_test_command | default('mvn test') }}
    {% endif %}

    {% if docker_build %}
    - name: Build Docker image
      run: docker build -t {{ app_name }}:${{ github.sha }} .
    {% endif %}
"""

    parameters = [
        TemplateParameter('app_name', 'string', 'Application name', True),
        TemplateParameter('languages', 'list', 'Programming languages', True),
        TemplateParameter('build_tools', 'list', 'Build tools', False, []),
        TemplateParameter('default_branch', 'string', 'Default branch', False, 'main'),
        TemplateParameter('docker_build', 'bool', 'Build Docker image', False, False),
    ]

    return YamlTemplate(
        name='github_actions_ci',
        type=YamlTemplateType.GITHUB_ACTIONS,
        description='GitHub Actions CI workflow',
        content=content,
        parameters=parameters,
        output_files=['.github/workflows/ci.yml'],
        tags=['github-actions', 'ci', 'testing'],
    )


def get_github_actions_cd_template() -> YamlTemplate:
    """Get GitHub Actions CD template."""
    content = """name: CD

on:
  push:
    branches: [ {{ default_branch | default('main') }} ]
    tags: [ 'v*' ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/{{ default_branch | default('main') }}' || startsWith(github.ref, 'refs/tags/')

    steps:
    - uses: actions/checkout@v4

    - name: Configure AWS credentials
      if: {{ deploy_to_aws | default(false) }}
      uses: aws-actions/configure-aws-credentials@v4
      with:
        aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
        aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
        aws-region: {{ aws_region | default('us-east-1') }}

    - name: Login to Amazon ECR
      if: {{ deploy_to_aws | default(false) }}
      id: login-ecr
      uses: aws-actions/amazon-ecr-login@v2

    - name: Build and push Docker image
      if: {{ docker_build | default(true) }}
      env:
        ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
        ECR_REPOSITORY: {{ ecr_repository | default(app_name) }}
        IMAGE_TAG: ${{ github.sha }}
      run: |
        docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG .
        docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
        docker tag $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG $ECR_REGISTRY/$ECR_REPOSITORY:latest
        docker push $ECR_REGISTRY/$ECR_REPOSITORY:latest

    - name: Deploy to Kubernetes
      if: {{ deploy_to_k8s | default(false) }}
      run: |
        echo "${{ secrets.KUBE_CONFIG }}" | base64 -d > kubeconfig
        export KUBECONFIG=kubeconfig
        kubectl set image deployment/{{ app_name }} {{ app_name }}=$ECR_REGISTRY/$ECR_REPOSITORY:${{ github.sha }}
        kubectl rollout status deployment/{{ app_name }}

    - name: Deploy to staging
      if: github.ref == 'refs/heads/{{ default_branch | default('main') }}'
      run: |
        # Add staging deployment commands here
        echo "Deploying to staging environment"

    - name: Deploy to production
      if: startsWith(github.ref, 'refs/tags/')
      run: |
        # Add production deployment commands here
        echo "Deploying to production environment"
"""

    parameters = [
        TemplateParameter('app_name', 'string', 'Application name', True),
        TemplateParameter('default_branch', 'string', 'Default branch', False, 'main'),
        TemplateParameter('deploy_to_aws', 'bool', 'Deploy to AWS', False, False),
        TemplateParameter(
            'deploy_to_k8s', 'bool', 'Deploy to Kubernetes', False, False
        ),
        TemplateParameter('docker_build', 'bool', 'Build Docker image', False, True),
        TemplateParameter('aws_region', 'string', 'AWS region', False, 'us-east-1'),
        TemplateParameter('ecr_repository', 'string', 'ECR repository name', False),
    ]

    return YamlTemplate(
        name='github_actions_cd',
        type=YamlTemplateType.GITHUB_ACTIONS,
        description='GitHub Actions CD workflow',
        content=content,
        parameters=parameters,
        output_files=['.github/workflows/cd.yml'],
        tags=['github-actions', 'cd', 'deployment'],
    )


def get_gitlab_ci_template() -> YamlTemplate:
    """Get GitLab CI template."""
    content = r"""stages:
  - test
  - build
  - deploy

variables:
  DOCKER_DRIVER: overlay2
  DOCKER_TLS_CERTDIR: "/certs"

{% if 'node' in languages %}
test:node:
  stage: test
  image: node:{{ node_version | default('18') }}
  cache:
    paths:
      - node_modules/
  script:
    - npm ci
    - {{ npm_test_command | default('npm test') }}
  coverage: '/Lines\s*:\s*(\d+\.\d+)%/'
{% endif %}

{% if 'python' in languages %}
test:python:
  stage: test
  image: python:{{ python_version | default('3.9') }}
  cache:
    paths:
      - .cache/pip/
  script:
    - pip install --cache-dir .cache/pip -r requirements.txt
    - {{ python_test_command | default('pytest --cov=.') }}
  coverage: '/TOTAL.+?(\d+\%)$/'
{% endif %}

{% if docker_build %}
build:docker:
  stage: build
  image: docker:latest
  services:
    - docker:dind
  script:
    - docker build -t $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA .
    - docker push $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA
    - docker tag $CI_REGISTRY_IMAGE:$CI_COMMIT_SHA $CI_REGISTRY_IMAGE:latest
    - docker push $CI_REGISTRY_IMAGE:latest
  only:
    - {{ default_branch | default('main') }}
{% endif %}

deploy:staging:
  stage: deploy
  script:
    - echo "Deploying to staging environment"
    # Add staging deployment commands here
  environment:
    name: staging
    url: {{ staging_url | default('https://staging.example.com') }}
  only:
    - {{ default_branch | default('main') }}

deploy:production:
  stage: deploy
  script:
    - echo "Deploying to production environment"
    # Add production deployment commands here
  environment:
    name: production
    url: {{ production_url | default('https://example.com') }}
  when: manual
  only:
    - tags
"""

    parameters = [
        TemplateParameter('languages', 'list', 'Programming languages', True),
        TemplateParameter('default_branch', 'string', 'Default branch', False, 'main'),
        TemplateParameter('docker_build', 'bool', 'Build Docker image', False, True),
        TemplateParameter('node_version', 'string', 'Node.js version', False, '18'),
        TemplateParameter('python_version', 'string', 'Python version', False, '3.9'),
    ]

    return YamlTemplate(
        name='gitlab_ci',
        type=YamlTemplateType.GITLAB_CI,
        description='GitLab CI/CD pipeline',
        content=content,
        parameters=parameters,
        output_files=['.gitlab-ci.yml'],
        tags=['gitlab', 'ci', 'cd'],
    )


def get_docker_compose_template() -> YamlTemplate:
    """Get Docker Compose template."""
    content = """version: '3.8'

services:
  {{ app_name }}:
    build: .
    ports:
      - "{{ host_port | default(8080) }}:{{ container_port | default(8080) }}"
    environment:
      {% for key, value in env_vars.items() %}
      - {{ key }}={{ value }}
      {% endfor %}
    volumes:
      - ./data:/app/data
    depends_on:
      {% if database_type %}
      - {{ database_type }}
      {% endif %}
      {% if redis_enabled %}
      - redis
      {% endif %}
    restart: unless-stopped
    networks:
      - {{ app_name }}-network

  {% if database_type == 'postgres' %}
  postgres:
    image: postgres:{{ postgres_version | default('15') }}
    environment:
      - POSTGRES_DB={{ db_name | default(app_name) }}
      - POSTGRES_USER={{ db_user | default('user') }}
      - POSTGRES_PASSWORD={{ db_password | default('password') }}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "{{ postgres_port | default(5432) }}:5432"
    restart: unless-stopped
    networks:
      - {{ app_name }}-network
  {% endif %}

  {% if database_type == 'mysql' %}
  mysql:
    image: mysql:{{ mysql_version | default('8.0') }}
    environment:
      - MYSQL_DATABASE={{ db_name | default(app_name) }}
      - MYSQL_USER={{ db_user | default('user') }}
      - MYSQL_PASSWORD={{ db_password | default('password') }}
      - MYSQL_ROOT_PASSWORD={{ db_root_password | default('rootpassword') }}
    volumes:
      - mysql_data:/var/lib/mysql
    ports:
      - "{{ mysql_port | default(3306) }}:3306"
    restart: unless-stopped
    networks:
      - {{ app_name }}-network
  {% endif %}

  {% if redis_enabled %}
  redis:
    image: redis:{{ redis_version | default('7') }}
    ports:
      - "{{ redis_port | default(6379) }}:6379"
    volumes:
      - redis_data:/data
    restart: unless-stopped
    networks:
      - {{ app_name }}-network
  {% endif %}

volumes:
  {% if database_type == 'postgres' %}
  postgres_data:
  {% endif %}
  {% if database_type == 'mysql' %}
  mysql_data:
  {% endif %}
  {% if redis_enabled %}
  redis_data:
  {% endif %}

networks:
  {{ app_name }}-network:
    driver: bridge
"""

    parameters = [
        TemplateParameter('app_name', 'string', 'Application name', True),
        TemplateParameter('host_port', 'int', 'Host port', False, 8080),
        TemplateParameter('container_port', 'int', 'Container port', False, 8080),
        TemplateParameter('env_vars', 'dict', 'Environment variables', False, {}),
        TemplateParameter(
            'database_type',
            'string',
            'Database type',
            False,
            None,
            ['postgres', 'mysql', 'none'],
        ),
        TemplateParameter('redis_enabled', 'bool', 'Enable Redis', False, False),
    ]

    return YamlTemplate(
        name='docker_compose',
        type=YamlTemplateType.DOCKER_COMPOSE,
        description='Docker Compose configuration',
        content=content,
        parameters=parameters,
        output_files=['docker-compose.yml'],
        tags=['docker', 'compose', 'development'],
    )


def get_keephq_workflow_template() -> YamlTemplate:
    """Get KeepHQ workflow template."""
    content = """workflow:
  id: {{ workflow_id }}
  description: {{ workflow_description }}
  triggers:
    {% for trigger in triggers %}
    - type: {{ trigger.type }}
      {% if trigger.type == 'alert' %}
      filters:
        - key: {{ trigger.filter_key | default('severity') }}
          value: {{ trigger.filter_value | default('critical') }}
      {% elif trigger.type == 'webhook' %}
      webhook_url: {{ trigger.webhook_url }}
      {% elif trigger.type == 'schedule' %}
      cron: {{ trigger.cron }}
      {% endif %}
    {% endfor %}

  steps:
    {% for step in steps %}
    - name: {{ step.name }}
      provider: {{ step.provider }}
      {% if step.provider == 'slack' %}
      config:
        webhook_url: {{ step.webhook_url }}
        channel: {{ step.channel | default('#alerts') }}
        message: |
          {{ step.message | default('Alert: {{ alert.name }}') }}
      {% elif step.provider == 'email' %}
      config:
        to: {{ step.to }}
        subject: {{ step.subject | default('Alert Notification') }}
        body: |
          {{ step.body | default('Alert details: {{ alert.description }}') }}
      {% elif step.provider == 'pagerduty' %}
      config:
        integration_key: {{ step.integration_key }}
        severity: {{ step.severity | default('critical') }}
        summary: {{ step.summary | default('{{ alert.name }}') }}
      {% elif step.provider == 'webhook' %}
      config:
        url: {{ step.url }}
        method: {{ step.method | default('POST') }}
        headers:
          Content-Type: application/json
        body: |
          {
            "alert": "{{ alert.name }}",
            "severity": "{{ alert.severity }}",
            "timestamp": "{{ alert.timestamp }}"
          }
      {% endif %}
      {% if step.condition %}
      condition: {{ step.condition }}
      {% endif %}
    {% endfor %}

  {% if escalation_policy %}
  escalation:
    - delay: {{ escalation_policy.first_delay | default('5m') }}
      action: {{ escalation_policy.first_action }}
    - delay: {{ escalation_policy.second_delay | default('15m') }}
      action: {{ escalation_policy.second_action }}
  {% endif %}
"""

    parameters = [
        TemplateParameter('workflow_id', 'string', 'Workflow ID', True),
        TemplateParameter(
            'workflow_description', 'string', 'Workflow description', True
        ),
        TemplateParameter('triggers', 'list', 'Workflow triggers', True),
        TemplateParameter('steps', 'list', 'Workflow steps', True),
        TemplateParameter('escalation_policy', 'dict', 'Escalation policy', False),
    ]

    return YamlTemplate(
        name='keephq_workflow',
        type=YamlTemplateType.KEEPHQ,
        description='KeepHQ incident response workflow',
        content=content,
        parameters=parameters,
        output_files=['keep.yaml'],
        tags=['keephq', 'incident-response', 'alerting'],
    )


def get_backstage_catalog_template() -> YamlTemplate:
    """Get Backstage catalog template."""
    content = """apiVersion: backstage.io/v1alpha1
kind: Component
metadata:
  name: {{ component_name }}
  description: {{ component_description }}
  annotations:
    github.com/project-slug: {{ github_project }}
    {% if sonarqube_project %}
    sonarqube.org/project-key: {{ sonarqube_project }}
    {% endif %}
    {% if grafana_dashboard %}
    grafana/dashboard-selector: {{ grafana_dashboard }}
    {% endif %}
  tags:
    {% for tag in tags %}
    - {{ tag }}
    {% endfor %}
  links:
    - url: {{ repository_url }}
      title: Repository
      icon: github
    {% if documentation_url %}
    - url: {{ documentation_url }}
      title: Documentation
      icon: docs
    {% endif %}
    {% if monitoring_url %}
    - url: {{ monitoring_url }}
      title: Monitoring
      icon: dashboard
    {% endif %}
spec:
  type: {{ component_type | default('service') }}
  lifecycle: {{ lifecycle | default('production') }}
  owner: {{ owner }}
  system: {{ system | default('default') }}
  {% if provides_apis %}
  providesApis:
    {% for api in provides_apis %}
    - {{ api }}
    {% endfor %}
  {% endif %}
  {% if consumes_apis %}
  consumesApis:
    {% for api in consumes_apis %}
    - {{ api }}
    {% endfor %}
  {% endif %}
  {% if depends_on %}
  dependsOn:
    {% for dependency in depends_on %}
    - {{ dependency }}
    {% endfor %}
  {% endif %}
"""

    parameters = [
        TemplateParameter('component_name', 'string', 'Component name', True),
        TemplateParameter(
            'component_description', 'string', 'Component description', True
        ),
        TemplateParameter('owner', 'string', 'Component owner', True),
        TemplateParameter('github_project', 'string', 'GitHub project slug', True),
        TemplateParameter('repository_url', 'string', 'Repository URL', True),
        TemplateParameter(
            'component_type', 'string', 'Component type', False, 'service'
        ),
        TemplateParameter(
            'lifecycle', 'string', 'Lifecycle stage', False, 'production'
        ),
        TemplateParameter('system', 'string', 'System name', False, 'default'),
        TemplateParameter('tags', 'list', 'Component tags', False, []),
    ]

    return YamlTemplate(
        name='backstage_catalog',
        type=YamlTemplateType.BACKSTAGE,
        description='Backstage software catalog entry',
        content=content,
        parameters=parameters,
        output_files=['catalog-info.yaml'],
        tags=['backstage', 'catalog', 'documentation'],
    )


def get_terraform_aws_template() -> YamlTemplate:
    """Get Terraform AWS template."""
    content = """terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  {% if backend_s3 %}
  backend "s3" {
    bucket = "{{ s3_bucket }}"
    key    = "{{ s3_key | default('terraform.tfstate') }}"
    region = "{{ aws_region }}"
  }
  {% endif %}
}

provider "aws" {
  region = "{{ aws_region }}"

  default_tags {
    tags = {
      Environment = "{{ environment }}"
      Project     = "{{ project_name }}"
      ManagedBy   = "Terraform"
    }
  }
}

# VPC
resource "aws_vpc" "main" {
  cidr_block           = "{{ vpc_cidr | default('10.0.0.0/16') }}"
  enable_dns_hostnames = true
  enable_dns_support   = true

  tags = {
    Name = "{{ project_name }}-vpc"
  }
}

# Internet Gateway
resource "aws_internet_gateway" "main" {
  vpc_id = aws_vpc.main.id

  tags = {
    Name = "{{ project_name }}-igw"
  }
}

# Public Subnets
{% for i in range(availability_zones | default(2)) %}
resource "aws_subnet" "public_{{ i + 1 }}" {
  vpc_id                  = aws_vpc.main.id
  cidr_block              = "10.0.{{ (i + 1) * 10 }}.0/24"
  availability_zone       = data.aws_availability_zones.available.names[{{ i }}]
  map_public_ip_on_launch = true

  tags = {
    Name = "{{ project_name }}-public-{{ i + 1 }}"
    Type = "Public"
  }
}
{% endfor %}

# Route Table
resource "aws_route_table" "public" {
  vpc_id = aws_vpc.main.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.main.id
  }

  tags = {
    Name = "{{ project_name }}-public-rt"
  }
}

# Route Table Associations
{% for i in range(availability_zones | default(2)) %}
resource "aws_route_table_association" "public_{{ i + 1 }}" {
  subnet_id      = aws_subnet.public_{{ i + 1 }}.id
  route_table_id = aws_route_table.public.id
}
{% endfor %}

# Security Group
resource "aws_security_group" "app" {
  name_prefix = "{{ project_name }}-"
  vpc_id      = aws_vpc.main.id

  {% for port in allowed_ports %}
  ingress {
    from_port   = {{ port }}
    to_port     = {{ port }}
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  {% endfor %}

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name = "{{ project_name }}-sg"
  }
}

# Data sources
data "aws_availability_zones" "available" {
  state = "available"
}

# Outputs
output "vpc_id" {
  description = "VPC ID"
  value       = aws_vpc.main.id
}

output "public_subnet_ids" {
  description = "Public subnet IDs"
  value       = [
    {% for i in range(availability_zones | default(2)) %}
    aws_subnet.public_{{ i + 1 }}.id,
    {% endfor %}
  ]
}

output "security_group_id" {
  description = "Security group ID"
  value       = aws_security_group.app.id
}
"""

    parameters = [
        TemplateParameter('project_name', 'string', 'Project name', True),
        TemplateParameter('aws_region', 'string', 'AWS region', True),
        TemplateParameter('environment', 'string', 'Environment', True),
        TemplateParameter('vpc_cidr', 'string', 'VPC CIDR block', False, '10.0.0.0/16'),
        TemplateParameter('availability_zones', 'int', 'Number of AZs', False, 2),
        TemplateParameter('allowed_ports', 'list', 'Allowed ports', False, [80, 443]),
        TemplateParameter('backend_s3', 'bool', 'Use S3 backend', False, False),
    ]

    return YamlTemplate(
        name='terraform_aws',
        type=YamlTemplateType.TERRAFORM,
        description='Terraform AWS infrastructure',
        content=content,
        parameters=parameters,
        output_files=['main.tf'],
        tags=['terraform', 'aws', 'infrastructure'],
    )


def get_ansible_playbook_template() -> YamlTemplate:
    """Get Ansible playbook template."""
    content = """---
- name: {{ playbook_name }}
  hosts: {{ target_hosts | default('all') }}
  become: {{ become | default(true) }}
  gather_facts: {{ gather_facts | default(true) }}

  vars:
    app_name: {{ app_name }}
    app_version: {{ app_version | default('latest') }}
    app_port: {{ app_port | default(8080) }}
    app_user: {{ app_user | default('app') }}
    app_dir: {{ app_dir | default('/opt/app') }}

  tasks:
    - name: Update package cache
      package:
        update_cache: yes
      when: ansible_os_family in ['Debian', 'RedHat']

    - name: Install required packages
      package:
        name: "{{ item }}"
        state: present
      loop:
        {% for package in required_packages %}
        - {{ package }}
        {% endfor %}

    - name: Create application user
      user:
        name: "{{ app_user }}"
        system: yes
        shell: /bin/false
        home: "{{ app_dir }}"
        create_home: no

    - name: Create application directory
      file:
        path: "{{ app_dir }}"
        state: directory
        owner: "{{ app_user }}"
        group: "{{ app_user }}"
        mode: '0755'

    {% if docker_deployment %}
    - name: Pull Docker image
      docker_image:
        name: "{{ docker_image }}:{{ app_version }}"
        source: pull

    - name: Run Docker container
      docker_container:
        name: "{{ app_name }}"
        image: "{{ docker_image }}:{{ app_version }}"
        state: started
        restart_policy: unless-stopped
        ports:
          - "{{ app_port }}:{{ app_port }}"
        env:
          {% for key, value in env_vars.items() %}
          {{ key }}: "{{ value }}"
          {% endfor %}
    {% endif %}

    {% if systemd_service %}
    - name: Create systemd service file
      template:
        src: app.service.j2
        dest: /etc/systemd/system/{{ app_name }}.service
        owner: root
        group: root
        mode: '0644'
      notify: restart app service

    - name: Enable and start service
      systemd:
        name: "{{ app_name }}"
        enabled: yes
        state: started
        daemon_reload: yes
    {% endif %}

    - name: Configure firewall
      firewalld:
        port: "{{ app_port }}/tcp"
        permanent: yes
        state: enabled
        immediate: yes
      when: ansible_os_family == 'RedHat'

    - name: Configure UFW
      ufw:
        rule: allow
        port: "{{ app_port }}"
        proto: tcp
      when: ansible_os_family == 'Debian'

  handlers:
    {% if systemd_service %}
    - name: restart app service
      systemd:
        name: "{{ app_name }}"
        state: restarted
    {% endif %}
"""

    parameters = [
        TemplateParameter('playbook_name', 'string', 'Playbook name', True),
        TemplateParameter('app_name', 'string', 'Application name', True),
        TemplateParameter('target_hosts', 'string', 'Target hosts', False, 'all'),
        TemplateParameter(
            'required_packages', 'list', 'Required packages', False, ['curl', 'wget']
        ),
        TemplateParameter(
            'docker_deployment', 'bool', 'Docker deployment', False, False
        ),
        TemplateParameter(
            'systemd_service', 'bool', 'Create systemd service', False, False
        ),
        TemplateParameter('env_vars', 'dict', 'Environment variables', False, {}),
    ]

    return YamlTemplate(
        name='ansible_playbook',
        type=YamlTemplateType.ANSIBLE,
        description='Ansible deployment playbook',
        content=content,
        parameters=parameters,
        output_files=['playbook.yml'],
        tags=['ansible', 'deployment', 'automation'],
    )
