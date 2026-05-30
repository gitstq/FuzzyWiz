<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<h1 align="center">🧙 FuzzyWiz</h1>

<p align="center">
  <strong>輕量級終端模糊搜尋工具</strong><br>
  <sub>零外部依賴 · 純 Python 實現 · 開箱即用</sub>
</p>

<p align="center">
  <a href="README_EN.md">English</a> · 
  <a href="README.md">简体中文</a> · 
  <a href="README_TW.md">繁體中文</a>
</p>

---

## 🎉 專案介紹

**FuzzyWiz** 是一款輕量級的終端模糊搜尋工具，採用純 Python 實現，**零外部依賴**，讓你在終端中快速查找檔案、命令歷史、Git 分支等內容。

### 💡 為什麼選擇 FuzzyWiz？

- 🚀 **零依賴** - 純 Python 標準庫實現，無需安裝額外依賴
- ⚡ **高效能** - 優化的模糊匹配演算法，支援大規模資料集
- 🔍 **多模式搜尋** - 支援檔案、目錄、歷史、Git、程序、環境變數等
- 🎨 **高亮顯示** - 匹配字元自動高亮，一目瞭然
- 🔌 **易於整合** - 可作為 Python 函式庫使用，也可作為 CLI 工具

### 🌟 靈感來源

受 [fzf](https://github.com/junegunn/fzf) 啟發，但 FuzzyWiz 專注於：
- 純 Python 實現，便於整合到 Python 專案
- 零外部依賴，安裝即用
- 可擴展的評分演算法

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智慧模糊匹配** | 支援前綴匹配、精確匹配、模糊匹配三種模式 |
| 📊 **多種評分演算法** | 內建 DefaultScorer、PrefixScorer、ExactScorer、SmartScorer |
| 📁 **檔案搜尋** | 快速搜尋檔案和目錄，支援副檔名過濾 |
| 📜 **歷史搜尋** | 搜尋 Bash/Zsh/Fish 命令歷史 |
| 🌿 **Git 整合** | 搜尋 Git 分支和提交記錄 |
| ⚙️ **程序搜尋** | 搜尋執行中的程序 |
| 🌐 **環境變數** | 搜尋系統環境變數 |
| 🎨 **高亮輸出** | 匹配字元自動高亮顯示 |
| 📦 **零依賴** | 僅使用 Python 標準庫 |

---

## 🚀 快速開始

### 📋 環境要求

- Python 3.8+
- 無需額外依賴

### 📥 安裝

```bash
# 從 PyPI 安裝（推薦）
pip install fuzzywiz

# 或從原始碼安裝
git clone https://github.com/gitstq/FuzzyWiz.git
cd FuzzyWiz
pip install -e .
```

### 🎮 基本使用

#### 命令列使用

```bash
# 搜尋當前目錄下的檔案
fuzzywiz "main"

# 搜尋命令歷史
fuzzywiz --mode history "git"

# 搜尋 Git 分支
fuzzywiz --mode git-branches "dev"

# 搜尋環境變數
fuzzywiz --mode env "PATH"

# 搜尋指定目錄下的 Python 檔案
fuzzywiz "test" --path ./src --extension .py

# 從檔案讀取候選項
fuzzywiz -f items.txt "query"
```

#### Python 函式庫使用

```python
from fuzzywiz import FuzzyMatcher, FuzzyFinder

# 基本模糊匹配
matcher = FuzzyMatcher()
results = matcher.match("abc", ["abc", "a-b-c", "xyz", "abcdef"])

for r in results:
    print(f"{r.item}: {r.score:.1f}")
# 輸出:
# abc: 100.0
# abcdef: 85.0
# a-b-c: 70.0

# 使用高級搜尋器
finder = FuzzyFinder()

# 搜尋檔案
files = finder.search_files("test", path=".", extension=".py")

# 搜尋 Git 分支
branches = finder.search_git_branches("feature")

# 快速搜尋函式
from fuzzywiz import quick_search
results = quick_search("app", ["apple", "banana", "application"], limit=5)
```

---

## 📖 詳細使用指南

### 評分演算法

FuzzyWiz 提供多種評分演算法：

```python
from fuzzywiz import DefaultScorer, PrefixScorer, ExactScorer, SmartScorer
from fuzzywiz import FuzzyMatcher

# 預設評分器 - 平衡覆蓋率和位置
matcher = FuzzyMatcher(scorer=DefaultScorer())

# 前綴評分器 - 優先匹配前綴
matcher = FuzzyMatcher(scorer=PrefixScorer())

# 精確評分器 - 只匹配精確和子串
matcher = FuzzyMatcher(scorer=ExactScorer())

# 智慧評分器 - 根據匹配類型自動調整
matcher = FuzzyMatcher(scorer=SmartScorer())
```

### 自訂搜尋來源

```python
from fuzzywiz import FuzzyFinder, SearchSource

finder = FuzzyFinder()

# 註冊自訂搜尋來源
source = SearchSource(
    name="todos",
    fetcher=lambda: ["buy milk", "write code", "sleep"],
    formatter=lambda x: f"☐ {x}",
)
finder.register_source(source)

# 使用自訂來源搜尋
results = finder.search_custom("code", "todos")
```

### CLI 參數說明

| 參數 | 說明 | 預設值 |
|------|------|--------|
| `query` | 搜尋查詢字串 | - |
| `-m, --mode` | 搜尋模式 | `files` |
| `-p, --path` | 搜尋路徑 | `.` |
| `-l, --limit` | 結果數量限制 | `20` |
| `-s, --min-score` | 最低分數閾值 | `10.0` |
| `-c, --case-sensitive` | 區分大小寫 | `False` |
| `-n, --no-color` | 停用彩色輸出 | `False` |
| `-f, --file` | 從檔案讀取候選項 | - |
| `-e, --extension` | 檔案副檔名過濾 | - |
| `--hidden` | 包含隱藏檔案 | `False` |

---

## 💡 設計思路

### 技術選型

- **純 Python 實現** - 便於整合，無需編譯
- **零外部依賴** - 減少安裝複雜度，提高相容性
- **類型註解** - 完整的類型提示，支援 IDE 自動補全
- **模組化設計** - 核心匹配、搜尋器、評分器分離

### 後續迭代規劃

- [ ] 互動式 TUI 介面
- [ ] 更多搜尋模式（JSON、YAML、資料庫）
- [ ] 外掛系統
- [ ] 效能優化（多執行緒、快取）
- [ ] 更多高亮主題

---

## 📦 打包與部署

### 建構發布

```bash
# 安裝建構工具
pip install build twine

# 建構
python -m build

# 上傳到 PyPI
twine upload dist/*
```

### 本地開發

```bash
# 複製儲存庫
git clone https://github.com/gitstq/FuzzyWiz.git
cd FuzzyWiz

# 建立虛擬環境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安裝開發依賴
pip install -e ".[dev]"

# 執行測試
pytest tests/ -v

# 程式碼格式化
black fuzzywiz/
ruff check fuzzywiz/
```

---

## 🤝 貢獻指南

歡迎提交 Issue 和 Pull Request！

### 提交規範

請遵循 [Conventional Commits](https://www.conventionalcommits.org/) 規範：

- `feat:` 新功能
- `fix:` 修復 Bug
- `docs:` 文檔更新
- `refactor:` 程式碼重構
- `test:` 測試相關
- `chore:` 建構/工具相關

---

## 📄 開源協議

本專案採用 [MIT](LICENSE) 協議開源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
