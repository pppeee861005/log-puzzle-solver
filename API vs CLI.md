# API vs CLI 完全對比指南

從根本上理解兩種軟體介面的區別、優缺點和使用場景。

---

## 🎯 核心定義

### API (Application Programming Interface)
**應用程式介面** - 程式之間溝通的標準化方式

```
程式 A ← API → 程式 B

特點：
- 程式對程式通訊
- 結構化數據交換
- 基於協定（HTTP、TCP 等）
```

### CLI (Command Line Interface)
**命令列介面** - 人與程式溝通的方式

```
人 ← CLI → 程式

特點：
- 人對程式互動
- 文字命令輸入
- 文字/表格輸出
```

---

## 📊 核心區別表

| 特性 | CLI | API |
|------|-----|-----|
| **設計對象** | 人類 | 程式 |
| **輸入方式** | 文字命令 | HTTP/函數呼叫 |
| **輸出方式** | 文字、表格、符號 | JSON、XML、二進位 |
| **執行環境** | 終端/命令列 | 程式內部 |
| **學習曲線** | 低 | 高 |
| **可讀性** | 人類友好 | 機器友好 |
| **複雜度** | 低 | 高 |
| **自動化友善** | 可以（腳本） | 天生設計 |
| **錯誤處理** | 簡單 | 複雜 |
| **速度** | 較慢（I/O） | 較快（直接） |
| **安全性** | 中等 | 可以很高 |

---

## 💡 詳細對比

### 1. 設計理念

#### CLI
```
設計目標：讓人類容易理解和使用

特徵：
✅ 命令是英文單詞
✅ 選項有簡短和完整兩種形式
✅ 幫助訊息清晰易懂
✅ 反饋訊息人類可讀
```

**例子：**
```bash
# 清晰的命令結構
git commit -m "Initial commit"
      ↑      ↑ ↑
    命令  選項  值
```

#### API
```
設計目標：讓程式容易調用和解析

特徵：
✅ 基於標準協定（HTTP）
✅ 返回結構化數據（JSON）
✅ 明確的狀態碼
✅ 程式可以自動解析
```

**例子：**
```python
response = requests.post(
    'https://api.github.com/repos',
    json={'name': 'my-repo', 'public': True}
)
# 返回：{'id': 123, 'name': 'my-repo', 'owner': {...}}
```

---

### 2. 資料流程

#### CLI 的流程

```
┌─────────────────────────────────────┐
│ 人類輸入命令到終端                   │
│ $ gh repo create my-project --public │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ CLI 工具解析命令行參數                │
│ - 識別命令：repo create              │
│ - 解析選項：--public = true          │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ CLI 工具調用 API                     │
│ POST /user/repos                     │
│ {'name': 'my-project', 'public': true}
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ GitHub 伺服器返回 JSON               │
│ {'id': 123, 'name': 'my-project', ...}
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ CLI 工具格式化輸出                    │
│ ✓ Created repository                 │
│ https://github.com/user/my-project   │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ 顯示在人類的螢幕上                    │
└──────────────────────────────────────┘
```

#### API 的流程

```
┌──────────────────────────────────────┐
│ 程式代碼調用 API                     │
│ requests.post('https://api.github...') │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ HTTP 請求發送到伺服器                │
│ POST /repos                          │
│ Authorization: Bearer token          │
│ Content-Type: application/json       │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ 伺服器處理並返回響應                  │
│ Status Code: 201                     │
│ Body: {JSON 數據}                    │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ 程式代碼接收並解析 JSON              │
│ repo_data = response.json()          │
│ repo_id = repo_data['id']            │
└──────────────┬──────────────────────┘
               ↓
┌──────────────────────────────────────┐
│ 程式內部繼續處理數據                  │
│ （可能根據返回數據做不同操作）        │
└──────────────────────────────────────┘
```

---

### 3. 實際代碼對比

#### 需求：建立 GitHub 倉庫

##### 使用 CLI

```bash
gh repo create my-project --public --source=. --push
```

**優點：**
- 一行命令
- 清晰易懂
- 自動處理認證

**缺點：**
- 依賴 `gh` 工具安裝
- 難以在程序中嵌入複雜邏輯
- 輸出格式固定

---

##### 使用 API

```python
import requests
import json

# GitHub API 認證
token = 'ghp_your_token_here'
headers = {
    'Authorization': f'Bearer {token}',
    'Accept': 'application/vnd.github+json',
    'X-GitHub-Api-Version': '2022-11-28'
}

# 準備數據
data = {
    'name': 'my-project',
    'description': 'My awesome project',
    'public': True,
    'auto_init': True
}

# 發送 API 請求
response = requests.post(
    'https://api.github.com/user/repos',
    json=data,
    headers=headers
)

# 檢查響應狀態
if response.status_code == 201:
    repo_data = response.json()
    print(f"✓ Repository created: {repo_data['html_url']}")
    print(f"  Clone URL: {repo_data['clone_url']}")

    # 可以根據返回數據進行進一步操作
    repo_id = repo_data['id']
    repo_name = repo_data['name']

    # 例如：設置分支保護
    set_branch_protection(repo_name, token)

elif response.status_code == 422:
    error = response.json()
    print(f"✗ Error: Repository already exists")

else:
    print(f"✗ Error: {response.status_code}")
    print(response.json())
```

**優點：**
- 完全可控
- 可以實現複雜邏輯
- 能處理各種錯誤情況
- 返回結構化數據

**缺點：**
- 代碼較長
- 需要手動處理認證
- 需要理解 API 文檔

---

### 4. 錯誤處理對比

#### CLI 錯誤處理

```bash
# 簡單：要麼成功，要麼顯示錯誤
$ gh repo create existing-repo
✗ Error: Repository already exists

# 程式退出，不需要手動處理
```

#### API 錯誤處理

```python
try:
    response = requests.post(url, json=data, headers=headers)

    # 需要檢查 HTTP 狀態碼
    if response.status_code == 201:
        print("成功")
    elif response.status_code == 401:
        print("認證失敗：Token 無效")
    elif response.status_code == 403:
        print("權限不足：無法建立倉庫")
    elif response.status_code == 422:
        print("驗證失敗：倉庫名稱已存在")
        # 顯示詳細的錯誤訊息
        errors = response.json()['errors']
        for error in errors:
            print(f"  - {error['message']}")
    else:
        print(f"未知錯誤：{response.status_code}")

except requests.ConnectionError:
    print("網路連線錯誤")
except requests.Timeout:
    print("請求超時")
except Exception as e:
    print(f"未預期的錯誤：{e}")
```

---

## 🎯 使用場景

### 何時使用 CLI

✅ **人類手動操作**
```bash
# 開發者日常命令
git clone ...
gh pr create ...
npm install
```

✅ **簡單的自動化腳本**
```bash
#!/bin/bash
# 備份腳本
for file in *.txt; do
    cp "$file" "backup_$file"
done
```

✅ **一次性任務**
```bash
# 快速建立倉庫
gh repo create my-project --public
```

✅ **學習和測試**
```bash
# 快速原型開發
gh api repos/{owner}/{repo}
```

---

### 何時使用 API

✅ **Web 應用後端**
```python
# Flask 應用中
@app.route('/sync-github')
def sync_github():
    repos = requests.get(
        'https://api.github.com/user/repos',
        headers={'Authorization': f'Bearer {token}'}
    ).json()
    return {'repos': repos}
```

✅ **複雜的業務邏輯**
```python
# 根據 API 響應進行複雜操作
for repo in user_repos:
    if repo['open_issues'] > 10:
        # 自動建立 Issue
        create_issue(repo['name'], "Too many open issues")
```

✅ **大規模自動化**
```python
# 批量管理倉庫
for org in organizations:
    repos = get_org_repos(org)
    for repo in repos:
        if needs_update(repo):
            update_repo_settings(repo)
```

✅ **即時數據處理**
```python
# Webhook 處理
@app.route('/webhook', methods=['POST'])
def handle_webhook():
    data = request.json
    if data['action'] == 'opened':
        # 即時處理拉取請求開啟事件
        handle_pr_opened(data['pull_request'])
```

✅ **第三方應用集成**
```python
# GitHub Desktop、GitKraken 等應用內部
# 都使用 API 而不是 CLI
```

---

## 🔄 CLI 與 API 的關係

### CLI 建立在 API 之上

```
GitHub 服務
    ↓
┌─────────────────────────────┐
│   GitHub REST API           │
│   (基礎層)                  │
│   - POST /repos             │
│   - GET /user/repos         │
│   - PATCH /repos/{repo}     │
└──────────┬──────────────────┘
           ↓
┌─────────────────────────────┐
│   GitHub CLI (gh)           │
│   (上層工具)                │
│   - gh repo create          │
│   - gh repo list            │
│   - gh repo edit            │
└──────────┬──────────────────┘
           ↓
┌─────────────────────────────┐
│   人類使用                  │
│   $ gh repo create ...      │
└─────────────────────────────┘
```

### 當你運行 CLI 時

```bash
$ gh repo create my-project --public

實際上 gh 內部在做：

1. 解析你的命令
2. 構造 API 請求
3. 調用 GitHub REST API
4. 得到 JSON 響應
5. 格式化輸出
6. 顯示給你看
```

### 為什麼要同時有兩者？

| CLI | API |
|-----|-----|
| 給人類用 | 給程式用 |
| 快速簡單 | 強大靈活 |
| 開發效率高 | 自動化友善 |

**都是必要的！** 就像：
- 餐廳有菜單（供人查看）
- 菜單的背後有具體的食譜（供廚師使用）

---

## 🚀 實際例子：GitHub 日誌謎團專案

### 場景：建立倉庫並推送代碼

#### 我選擇了 CLI（為什麼？）

```bash
gh repo create log-puzzle-solver --public --source=. --remote=origin --push
```

**原因分析：**

| 考慮因素 | CLI | API |
|--------|-----|-----|
| 任務複雜度 | 簡單 | 過度設計 |
| 代碼行數 | 1 行 | 30+ 行 |
| 認證方式 | 自動 | 手動配置 |
| 執行速度 | 快 | 稍慢 |
| 可靠性 | 高 | 需要錯誤處理 |
| 實現時間 | 1 秒 | 2 分鐘 |

**結論：** 對於這個簡單任務，CLI 是最優選擇！

---

#### 如果用 API 會怎樣？

```python
import requests
import subprocess

# 更複雜，但更靈活
token = os.getenv('GITHUB_TOKEN')

# 1. 建立倉庫
response = requests.post(
    'https://api.github.com/user/repos',
    json={'name': 'log-puzzle-solver', 'public': True},
    headers={'Authorization': f'Bearer {token}'}
)
if response.status_code != 201:
    raise Exception(f"Failed: {response.json()}")

repo_data = response.json()

# 2. 設定遠端並推送
origin_url = repo_data['clone_url']
subprocess.run(['git', 'remote', 'add', 'origin', origin_url])
subprocess.run(['git', 'push', '-u', 'origin', 'master'])

# 3. 可以進一步進行 API 操作
# - 設置分支保護
# - 添加 Collaborators
# - 建立 Issues
# - 設置 Webhooks
# ...等等
```

**如果需要這些額外功能，API 更合適！**

---

## 📚 GitHub 的其他使用方式

```
GitHub 功能
    ↓
├─ Web 界面（給人用）
│  └─ 基於 API
│
├─ CLI (gh)（給人和腳本用）
│  └─ 基於 API
│
├─ REST API（給程式用）
│  └─ 直接呼叫
│
├─ GraphQL API（給程式用）
│  └─ 更強大的查詢
│
└─ Git 命令（給人和程式用）
   └─ 直接操作倉庫
```

---

## ⚖️ 決策樹

```
我要做什麼？
    ↓
┌─────────────────────┐
│ 是否需要程式邏輯？   │
└──┬─────────────────┘
   ├─ 不需要 → 使用 CLI
   │  (人工操作、簡單腳本)
   │
   └─ 需要 → 是否複雜？
      ├─ 不複雜 → 使用 CLI + 簡單腳本
      │  (重定向輸出、條件判斷)
      │
      └─ 複雜 → 使用 API
         (複雜邏輯、大規模自動化)
```

---

## 🎓 總結表

| 問題 | CLI | API |
|------|-----|-----|
| **人類友好嗎？** | ✅ 是 | ❌ 否 |
| **程式友好嗎？** | ⚠️ 可以 | ✅ 是 |
| **學習容易嗎？** | ✅ 是 | ⚠️ 中等 |
| **自動化友善嗎？** | ✅ 是 | ✅✅ 是 |
| **控制靈活嗎？** | ⚠️ 中等 | ✅✅ 是 |
| **速度快嗎？** | ✅ 是 | ⚠️ 中等 |
| **安全性高嗎？** | ⚠️ 中等 | ✅ 是 |

---

## 💻 代碼片段速查

### 用 CLI

```bash
# 創建倉庫
gh repo create my-repo --public

# 列出倉庫
gh repo list

# 建立拉取請求
gh pr create --title "New feature"

# 建立 Issue
gh issue create --title "Bug report"
```

### 用 API

```python
import requests

token = 'your_token'
headers = {'Authorization': f'Bearer {token}'}

# 創建倉庫
requests.post(
    'https://api.github.com/user/repos',
    json={'name': 'my-repo', 'public': True},
    headers=headers
)

# 列出倉庫
repos = requests.get(
    'https://api.github.com/user/repos',
    headers=headers
).json()

# 建立拉取請求
requests.post(
    'https://api.github.com/repos/owner/repo/pulls',
    json={'title': 'New feature', 'head': 'branch', 'base': 'main'},
    headers=headers
)

# 建立 Issue
requests.post(
    'https://api.github.com/repos/owner/repo/issues',
    json={'title': 'Bug report'},
    headers=headers
)
```

---

## 🔗 參考資源

- [GitHub CLI 官網](https://cli.github.com/)
- [GitHub REST API 文檔](https://docs.github.com/rest)
- [GitHub GraphQL API 文檔](https://docs.github.com/graphql)
- [CLI 設計最佳實踐](https://clig.dev/)

---

## 🎯 核心要點回顧

1. **CLI 是給人用的** - 文字命令，人類可讀
2. **API 是給程式用的** - 結構化數據，機器可讀
3. **CLI 通常基於 API** - 上層工具呼叫底層介面
4. **選擇取決於場景** - 簡單用 CLI，複雜用 API
5. **都能自動化** - 但 API 天生更適合
6. **都很重要** - 不是要選其一，而是各有用途

---

**記住：最好的工具就是最適合當前任務的工具！** 🎯
