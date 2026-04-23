#!/usr/bin/env python3
"""
GitHub Project Setup Skill - 快速开始

使用方法:
  python ~/claude_skills/quick_start.py create <项目名>
  python ~/claude_skills/quick_start.py add <项目路径> <文件名>
  python ~/claude_skills/quick_start.py push <项目路径>
"""

import sys
import os
from pathlib import Path

# 配置 Python 路径
skills_dir = Path.home() / 'claude_skills'
sys.path.insert(0, str(skills_dir))

from github_project_skill import GitHubProjectAgent, GitHubProjectSkill


def print_header(title: str):
    """打印标题"""
    print("\n" + "=" * 70)
    print(f" {title}")
    print("=" * 70)


def print_result(result: dict):
    """打印结果"""
    if result.get('success'):
        print(f"\n✓ 成功: {result.get('message', '操作完成')}")
        if 'project_url' in result:
            print(f"  URL: {result['project_url']}")
        if 'operations' in result:
            print(f"\n操作日志:")
            for log in result['operations']:
                print(f"  {log}")
    else:
        print(f"\n✗ 失败: {result.get('message', '未知错误')}")


def cmd_create(repo_name: str):
    """创建新项目"""
    print_header(f"创建新项目: {repo_name}")

    project_path = f'./{repo_name}'
    agent = GitHubProjectAgent(project_path)

    print(f"\n正在设置项目...")
    print(f"  项目路径: {project_path}")
    print(f"  仓库名称: {repo_name}")

    result = agent.setup_new_project(
        repo_name=repo_name,
        publish_to_github=True
    )

    print_result(result)

    if result['success']:
        print(f"\n接下来的步骤:")
        print(f"  1. 进入目录: cd {project_path}")
        print(f"  2. 添加文件: python ~/claude_skills/quick_start.py add {project_path} <文件名>")
        print(f"  3. 提交和推送: 自动完成，无需手动操作")


def cmd_add(project_path: str, filename: str):
    """添加文件"""
    print_header(f"添加文件: {filename}")

    agent = GitHubProjectAgent(project_path)

    # 简单的文件内容
    content_map = {
        'CHANGELOG.md': '# Changelog\n\n## [0.1.0] - 2025-04-23\n- Initial release\n',
        'LICENSE': 'MIT License\n\nCopyright (c) 2025\n',
        'CONTRIBUTING.md': '# Contributing\n\nPlease see our guidelines.\n',
        'Makefile': '.PHONY: help test\n\nhelp:\n\t@echo "No target specified"\n',
    }

    content = content_map.get(filename, f'# {filename}\n\nContent goes here...\n')

    print(f"正在添加文件...")
    print(f"  文件: {filename}")

    result = agent.add_new_file_and_commit(
        file_path=filename,
        content=content,
        commit_message=f'docs: Add {filename}'
    )

    print_result(result)


def cmd_push(project_path: str):
    """推送到 GitHub"""
    print_header(f"推送到 GitHub")

    agent = GitHubProjectAgent(project_path)

    print(f"正在推送代码...")
    result = agent.sync_to_github()

    print_result(result)


def cmd_list():
    """列出所有仓库"""
    print_header(f"列出 GitHub 仓库")

    skill = GitHubProjectSkill('.')
    result = skill.list_repositories()

    if result.success:
        print(f"\n找到 {result.data['count']} 个仓库:\n")
        for repo in result.data['repositories']:
            private_str = "🔒 私有" if repo.get('isPrivate') else "🌐 公开"
            print(f"  • {repo['name']:30} [{private_str}]")
            print(f"    {repo['url']}\n")
    else:
        print(f"✗ 失败: {result.error}")


def cmd_help():
    """显示帮助"""
    help_text = """
GitHub Project Setup Skill - 快速开始

用法:
  python ~/claude_skills/quick_start.py <命令> [参数]

命令:
  create <项目名>            创建新项目
                            示例: quick_start.py create my-project

  add <项目路径> <文件名>    添加文件并提交
                            示例: quick_start.py add ./my-project README.md

  push <项目路径>            推送到 GitHub
                            示例: quick_start.py push ./my-project

  list                       列出所有 GitHub 仓库
                            示例: quick_start.py list

  help                       显示此帮助信息

示例工作流:

  1. 创建项目
     python ~/claude_skills/quick_start.py create my-awesome-project

  2. 添加文件
     python ~/claude_skills/quick_start.py add ./my-awesome-project CHANGELOG.md

  3. 推送（如果未自动推送）
     python ~/claude_skills/quick_start.py push ./my-awesome-project

详细文档:
  ~/claude_skills/SKILL_USAGE_GUIDE.md
"""
    print(help_text)


def main():
    """主函数"""
    print("\n" + "=" * 70)
    print(" 🚀 GitHub Project Setup Skill - 快速开始")
    print("=" * 70)

    if len(sys.argv) < 2:
        cmd_help()
        return

    command = sys.argv[1].lower()

    if command == 'create':
        if len(sys.argv) < 3:
            print("✗ 错误: 需要提供项目名")
            print("用法: quick_start.py create <项目名>")
            return
        cmd_create(sys.argv[2])

    elif command == 'add':
        if len(sys.argv) < 4:
            print("✗ 错误: 需要提供项目路径和文件名")
            print("用法: quick_start.py add <项目路径> <文件名>")
            return
        cmd_add(sys.argv[2], sys.argv[3])

    elif command == 'push':
        if len(sys.argv) < 3:
            print("✗ 错误: 需要提供项目路径")
            print("用法: quick_start.py push <项目路径>")
            return
        cmd_push(sys.argv[2])

    elif command == 'list':
        cmd_list()

    elif command == 'help':
        cmd_help()

    else:
        print(f"✗ 未知命令: {command}")
        print("运行 'quick_start.py help' 查看帮助")

    print("\n")


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠ 操作被中断")
    except Exception as e:
        print(f"\n✗ 错误: {e}")
        import traceback
        traceback.print_exc()
