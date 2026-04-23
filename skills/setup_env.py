"""
设置 Claude Code Skills 环境

运行这个脚本来配置 Python 路径
"""

import os
import sys
from pathlib import Path

# 获取 Skills 目录
skills_dir = Path.home() / 'claude_skills'

# 添加到 Python 路径
if str(skills_dir) not in sys.path:
    sys.path.insert(0, str(skills_dir))

print("=" * 60)
print("Claude Code Skills 环境配置")
print("=" * 60)
print(f"\n✓ Skills 目录: {skills_dir}")
print(f"✓ Python 路径已配置")
print(f"\n你现在可以使用:")
print("  from claude_skills import GitHubProjectAgent")
print("\n详细使用方法见: SKILL_USAGE_GUIDE.md")
print("=" * 60)
