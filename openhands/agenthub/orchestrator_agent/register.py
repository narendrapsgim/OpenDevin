"""
Registration module for orchestrator agents.

This module registers the orchestrator agents with the OpenHands agent registry.
"""

from openhands.controller.agent import Agent
from openhands.core.logger import openhands_logger as logger

from .orchestrator_agent import OrchestratorAgent
from .tech_stack_analyzer import TechStackAnalyzerAgent
from .yaml_generator import YamlGeneratorAgent


def register_orchestrator_agents():
    """Register all orchestrator agents with the agent registry."""
    try:
        # Register the main orchestrator agent
        Agent.register('OrchestratorAgent', OrchestratorAgent)
        logger.info('Registered OrchestratorAgent')

        # Register specialized agents
        Agent.register('TechStackAnalyzerAgent', TechStackAnalyzerAgent)
        logger.info('Registered TechStackAnalyzerAgent')

        Agent.register('YamlGeneratorAgent', YamlGeneratorAgent)
        logger.info('Registered YamlGeneratorAgent')

        logger.info('Successfully registered all orchestrator agents')

    except Exception as e:
        logger.error(f'Error registering orchestrator agents: {e}')


# Auto-register when module is imported
register_orchestrator_agents()
