# GitHub Project Setup Skill - 使用指南

## 📦 安装完成！

你的 GitHub Project Setup Skill 已安装在：
```
~/claude_skills/github_project_skill.py
```

---

## 🚀 快速开始

### 步骤 1：设置环境（第一次运行）

```python
# 在你的 Python 脚本开头添加：
import sys
from pathlib import Path

skills_dir = Path.home() / 'claude_skills'
sys.path.insert(0, str(skills_dir))
```

### 步骤 2：导入和使用

```python
from claude_skills import GitHubProjectAgent

# 创建 Agent
agent = GitHubProjectAgent('./my_project')

# 设置新项目
result = agent.setup_new_project('my-awesome-project')

# 检查结果
if result['success']:
    print(f"✓ 项目已创建: {result['project_url']}")
else:
    print(f"✗ 失败: {result['message']}")
```

---

## 📋 常用示例

### 示例 1：创建新项目（最简单）

```python
from pathlib import Path
import sys

# 配置环境
skills_dir = Path.home() / 'claude_skills'
sys.path.insert(0, str(skills_dir))

from claude_skills import GitHubProjectAgent

# 创建项目
agent = GitHubProjectAgent('./new_project')
result = agent.setup_new_project('my-first-project')

print(result)
```

### 示例 2：添加文件并提交

```python
from claude_skills import GitHubProjectAgent

agent = GitHubProjectAgent('./my_project')

# 添加新文件
result = agent.add_new_file_and_commit(
    file_path='docs/API.md',
    content='# API 文档\n...',
    commit_message='docs: Add API documentation'
)

print(f"✓ {result['message']}")
```

### 示例 3：推送到 GitHub

```python
from claude_skills import GitHubProjectAgent

agent = GitHubProjectAgent('./my_project')
result = agent.sync_to_github()

print(f"✓ {result['message']}")
```

### 示例 4：使用 Skill 获得更多控制

```python
from claude_skills import GitHubProjectSkill

skill = GitHubProjectSkill('./my_project')

# 自定义设置
result = skill.setup_project(
    repo_name='my-project',
    create_readme=True,
    create_gitignore=True,
    public=True,
    push_to_github=True
)

if result.success:
    print(f"✓ {result.message}")
    print(f"  URL: {result.data['repo_url']}")
```

---

## 🎯 常见任务

### 任务 1：批量创建项目

```python
from claude_skills import GitHubProjectAgent

projects = [
    'project-a',
    'project-b',
    'project-c'
]

for project in projects:
    agent = GitHubProjectAgent(f'./{project}')
    result = agent.setup_new_project(project)

    if result['success']:
        print(f"✓ {project}: {result['project_url']}")
    else:
        print(f"✗ {project}: {result['message']}")
```

### 任务 2：创建 Python 项目模板

```python
from claude_skills import GitHubProjectAgent

def create_python_project(name: str):
    agent = GitHubProjectAgent(f'./{name}')

    # 1. 基础设置
    result = agent.setup_new_project(name)
    if not result['success']:
        return False

    # 2. 添加 Python 文件
    agent.add_new_file_and_commit(
        'requirements.txt',
        'requests==2.31.0\npython-dotenv==1.0.0\n',
        'chore: Add dependencies'
    )

    # 3. 添加包文件
    agent.add_new_file_and_commit(
        'src/__init__.py',
        '"""Python 项目"""\n__version__ = "0.1.0"\n',
        'feat: Initialize package'
    )

    # 4. 同步到 GitHub
    agent.sync_to_github()

    print(f"✓ Python 项目 {name} 已创建")
    return True

create_python_project('my-python-lib')
```

### 任务 3：为现有项目添加文件

```python
from claude_skills import GitHubProjectAgent

agent = GitHubProjectAgent('./existing_project')

# 添加多个文件
files = [
    ('LICENSE', 'MIT License...', 'docs: Add license'),
    ('CHANGELOG.md', '# Changelog\n...', 'docs: Add changelog'),
    ('.gitattributes', '..., 'chore: Add git attributes'),
]

for file_path, content, message in files:
    agent.add_new_file_and_commit(file_path, content, message)

# 一次推送所有更改
agent.sync_to_github()
```

---

## 🔧 故障排除

### 问题 1：找不到模块

```
ModuleNotFoundError: No module named 'claude_skills'
```

**解决方案：**
```python
import sys
from pathlib import Path

# 添加这几行
skills_dir = Path.home() / 'claude_skills'
sys.path.insert(0, str(skills_dir))

from claude_skills import GitHubProjectAgent
```

---

### 问题 2：GitHub 认证失败

```
Error: GitHub 认证失败
```

**解决方案：**
```bash
# 重新认证
gh auth logout
gh auth login

# 选择 HTTPS 和设置 web 认证
```

---

### 问题 3：权限被拒

```
Error: Permission denied
```

**解决方案：**
```bash
# 检查 GitHub token 权限
gh auth status

# 如果需要，重新认证获得完整权限
```

---

## 📚 完整 API 参考

### GitHubProjectAgent（推荐使用）

```python
agent = GitHubProjectAgent(project_path: str)

# 方法

agent.setup_new_project(
    repo_name: str,
    publish_to_github: bool = True
) -> dict
# 创建新项目
# 返回: {'success': bool, 'project_url': str, ...}

agent.add_new_file_and_commit(
    file_path: str,
    content: str,
    commit_message: str
) -> dict
# 添加文件并提交
# 返回: {'success': bool, 'message': str}

agent.sync_to_github() -> dict
# 推送到 GitHub
# 返回: {'success': bool, 'message': str}
```

### GitHubProjectSkill（高级用户）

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
# 完整项目设置
# 返回: SkillResult 对象

skill.add_and_commit(message: str) -> SkillResult
# 提交更改

skill.push_to_github(
    remote: str = 'origin',
    branch: str = 'master'
) -> SkillResult
# 推送代码

skill.list_repositories() -> SkillResult
# 列出所有仓库
```

---

## 💡 最佳实践

### ✅ DO

```python
# 设置环境（一次性）
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / 'claude_skills'))

# 导入 Skill
from claude_skills import GitHubProjectAgent

# 检查结果
result = agent.setup_new_project('repo')
if result['success']:
    print(f"成功: {result['project_url']}")
else:
    print(f"失败: {result['message']}")
```

### ❌ DON'T

```python
# 不要直接运行 CLI 命令
subprocess.run('gh repo create ...')

# 不要假设操作成功
agent.setup_new_project('repo')  # 不检查结果

# 不要混合使用不同的抽象层
git.init()  # 这是底层工具，不要直接用
```

---

## 🆘 需要帮助？

1. **查看文档** - 这个文件
2. **查看代码注释** - github_project_skill.py 中有详细注释
3. **查看示例** - 本文件中有多个实例
4. **检查集成指南** - CLAUDE_CODE_INTEGRATION.md

---

## 📝 下一步

- [ ] 测试 Skill（运行示例 1）
- [ ] 创建你的第一个项目
- [ ] 尝试添加文件和提交
- [ ] 学习更多高级用法

---

**祝你使用愉快！** 🚀
