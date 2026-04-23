"""
Claude Code Skills 库

使用方式：
    from claude_skills import GitHubProjectAgent

    agent = GitHubProjectAgent('./my_project')
    result = agent.setup_new_project('my-repo')
"""

from github_project_skill import (
    GitHubProjectAgent,
    GitHubProjectSkill,
    GitTools,
    GitHubCLITools,
    FileTools,
    SkillResult,
    OperationStatus
)

__all__ = [
    'GitHubProjectAgent',
    'GitHubProjectSkill',
    'GitTools',
    'GitHubCLITools',
    'FileTools',
    'SkillResult',
    'OperationStatus',
]

__version__ = '0.1.0'
__author__ = 'Claude Code Agent'

print("✓ Claude Code Skills 库已加载")
