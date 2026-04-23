"""
GitHub Project Setup Skill

基于实际经验编写的可重用 Skill，用于自动化 GitHub 项目创建和初始化。
包含：初始化 Git、创建文档、认证、创建仓库、推送代码等完整流程。

实现原则：
- 隐藏 CLI/API 复杂性
- 返回结构化数据
- 完整的错误处理
- Agent-友好的接口
"""

import os
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum


# ============================================================================
# 数据模型
# ============================================================================

class OperationStatus(Enum):
    """操作状态"""
    SUCCESS = "success"
    FAILED = "failed"
    WARNING = "warning"


@dataclass
class SkillResult:
    """Skill 执行结果"""
    success: bool
    status: OperationStatus
    message: str
    data: Dict = None
    error: Optional[str] = None

    def __post_init__(self):
        if self.data is None:
            self.data = {}


# ============================================================================
# Layer 3: 工具层 - 底层 CLI/API 操作
# ============================================================================

class GitTools:
    """Git 命令行工具的封装"""

    @staticmethod
    def init_repo(path: str) -> Tuple[bool, str]:
        """初始化 Git 仓库"""
        try:
            result = subprocess.run(
                ['git', 'init'],
                cwd=path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0, result.stdout + result.stderr
        except Exception as e:
            return False, str(e)

    @staticmethod
    def add_all(path: str) -> Tuple[bool, str]:
        """添加所有文件到暂存区"""
        try:
            result = subprocess.run(
                ['git', 'add', '.'],
                cwd=path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0, result.stdout + result.stderr
        except Exception as e:
            return False, str(e)

    @staticmethod
    def commit(path: str, message: str) -> Tuple[bool, str]:
        """提交代码"""
        try:
            result = subprocess.run(
                ['git', 'commit', '-m', message],
                cwd=path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0, result.stdout + result.stderr
        except Exception as e:
            return False, str(e)

    @staticmethod
    def push(path: str, remote: str = 'origin', branch: str = 'master') -> Tuple[bool, str]:
        """推送代码"""
        try:
            result = subprocess.run(
                ['git', 'push', '-u', remote, branch],
                cwd=path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0, result.stdout + result.stderr
        except Exception as e:
            return False, str(e)

    @staticmethod
    def config_user(path: str, name: str, email: str) -> Tuple[bool, str]:
        """配置 Git 用户信息"""
        try:
            subprocess.run(['git', 'config', 'user.name', name], cwd=path)
            result = subprocess.run(
                ['git', 'config', 'user.email', email],
                cwd=path,
                capture_output=True,
                text=True
            )
            return result.returncode == 0, result.stdout + result.stderr
        except Exception as e:
            return False, str(e)


class GitHubCLITools:
    """GitHub CLI (gh) 命令行工具的封装"""

    @staticmethod
    def check_auth() -> Tuple[bool, Dict]:
        """检查 GitHub CLI 认证状态"""
        try:
            result = subprocess.run(
                ['gh', 'auth', 'status'],
                capture_output=True,
                text=True
            )

            if result.returncode != 0:
                return False, {'error': result.stderr}

            # 解析输出获取账户信息
            output = result.stdout
            lines = output.split('\n')

            auth_info = {
                'authenticated': True,
                'account': None,
                'token_scope': None,
                'output': output
            }

            # 尝试从输出中提取账户名
            for line in lines:
                if 'Logged in to github.com as' in line:
                    auth_info['account'] = line.split('as')[-1].strip().split()[0]
                elif 'scopes:' in line or 'Token scopes:' in line:
                    auth_info['token_scope'] = line.split(':')[-1].strip()

            return True, auth_info
        except FileNotFoundError:
            return False, {'error': 'GitHub CLI not installed'}
        except Exception as e:
            return False, {'error': str(e)}

    @staticmethod
    def create_repo(
        repo_name: str,
        public: bool = True,
        source_dir: Optional[str] = None,
        push: bool = True
    ) -> Tuple[bool, Dict]:
        """创建 GitHub 仓库"""
        try:
            cmd = ['gh', 'repo', 'create', repo_name]

            if public:
                cmd.append('--public')
            else:
                cmd.append('--private')

            if source_dir:
                cmd.extend(['--source', source_dir])

            if push:
                cmd.append('--push')

            cmd.append('--remote=origin')

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                return True, {
                    'repo_name': repo_name,
                    'url': f'https://github.com/{GitHubCLITools._get_username()}/{repo_name}',
                    'output': result.stdout
                }
            else:
                return False, {'error': result.stderr}
        except Exception as e:
            return False, {'error': str(e)}

    @staticmethod
    def _get_username() -> str:
        """获取 GitHub 用户名"""
        try:
            result = subprocess.run(
                ['gh', 'api', 'user', '--jq', '.login'],
                capture_output=True,
                text=True
            )
            return result.stdout.strip() if result.returncode == 0 else 'unknown'
        except:
            return 'unknown'

    @staticmethod
    def list_repos() -> Tuple[bool, List[Dict]]:
        """列出用户的所有仓库"""
        try:
            result = subprocess.run(
                ['gh', 'repo', 'list', '--json', 'name,url,isPrivate'],
                capture_output=True,
                text=True
            )

            if result.returncode == 0:
                import json
                repos = json.loads(result.stdout)
                return True, repos
            else:
                return False, []
        except Exception as e:
            return False, []


class FileTools:
    """文件操作工具"""

    @staticmethod
    def create_file(path: str, content: str) -> Tuple[bool, str]:
        """创建文件"""
        try:
            os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
            with open(path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, f"Created {path}"
        except Exception as e:
            return False, str(e)

    @staticmethod
    def create_gitignore(path: str, patterns: List[str]) -> Tuple[bool, str]:
        """创建 .gitignore 文件"""
        content = '\n'.join(patterns) + '\n'
        return FileTools.create_file(path, content)

    @staticmethod
    def ensure_dir(path: str) -> Tuple[bool, str]:
        """确保目录存在"""
        try:
            os.makedirs(path, exist_ok=True)
            return True, f"Directory {path} ready"
        except Exception as e:
            return False, str(e)


# ============================================================================
# Layer 2: Skill 层 - 高级业务逻辑
# ============================================================================

class GitHubProjectSkill:
    """
    GitHub 项目初始化 Skill

    这个 Skill 封装了完整的项目创建流程：
    1. 初始化 Git 仓库
    2. 创建必要文档
    3. 验证 GitHub 认证
    4. 在 GitHub 创建仓库
    5. 推送代码
    """

    # 默认的 .gitignore 内容
    DEFAULT_GITIGNORE = [
        '# Python',
        '__pycache__/',
        '*.py[cod]',
        '*$py.class',
        '*.so',
        '.Python',
        'env/',
        'venv/',
        '*.egg-info/',
        'dist/',
        'build/',
        '',
        '# IDE',
        '.vscode/',
        '.idea/',
        '*.swp',
        '*.swo',
        '',
        '# OS',
        '.DS_Store',
        'Thumbs.db',
        '',
        '# Project',
        '*_output/',
        '*.tmp',
        '*.bak',
    ]

    def __init__(self, project_path: str):
        """
        初始化 Skill

        Args:
            project_path: 项目路径
        """
        self.project_path = project_path
        self.git = GitTools()
        self.gh = GitHubCLITools()
        self.file_tools = FileTools()
        self.operations_log = []

    def setup_project(
        self,
        repo_name: str,
        create_readme: bool = True,
        create_gitignore: bool = True,
        public: bool = True,
        push_to_github: bool = True
    ) -> SkillResult:
        """
        完整的项目设置流程

        这是主要的 Skill 方法，协调所有子操作

        Args:
            repo_name: GitHub 仓库名称
            create_readme: 是否创建 README.md
            create_gitignore: 是否创建 .gitignore
            public: 是否为公开仓库
            push_to_github: 是否推送到 GitHub

        Returns:
            SkillResult: 操作结果
        """
        self.operations_log = []

        try:
            # Step 1: 初始化 Git 仓库
            if not self._init_git():
                return self._fail("Git 初始化失败")

            # Step 2: 创建 .gitignore
            if create_gitignore:
                if not self._create_gitignore():
                    return self._fail(".gitignore 创建失败")

            # Step 3: 创建 README.md
            if create_readme:
                if not self._create_readme(repo_name):
                    return self._fail("README.md 创建失败")

            # Step 4: 第一次 commit
            if not self._initial_commit():
                return self._fail("初始 Commit 失败")

            # Step 5: 验证 GitHub 认证
            if push_to_github:
                auth_ok, auth_info = self.gh.check_auth()
                if not auth_ok:
                    return self._fail(f"GitHub 认证失败: {auth_info.get('error')}")
                self._log(f"✓ GitHub 已认证: {auth_info.get('account')}")

            # Step 6: 在 GitHub 创建仓库并推送
            if push_to_github:
                if not self._create_and_push_repo(repo_name, public):
                    return self._fail("仓库创建/推送失败")

            # 成功！
            return SkillResult(
                success=True,
                status=OperationStatus.SUCCESS,
                message=f"项目 {repo_name} 已成功设置",
                data={
                    'project_path': self.project_path,
                    'repo_name': repo_name,
                    'repo_url': f'https://github.com/{self._get_username()}/{repo_name}',
                    'operations': self.operations_log,
                    'files_created': [
                        '.git/',
                        '.gitignore' if create_gitignore else None,
                        'README.md' if create_readme else None,
                    ]
                }
            )

        except Exception as e:
            return self._fail(f"未预期的错误: {str(e)}")

    def add_and_commit(self, message: str) -> SkillResult:
        """
        添加所有文件并提交

        Args:
            message: 提交信息

        Returns:
            SkillResult: 操作结果
        """
        try:
            # 添加所有文件
            success, output = self.git.add_all(self.project_path)
            if not success:
                return self._fail(f"添加文件失败: {output}")
            self._log(f"✓ 文件已添加")

            # 提交
            success, output = self.git.commit(self.project_path, message)
            if not success:
                return self._fail(f"提交失败: {output}")
            self._log(f"✓ 已提交: {message}")

            return SkillResult(
                success=True,
                status=OperationStatus.SUCCESS,
                message=f"已提交: {message}",
                data={'message': message}
            )
        except Exception as e:
            return self._fail(f"提交失败: {str(e)}")

    def push_to_github(self, remote: str = 'origin', branch: str = 'master') -> SkillResult:
        """
        推送代码到 GitHub

        Args:
            remote: 远程名称
            branch: 分支名称

        Returns:
            SkillResult: 操作结果
        """
        try:
            success, output = self.git.push(self.project_path, remote, branch)
            if not success:
                return self._fail(f"推送失败: {output}")

            return SkillResult(
                success=True,
                status=OperationStatus.SUCCESS,
                message=f"已推送到 {remote}/{branch}",
                data={'remote': remote, 'branch': branch}
            )
        except Exception as e:
            return self._fail(f"推送失败: {str(e)}")

    def list_repositories(self) -> SkillResult:
        """
        列出 GitHub 上的所有仓库

        Returns:
            SkillResult: 仓库列表
        """
        try:
            success, repos = self.gh.list_repos()
            if not success:
                return self._fail("无法列出仓库")

            return SkillResult(
                success=True,
                status=OperationStatus.SUCCESS,
                message=f"找到 {len(repos)} 个仓库",
                data={'repositories': repos, 'count': len(repos)}
            )
        except Exception as e:
            return self._fail(f"列表查询失败: {str(e)}")

    # ========================================================================
    # 私有方法 - 子操作
    # ========================================================================

    def _init_git(self) -> bool:
        """初始化 Git 仓库"""
        success, output = self.git.init_repo(self.project_path)
        if success:
            self._log("✓ Git 仓库已初始化")
            # 配置用户信息
            self.git.config_user(self.project_path, 'Agent', 'agent@example.com')
        else:
            self._log(f"✗ Git 初始化失败: {output}")
        return success

    def _create_gitignore(self) -> bool:
        """创建 .gitignore 文件"""
        path = os.path.join(self.project_path, '.gitignore')
        success, msg = self.file_tools.create_gitignore(path, self.DEFAULT_GITIGNORE)
        if success:
            self._log("✓ .gitignore 已创建")
        else:
            self._log(f"✗ .gitignore 创建失败: {msg}")
        return success

    def _create_readme(self, repo_name: str) -> bool:
        """创建 README.md 文件"""
        path = os.path.join(self.project_path, 'README.md')
        content = f"""# {repo_name}

项目描述...

## 快速开始

```bash
# 克隆仓库
git clone https://github.com/<username>/{repo_name}

# 进入项目
cd {repo_name}
```

## 使用说明

...

## 许可证

MIT License
"""
        success, msg = self.file_tools.create_file(path, content)
        if success:
            self._log("✓ README.md 已创建")
        else:
            self._log(f"✗ README.md 创建失败: {msg}")
        return success

    def _initial_commit(self) -> bool:
        """进行首次提交"""
        success, _ = self.git.add_all(self.project_path)
        if not success:
            self._log("✗ 添加文件失败")
            return False

        success, output = self.git.commit(
            self.project_path,
            "Initial commit: Project setup"
        )
        if success:
            self._log("✓ 初始提交已完成")
        else:
            self._log(f"✗ 提交失败: {output}")
        return success

    def _create_and_push_repo(self, repo_name: str, public: bool) -> bool:
        """在 GitHub 创建仓库并推送"""
        success, result = self.gh.create_repo(
            repo_name,
            public=public,
            source_dir=self.project_path,
            push=True
        )

        if success:
            self._log(f"✓ GitHub 仓库已创建: {result.get('url')}")
        else:
            self._log(f"✗ 仓库创建失败: {result.get('error')}")

        return success

    def _get_username(self) -> str:
        """获取 GitHub 用户名"""
        return self.gh._get_username()

    def _log(self, message: str) -> None:
        """记录操作日志"""
        self.operations_log.append(message)
        print(message)

    def _fail(self, message: str) -> SkillResult:
        """返回失败结果"""
        self._log(f"✗ {message}")
        return SkillResult(
            success=False,
            status=OperationStatus.FAILED,
            message=message,
            error=message,
            data={'operations': self.operations_log}
        )


# ============================================================================
# Layer 1: Agent 使用层 - 简化接口
# ============================================================================

class GitHubProjectAgent:
    """
    Agent 级别的 GitHub 项目管理

    这是 Agent 使用的高级接口，完全隐藏了底层细节
    """

    def __init__(self, project_path: str):
        self.skill = GitHubProjectSkill(project_path)

    def setup_new_project(
        self,
        repo_name: str,
        publish_to_github: bool = True
    ) -> Dict:
        """
        Agent 的简化接口：一行代码设置新项目

        Args:
            repo_name: 项目名称
            publish_to_github: 是否发布到 GitHub

        Returns:
            执行结果字典
        """
        result = self.skill.setup_project(
            repo_name=repo_name,
            create_readme=True,
            create_gitignore=True,
            public=True,
            push_to_github=publish_to_github
        )

        return {
            'success': result.success,
            'message': result.message,
            'project_url': result.data.get('repo_url') if result.success else None,
            'project_path': result.data.get('project_path'),
            'log': result.data.get('operations', [])
        }

    def add_new_file_and_commit(
        self,
        file_path: str,
        content: str,
        commit_message: str
    ) -> Dict:
        """
        添加新文件并提交

        Args:
            file_path: 文件路径（相对于项目）
            content: 文件内容
            commit_message: 提交信息

        Returns:
            执行结果
        """
        # 创建文件
        full_path = os.path.join(self.skill.project_path, file_path)
        success, msg = FileTools.create_file(full_path, content)

        if not success:
            return {
                'success': False,
                'message': f"文件创建失败: {msg}"
            }

        # 提交
        result = self.skill.add_and_commit(commit_message)

        return {
            'success': result.success,
            'message': result.message,
            'file': file_path
        }

    def sync_to_github(self) -> Dict:
        """推送最新更改到 GitHub"""
        result = self.skill.push_to_github()
        return {
            'success': result.success,
            'message': result.message
        }


# ============================================================================
# 测试和使用示例
# ============================================================================

def example_usage():
    """使用示例"""
    print("=" * 60)
    print("GitHub Project Setup Skill - 使用示例")
    print("=" * 60)

    # 示例 1: 使用 Agent 级别接口（推荐）
    print("\n【示例 1】使用 Agent 级别接口（最简化）")
    agent = GitHubProjectAgent(project_path="./my_project")
    result = agent.setup_new_project(repo_name="my-awesome-project")
    print(f"结果: {result['success']}")
    print(f"URL: {result['project_url']}")

    # 示例 2: 使用 Skill 级别接口（更多控制）
    print("\n【示例 2】使用 Skill 级别接口（更多控制）")
    skill = GitHubProjectSkill(project_path="./another_project")
    result = skill.setup_project(
        repo_name="another-project",
        create_readme=True,
        create_gitignore=True,
        public=True,
        push_to_github=True
    )
    if result.success:
        print(f"✓ {result.message}")
        print(f"URL: {result.data['repo_url']}")
    else:
        print(f"✗ {result.error}")

    # 示例 3: 后续操作 - 添加文件
    print("\n【示例 3】后续操作 - 添加文件并提交")
    result = agent.add_new_file_and_commit(
        file_path="CHANGELOG.md",
        content="# Changelog\n\n## [0.1.0] - 2025-04-23\n- Initial release\n",
        commit_message="docs: Add changelog"
    )
    print(f"结果: {result['success']} - {result['message']}")

    # 示例 4: 列出仓库
    print("\n【示例 4】列出所有 GitHub 仓库")
    result = skill.list_repositories()
    if result.success:
        print(f"找到 {result.data['count']} 个仓库")
        for repo in result.data['repositories'][:3]:
            print(f"  - {repo['name']}")


if __name__ == '__main__':
    print("GitHub Project Setup Skill Module")
    print("\n这是一个 Skill 模块，用于 Agent 使用。")
    print("不建议直接运行。请在你的 Agent 代码中导入使用。")
    print("\n导入示例:")
    print("  from github_project_skill import GitHubProjectAgent")
    print("  agent = GitHubProjectAgent('./my_project')")
    print("  result = agent.setup_new_project('my-repo')")
