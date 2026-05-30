<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<h1 align="center">🧙 FuzzyWiz</h1>

<p align="center">
  <strong>轻量级终端模糊搜索工具</strong><br>
  <sub>零外部依赖 · 纯Python实现 · 开箱即用</sub>
</p>

<p align="center">
  <a href="README_EN.md">English</a> · 
  <a href="README.md">简体中文</a> · 
  <a href="README_TW.md">繁體中文</a>
</p>

---

## 🎉 项目介绍

**FuzzyWiz** 是一款轻量级的终端模糊搜索工具，采用纯 Python 实现，**零外部依赖**，让你在终端中快速查找文件、命令历史、Git 分支等内容。

### 💡 为什么选择 FuzzyWiz？

- 🚀 **零依赖** - 纯 Python 标准库实现，无需安装额外依赖
- ⚡ **高性能** - 优化的模糊匹配算法，支持大规模数据集
- 🔍 **多模式搜索** - 支持文件、目录、历史、Git、进程、环境变量等
- 🎨 **高亮显示** - 匹配字符自动高亮，一目了然
- 🔌 **易于集成** - 可作为 Python 库使用，也可作为 CLI 工具

### 🌟 灵感来源

受 [fzf](https://github.com/junegunn/fzf) 启发，但 FuzzyWiz 专注于：
- 纯 Python 实现，便于集成到 Python 项目
- 零外部依赖，安装即用
- 可扩展的评分算法

---

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🔍 **智能模糊匹配** | 支持前缀匹配、精确匹配、模糊匹配三种模式 |
| 📊 **多种评分算法** | 内置 DefaultScorer、PrefixScorer、ExactScorer、SmartScorer |
| 📁 **文件搜索** | 快速搜索文件和目录，支持扩展名过滤 |
| 📜 **历史搜索** | 搜索 Bash/Zsh/Fish 命令历史 |
| 🌿 **Git 集成** | 搜索 Git 分支和提交记录 |
| ⚙️ **进程搜索** | 搜索运行中的进程 |
| 🌐 **环境变量** | 搜索系统环境变量 |
| 🎨 **高亮输出** | 匹配字符自动高亮显示 |
| 📦 **零依赖** | 仅使用 Python 标准库 |

---

## 🚀 快速开始

### 📋 环境要求

- Python 3.8+
- 无需额外依赖

### 📥 安装

```bash
# 从 PyPI 安装（推荐）
pip install fuzzywiz

# 或从源码安装
git clone https://github.com/gitstq/FuzzyWiz.git
cd FuzzyWiz
pip install -e .
```

### 🎮 基本使用

#### 命令行使用

```bash
# 搜索当前目录下的文件
fuzzywiz "main"

# 搜索命令历史
fuzzywiz --mode history "git"

# 搜索 Git 分支
fuzzywiz --mode git-branches "dev"

# 搜索环境变量
fuzzywiz --mode env "PATH"

# 搜索指定目录下的 Python 文件
fuzzywiz "test" --path ./src --extension .py

# 从文件读取候选项
fuzzywiz -f items.txt "query"
```

#### Python 库使用

```python
from fuzzywiz import FuzzyMatcher, FuzzyFinder

# 基本模糊匹配
matcher = FuzzyMatcher()
results = matcher.match("abc", ["abc", "a-b-c", "xyz", "abcdef"])

for r in results:
    print(f"{r.item}: {r.score:.1f}")
# 输出:
# abc: 100.0
# abcdef: 85.0
# a-b-c: 70.0

# 使用高级搜索器
finder = FuzzyFinder()

# 搜索文件
files = finder.search_files("test", path=".", extension=".py")

# 搜索 Git 分支
branches = finder.search_git_branches("feature")

# 快速搜索函数
from fuzzywiz import quick_search
results = quick_search("app", ["apple", "banana", "application"], limit=5)
```

---

## 📖 详细使用指南

### 评分算法

FuzzyWiz 提供多种评分算法：

```python
from fuzzywiz import DefaultScorer, PrefixScorer, ExactScorer, SmartScorer
from fuzzywiz import FuzzyMatcher

# 默认评分器 - 平衡覆盖率和位置
matcher = FuzzyMatcher(scorer=DefaultScorer())

# 前缀评分器 - 优先匹配前缀
matcher = FuzzyMatcher(scorer=PrefixScorer())

# 精确评分器 - 只匹配精确和子串
matcher = FuzzyMatcher(scorer=ExactScorer())

# 智能评分器 - 根据匹配类型自动调整
matcher = FuzzyMatcher(scorer=SmartScorer())
```

### 自定义搜索源

```python
from fuzzywiz import FuzzyFinder, SearchSource

finder = FuzzyFinder()

# 注册自定义搜索源
source = SearchSource(
    name="todos",
    fetcher=lambda: ["buy milk", "write code", "sleep"],
    formatter=lambda x: f"☐ {x}",
)
finder.register_source(source)

# 使用自定义源搜索
results = finder.search_custom("code", "todos")
```

### CLI 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `query` | 搜索查询字符串 | - |
| `-m, --mode` | 搜索模式 | `files` |
| `-p, --path` | 搜索路径 | `.` |
| `-l, --limit` | 结果数量限制 | `20` |
| `-s, --min-score` | 最低分数阈值 | `10.0` |
| `-c, --case-sensitive` | 区分大小写 | `False` |
| `-n, --no-color` | 禁用彩色输出 | `False` |
| `-f, --file` | 从文件读取候选项 | - |
| `-e, --extension` | 文件扩展名过滤 | - |
| `--hidden` | 包含隐藏文件 | `False` |

---

## 💡 设计思路

### 技术选型

- **纯 Python 实现** - 便于集成，无需编译
- **零外部依赖** - 减少安装复杂度，提高兼容性
- **类型注解** - 完整的类型提示，支持 IDE 自动补全
- **模块化设计** - 核心匹配、搜索器、评分器分离

### 后续迭代规划

- [ ] 交互式 TUI 界面
- [ ] 更多搜索模式（JSON、YAML、数据库）
- [ ] 插件系统
- [ ] 性能优化（多线程、缓存）
- [ ] 更多高亮主题

---

## 📦 打包与部署

### 构建发布

```bash
# 安装构建工具
pip install build twine

# 构建
python -m build

# 上传到 PyPI
twine upload dist/*
```

### 本地开发

```bash
# 克隆仓库
git clone https://github.com/gitstq/FuzzyWiz.git
cd FuzzyWiz

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v

# 代码格式化
black fuzzywiz/
ruff check fuzzywiz/
```

---

## 🤝 贡献指南

欢迎提交 Issue 和 Pull Request！

### 提交规范

请遵循 [Conventional Commits](https://www.conventionalcommits.org/) 规范：

- `feat:` 新功能
- `fix:` 修复 Bug
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具相关

---

## 📄 开源协议

本项目采用 [MIT](LICENSE) 协议开源。

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
