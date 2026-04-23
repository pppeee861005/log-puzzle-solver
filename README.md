# 🧩 日誌謎團 - Log Puzzle Solver

一個**正則表達式 + 網路 + 圖像處理**的綜合練習專案。從 Apache 日誌檔案中提取隱藏的謎題圖片網址，下載拼圖碎片，自動拼接成完整圖像。

![Python](https://img.shields.io/badge/Python-3.7+-blue)
![License](https://img.shields.io/badge/License-MIT-green)

---

## 📚 專案簡介

### 問題陳述
給定一份 Apache HTTP 伺服器日誌，其中包含神秘的拼圖圖片請求。你的任務是：

1. **解析日誌** - 使用正則表達式提取圖片網址
2. **下載圖片** - 透過 HTTP 請求獲取所有拼圖碎片
3. **拼接圖片** - 將碎片自動組合成完整圖像
4. **生成網頁** - 建立 HTML 頁面展示謎底

### 學習目標

✅ **正則表達式** - 掌握複雜文本解析
✅ **網路編程** - 理解 HTTP 請求和錯誤處理
✅ **圖像處理** - 使用 PIL 進行圖片操作
✅ **命令列工具** - 學習引數解析和程式界面設計
✅ **軟體工程** - 體驗完整的開發流程

---

## 🚀 快速開始

### 安裝依賴

```bash
pip install Pillow
```

### 基本用法

#### 1️⃣ 只檢查日誌（不下載）
```bash
python puzzle_improved.py project_puzzels/project_puzzels/animal_code.google.com
```

輸出謎題圖片的 URL 清單：
```
📖 正在解析日誌檔案：project_puzzels/project_puzzels/animal_code.google.com
✓ 找到 20 張謎圖

📋 謎圖 URL 清單（按順序）：

  1. http://code.google.com/puzzle/img0.jpg
  2. http://code.google.com/puzzle/img1.jpg
  ...
```

#### 2️⃣ 下載並拼接
```bash
python puzzle_improved.py --todir animal_output/ \
  project_puzzels/project_puzzels/animal_code.google.com
```

執行過程：
```
📖 正在解析日誌檔案：...
✓ 找到 20 張謎圖

📥 正在下載圖片到 animal_output/...
✓ 已下載 [1/20] http://code.google.com/puzzle/img0.jpg
✓ 已下載 [2/20] http://code.google.com/puzzle/img1.jpg
...

🧩 正在拼接圖片...
  水平拼接：280 × 535
✓ 已生成 animal_output/index.html
```

#### 3️⃣ 查看結果
在瀏覽器中開啟 `animal_output/index.html` 看到完整的謎團圖像。

---

## 📁 專案結構

```
解迷/
├── puzzle_improved.py              # 主程式（已改進版本）
├── README.md                       # 本文件
├── 练习的目的和工作流程.md          # 詳細文檔
├── .gitignore                      # Git 忽略文件
└── project_puzzels/
    └── project_puzzels/
        ├── animal_code.google.com  # 日誌檔案（動物謎團）
        ├── place_code.google.com   # 日誌檔案（地點謎團）
        ├── puzzle.py               # 原始版本
        └── ReadMe_puzzels.pdf      # 官方說明
```

---

## 🔍 工作流程

### 第一步：解析日誌
正則表達式從日誌中提取謎題圖片的 URL：

```python
# 日誌內容示例
203.0.113.1 - - [01/Jan/2025:10:00:00] "GET /puzzle/img0.jpg HTTP/1.1" 200

# 提取規則
GET\s+(\S*/puzzle/\S+?\.jpg)\s+HTTP

# 結果
http://code.google.com/puzzle/img0.jpg
```

### 第二步：下載圖片
使用 `urllib.request` 以 User-Agent 標識下載所有圖片：

```
animal_output/
├── img0.jpg (14×535)
├── img1.jpg (14×535)
├── img2.jpg (14×535)
└── ...
```

### 第三步：自動拼接 ✨
根據圖片尺寸自動判斷拼接方向：

```
水平拼接（寬 << 高）：
20 張細長圖片橫排
結果：280×535 像素的完整圖像

垂直拼接（寬 >= 高）：
多張圖片豎排
結果：寬 × (高×數量) 的完整圖像
```

### 第四步：生成網頁
建立 HTML 頁面展示拼接後的完整圖像：

```html
<!DOCTYPE html>
<html>
<head>
  <title>謎團拼圖</title>
</head>
<body>
  <img src="puzzle_complete.jpg">
</body>
</html>
```

---

## 💡 核心知識點

| 技能 | 相關程式碼 |
|------|-----------|
| **正則表達式** | `re.findall(r'GET\s+(\S*/puzzle/\S+?\.jpg)\s+HTTP', text)` |
| **檔案讀寫** | `open(filename, 'r', encoding='utf-8')` |
| **網路請求** | `urllib.request.urlopen(req, timeout=10)` |
| **圖像拼接** | `Image.paste()` / 水平或垂直合併 |
| **命令列引數** | `sys.argv` 解析 `--todir` 選項 |
| **排序演算法** | 自訂 `sort_key()` 函數進行排序 |
| **異常處理** | Try-except 捕捉 HTTPError、URLError |

---

## 🔧 程式架構

### 主要函數

#### `get_urls(filename: str) -> List[str]`
解析日誌檔案並回傳排序後的完整 URL 清單。

**輸入：** Apache 日誌檔路徑
**輸出：** 已排序的 URL 清單
**邏輯：**
- 從檔名提取網域
- 正則表達式提取路徑
- 組合完整 URL
- 按規則排序

#### `download_pics(pic_urls: List[str], dest_dir: str) -> None`
下載圖片並生成拼接後的拼圖 HTML 頁面。

**輸入：** URL 清單 + 輸出資料夾
**輸出：** 圖片檔案 + HTML 頁面
**流程：**
- 建立輸出資料夾
- 逐個下載圖片（帶錯誤處理）
- 呼叫 `stitch_puzzle()` 拼接
- 生成 `index.html`

#### `stitch_puzzle(dest_dir: str, num_images: int) -> str`
拼接圖片碎片成完整拼圖。

**輸入：** 圖片資料夾 + 圖片數量
**輸出：** 完整拼圖檔名（`puzzle_complete.jpg`）
**特點：**
- 自動判斷拼接方向（水平 or 垂直）
- 支援任意數量的圖片

---

## 📊 範例輸出

### Animal 謎團
```bash
$ python puzzle_improved.py --todir animal_output/ \
    project_puzzels/project_puzzels/animal_code.google.com
```

**結果：** 320×535 像素的動物圖像
**檔案：** `animal_output/puzzle_complete.jpg`

### Place 謎團
```bash
$ python puzzle_improved.py --todir place_output/ \
    project_puzzels/project_puzzels/place_code.google.com
```

**結果：** 地點景觀圖像
**檔案：** `place_output/puzzle_complete.jpg`

---

## 🎓 進階練習

想要深化學習？試試這些挑戰：

1. **添加進度條**
   - 使用 `tqdm` 庫顯示下載進度

2. **並行下載**
   - 使用 `threading` 或 `asyncio` 加速

3. **詳細日誌**
   - 將執行過程記錄到檔案

4. **圖像驗證**
   - 檢查拼接後是否有空白區域

5. **多格式支援**
   - 擴展至 PNG、GIF 等格式

6. **動態縮放**
   - 根據螢幕尺寸調整顯示大小

7. **Web 界面**
   - 使用 Flask 建立互動式網頁

---

## 🐛 故障排除

### 問題：找不到日誌檔案
```
錯誤：找不到日誌檔案 animal_code.google.com
```

**解決方案：** 提供完整路徑
```bash
python puzzle_improved.py --todir output/ \
  project_puzzels/project_puzzels/animal_code.google.com
```

### 問題：下載失敗
```
✗ HTTP 錯誤 [0] http://... - 403
```

**解決方案：**
- 檢查網路連線
- 某些伺服器可能拒絕自動下載
- 嘗試添加 User-Agent

### 問題：PIL 未安裝
```
ModuleNotFoundError: No module named 'PIL'
```

**解決方案：**
```bash
pip install Pillow
```

---

## 📝 改進記錄

### 版本 1.0（原始版本）
- ✅ 解析日誌
- ✅ 下載圖片
- ❌ 只竪直排列圖片
- ❌ 無法清楚看到謎底

### 版本 2.0（改進版本）✨
- ✅ 解析日誌
- ✅ 下載圖片
- ✅ **自動拼接圖片**
- ✅ **自動判斷拼接方向**
- ✅ 完美展示謎底

---

## 📖 詳細文檔

完整的教學文檔請見：[`练习的目的和工作流程.md`](./练习的目的和工作流程.md)

內容包括：
- 詳細的工作流程說明
- 正則表達式解析
- 排序邏輯詳解
- 技術細節深入討論

---

## 📜 授權

本專案採用 MIT License，自由使用、修改和分發。

詳見 [LICENSE](LICENSE) 檔案。

---

## 🤝 如何貢獻

歡迎提交 Issues 和 Pull Requests！

### 貢獻方式
1. Fork 本專案
2. 建立特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

### 改進建議
- 添加新功能
- 修復 Bug
- 改進文檔
- 優化效能
- 增加測試

---

## 📚 參考資源

- [Python 正則表達式文檔](https://docs.python.org/zh-tw/3/library/re.html)
- [urllib 教學](https://docs.python.org/zh-tw/3/library/urllib.request.html)
- [Pillow 圖像處理](https://python-pillow.org/)
- [Apache 日誌格式](https://httpd.apache.org/docs/2.4/logs.html)

---

## ❓ 常見問題

**Q: 這個練習難度如何？**
A: 適合有基礎 Python 知識的學習者。涵蓋中級概念。

**Q: 需要多長時間完成？**
A: 2-4 小時（根據經驗程度）

**Q: 可以用於教學嗎？**
A: 完全可以！歡迎老師和教練使用。

**Q: 有解答嗎？**
A: 本倉庫就是完整的解答和改進版本。

---

## 👨‍💻 作者

Created as a comprehensive Python learning exercise.

---

## 🌟 如果有幫助，請給個 Star！

```
   ⭐ Star this repository if you find it helpful!
```

讓更多人學習程式設計！

---

**最後更新：** 2025 年 4 月
