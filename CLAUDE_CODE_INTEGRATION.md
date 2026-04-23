# Claude Code 中的 GitHub Project Skill

本文档说明如何在 Claude Code 中使用 `github_project_skill.py`。

---

## 🎯 概述

`github_project_skill.py` 是一个可重用的 Python 模块，封装了完整的 GitHub 项目管理流程。

**架构特点：**
- ✅ 三层设计：工具层 → Skill 层 → Agent 层
- ✅ 隐藏 CLI/API 复杂性
- ✅ 返回结构化数据
- ✅ 完整的错误处理

---

## 📦 方式 1：直接在 Python 代码中导入

### 最简单的方式 - Agent 级接口

```python
from github_project_skill import GitHubProjectAgent

# 创建 Agent
agent = GitHubProjectAgent(project_path="./my_project")

# 一行代码完成项目设置
result = agent.setup_new_project(repo_name="my-awesome-project")

# 检查结果
if result['success']:
    print(f"✓ 项目已创建: {result['project_url']}")
else:
    print(f"✗ 创建失败: {result['message']}")
```

### 更多控制 - Skill 级接口

```python
from github_project_skill import GitHubProjectSkill

skill = GitHubProjectSkill(project_path="./my_project")

# 自定义设置
result = skill.setup_project(
    repo_name="my-project",
    create_readme=True,
    create_gitignore=True,
    public=True,
    push_to_github=True
)

if result.success:
    print(result.data['repo_url'])
```

### 后续操作

```python
# 添加新文件
result = agent.add_new_file_and_commit(
    file_path="CHANGELOG.md",
    content="# 更新日志\n...",
    commit_message="docs: Add changelog"
)

# 同步到 GitHub
result = agent.sync_to_github()

# 列出仓库
result = skill.list_repositories()
for repo in result.data['repositories']:
    print(repo['name'])
```

---

## 🔧 方式 2：创建 Claude Code 自定义 Skill

### 步骤 1：创建 Skill 包装器

在你的 Claude Code hooks 配置中添加一个 Python 脚本：

```python
# .claude/skills/github_setup.py

import json
import sys
from pathlib import Path

# 导入 Skill
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
from github_project_skill import GitHubProjectAgent

def handle_setup_github(args: dict) -> dict:
    """
    Skill handler: 设置 GitHub 项目

    参数:
        project_path: 项目路径
        repo_name: 仓库名称
        publish: 是否发布到 GitHub (默认: True)
    """
    try:
        project_path = args.get('project_path', '.')
        repo_name = args.get('repo_name')
        publish = args.get('publish', True)

        if not repo_name:
            return {
                'success': False,
                'error': 'Missing required argument: repo_name'
            }

        agent = GitHubProjectAgent(project_path)
        result = agent.setup_new_project(
            repo_name=repo_name,
            publish_to_github=publish
        )

        return result
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def handle_commit(args: dict) -> dict:
    """Skill handler: 提交更改"""
    try:
        project_path = args.get('project_path', '.')
        message = args.get('message')

        if not message:
            return {'success': False, 'error': 'Missing message'}

        agent = GitHubProjectAgent(project_path)
        result = agent.skill.add_and_commit(message)

        return {
            'success': result.success,
            'message': result.message
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}

def handle_push(args: dict) -> dict:
    """Skill handler: 推送到 GitHub"""
    try:
        project_path = args.get('project_path', '.')

        agent = GitHubProjectAgent(project_path)
        result = agent.sync_to_github()

        return {
            'success': result.success,
            'message': result.message
        }
    except Exception as e:
        return {'success': False, 'error': str(e)}

# 分发函数
def handle_skill(skill_name: str, args: dict) -> dict:
    """路由不同的 skill 请求"""
    handlers = {
        'setup_github': handle_setup_github,
        'commit': handle_commit,
        'push': handle_push,
    }

    handler = handlers.get(skill_name)
    if not handler:
        return {'success': False, 'error': f'Unknown skill: {skill_name}'}

    return handler(args)

if __name__ == '__main__':
    skill_name = sys.argv[1]
    args = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}

    result = handle_skill(skill_name, args)
    print(json.dumps(result))
```

### 步骤 2：在 Claude Code 配置中注册 Skill

在 `.claude/config.json` 中添加：

```json
{
  "skills": [
    {
      "name": "github:setup",
      "description": "设置 GitHub 项目",
      "command": "python .claude/skills/github_setup.py setup_github",
      "args": {
        "project_path": "string",
        "repo_name": "string",
        "publish": "boolean"
      }
    },
    {
      "name": "github:commit",
      "description": "提交更改",
      "command": "python .claude/skills/github_setup.py commit",
      "args": {
        "project_path": "string",
        "message": "string"
      }
    },
    {
      "name": "github:push",
      "description": "推送到 GitHub",
      "command": "python .claude/skills/github_setup.py push",
      "args": {
        "project_path": "string"
      }
    }
  ]
}
```

### 步骤 3：在 Claude Code 中使用

```
/github:setup project_path=. repo_name=my-project publish=true
/github:commit project_path=. message="Add new feature"
/github:push project_path=.
```

---

## 🚀 方式 3：作为 MCP Server（高级）

### 步骤 1：创建 MCP 服务器

```python
# github_mcp_server.py

import json
from typing import Any
from github_project_skill import GitHubProjectAgent, GitHubProjectSkill

class GitHubMCPServer:
    """GitHub Skill 的 MCP 服务器包装"""

    def __init__(self):
        self.agents = {}

    def process_request(self, request: dict) -> dict:
        """处理 MCP 请求"""
        method = request.get('method')
        params = request.get('params', {})

        if method == 'setup_project':
            return self.setup_project(params)
        elif method == 'add_file':
            return self.add_file(params)
        elif method == 'commit':
            return self.commit(params)
        elif method == 'push':
            return self.push(params)
        elif method == 'list_repos':
            return self.list_repos(params)
        else:
            return {'error': f'Unknown method: {method}'}

    def setup_project(self, params: dict) -> dict:
        """设置项目"""
        project_path = params.get('project_path', '.')
        agent = GitHubProjectAgent(project_path)

        result = agent.setup_new_project(
            repo_name=params['repo_name'],
            publish_to_github=params.get('publish', True)
        )

        return result

    def add_file(self, params: dict) -> dict:
        """添加文件"""
        project_path = params.get('project_path', '.')
        agent = GitHubProjectAgent(project_path)

        return agent.add_new_file_and_commit(
            file_path=params['file_path'],
            content=params['content'],
            commit_message=params.get('message', f'Add {params["file_path"]}')
        )

    def commit(self, params: dict) -> dict:
        """提交"""
        project_path = params.get('project_path', '.')
        agent = GitHubProjectAgent(project_path)

        return agent.skill.add_and_commit(params['message'])

    def push(self, params: dict) -> dict:
        """推送"""
        project_path = params.get('project_path', '.')
        agent = GitHubProjectAgent(project_path)

        return agent.sync_to_github()

    def list_repos(self, params: dict) -> dict:
        """列出仓库"""
        project_path = params.get('project_path', '.')
        skill = GitHubProjectSkill(project_path)

        result = skill.list_repositories()
        return {
            'success': result.success,
            'repositories': result.data.get('repositories', [])
        }

# MCP 服务器主循环
if __name__ == '__main__':
    server = GitHubMCPServer()

    import sys
    for line in sys.stdin:
        try:
            request = json.loads(line)
            response = server.process_request(request)
            print(json.dumps(response))
            sys.stdout.flush()
        except Exception as e:
            print(json.dumps({'error': str(e)}))
            sys.stdout.flush()
```

---

## 📋 实用场景

### 场景 1：快速创建新项目

```python
# 一次性设置
agent = GitHubProjectAgent('./my_new_project')
result = agent.setup_new_project('my-awesome-project')

print(f"✓ 项目已在 {result['project_url']} 创建")
```

### 场景 2：添加学习文档

```python
# 为现有项目添加文档
agent = GitHubProjectAgent('./my_project')

# 添加 API 文档
agent.add_new_file_and_commit(
    file_path='docs/API.md',
    content='# API 文档\n...',
    commit_message='docs: Add API documentation'
)

# 同步到 GitHub
agent.sync_to_github()
```

### 场景 3：批量管理项目

```python
# 为多个项目初始化
projects = ['project-a', 'project-b', 'project-c']

for project in projects:
    agent = GitHubProjectAgent(f'./{project}')
    result = agent.setup_new_project(project)
    print(f"✓ {project}: {result['project_url']}")
```

### 场景 4：项目模板生成

```python
def create_python_project(name: str):
    """创建 Python 项目模板"""
    agent = GitHubProjectAgent(f'./{name}')

    # 设置基础项目
    agent.setup_new_project(name)

    # 添加 Python 特定文件
    agent.add_new_file_and_commit(
        'requirements.txt',
        'requests==2.31.0\npython-dotenv==1.0.0\n',
        'chore: Add dependencies'
    )

    agent.add_new_file_and_commit(
        'src/__init__.py',
        '"""Python 项目包"""\n__version__ = "0.1.0"\n',
        'feat: Initialize package'
    )

    # 同步
    agent.sync_to_github()

    print(f"✓ Python 项目 {name} 已创建")

create_python_project('my-python-lib')
```

---

## 🔄 工作流程总结

```
使用场景
    ↓
选择适合的接口
    ├─ 简单: GitHubProjectAgent（推荐新手）
    ├─ 灵活: GitHubProjectSkill（需要控制）
    └─ 底层: GitTools/GitHubCLITools（高级用户）
    ↓
调用方法
    ↓
获得结构化结果
    ├─ success: bool
    ├─ message: str
    └─ data: dict
    ↓
继续处理或报告
```

---

## 🆘 故障排除

### 问题：GitHub CLI 未安装

```
错误: GitHub CLI not installed
```

**解决方案：**
```bash
winget install GitHub.cli
# 或
choco install gh
```

### 问题：GitHub 认证失败

```
错误: GitHub 认证失败
```

**解决方案：**
```bash
gh auth login
# 按照提示完成认证
```

### 问题：权限不足

```
错误: 权限不足
```

**解决方案：**
```bash
# 检查 GitHub token 权限
gh auth status

# 如果需要，重新认证
gh auth logout
gh auth login
```

---

## 📚 API 参考

### GitHubProjectAgent (推荐)

```python
agent = GitHubProjectAgent(project_path: str)

# 方法
agent.setup_new_project(
    repo_name: str,
    publish_to_github: bool = True
) -> dict

agent.add_new_file_and_commit(
    file_path: str,
    content: str,
    commit_message: str
) -> dict

agent.sync_to_github() -> dict
```

### GitHubProjectSkill (高级)

```python
skill = GitHubProjectSkill(project_path: str)

# 方法
skill.setup_project(
    repo_name: str,
    create_readme: bool = True,
    create_gitignore: bool = True,
    public: bool = True,
    push_to_github: bool = True
) -> SkillResult

skill.add_and_commit(message: str) -> SkillResult

skill.push_to_github(
    remote: str = 'origin',
    branch: str = 'master'
) -> SkillResult

skill.list_repositories() -> SkillResult
```

---

## 💡 下一步

1. **在你的项目中使用这个 Skill**
   ```python
   from github_project_skill import GitHubProjectAgent
   # 使用 Agent...
   ```

2. **创建自定义 Skill**
   - 扩展 `GitHubProjectSkill` 类
   - 添加项目特定的功能

3. **集成到 CI/CD Pipeline**
   - 在 GitHub Actions 中使用
   - 自动创建和管理项目

4. **开发更多 Skill**
   - Docker 部署 Skill
   - 文档生成 Skill
   - 测试运行 Skill

---

## 📖 参考链接

- [GitHub CLI 文档](https://cli.github.com/manual/)
- [GitHub REST API](https://docs.github.com/rest)
- [Claude Code 文档](https://claude.com/claude-code)

---

**记住：这个 Skill 封装了重复工作，让 Agent 下次做类似任务时更加顺畅！** 🚀
