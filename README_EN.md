<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License">
  <img src="https://img.shields.io/badge/Zero%20Dependencies-✓-brightgreen?style=for-the-badge" alt="Zero Dependencies">
</p>

<h1 align="center">🧙 FuzzyWiz</h1>

<p align="center">
  <strong>Lightweight Terminal Fuzzy Finder</strong><br>
  <sub>Zero External Dependencies · Pure Python · Ready to Use</sub>
</p>

<p align="center">
  <a href="README_EN.md">English</a> · 
  <a href="README.md">简体中文</a> · 
  <a href="README_TW.md">繁體中文</a>
</p>

---

## 🎉 Introduction

**FuzzyWiz** is a lightweight terminal fuzzy finder implemented in pure Python with **zero external dependencies**, allowing you to quickly search for files, command history, Git branches, and more from your terminal.

### 💡 Why FuzzyWiz?

- 🚀 **Zero Dependencies** - Pure Python standard library implementation, no extra dependencies needed
- ⚡ **High Performance** - Optimized fuzzy matching algorithm supporting large datasets
- 🔍 **Multi-Mode Search** - Supports files, directories, history, Git, processes, environment variables, etc.
- 🎨 **Highlighting** - Matched characters are automatically highlighted
- 🔌 **Easy Integration** - Can be used as a Python library or CLI tool

### 🌟 Inspiration

Inspired by [fzf](https://github.com/junegunn/fzf), but FuzzyWiz focuses on:
- Pure Python implementation for easy integration into Python projects
- Zero external dependencies for instant installation
- Extensible scoring algorithms

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **Smart Fuzzy Matching** | Supports prefix, exact, and fuzzy matching modes |
| 📊 **Multiple Scoring Algorithms** | Built-in DefaultScorer, PrefixScorer, ExactScorer, SmartScorer |
| 📁 **File Search** | Quick search for files and directories with extension filtering |
| 📜 **History Search** | Search Bash/Zsh/Fish command history |
| 🌿 **Git Integration** | Search Git branches and commits |
| ⚙️ **Process Search** | Search running processes |
| 🌐 **Environment Variables** | Search system environment variables |
| 🎨 **Highlighted Output** | Matched characters automatically highlighted |
| 📦 **Zero Dependencies** | Uses only Python standard library |

---

## 🚀 Quick Start

### 📋 Requirements

- Python 3.8+
- No additional dependencies required

### 📥 Installation

```bash
# Install from PyPI (recommended)
pip install fuzzywiz

# Or install from source
git clone https://github.com/gitstq/FuzzyWiz.git
cd FuzzyWiz
pip install -e .
```

### 🎮 Basic Usage

#### Command Line

```bash
# Search files in current directory
fuzzywiz "main"

# Search command history
fuzzywiz --mode history "git"

# Search Git branches
fuzzywiz --mode git-branches "dev"

# Search environment variables
fuzzywiz --mode env "PATH"

# Search Python files in specified directory
fuzzywiz "test" --path ./src --extension .py

# Read candidates from file
fuzzywiz -f items.txt "query"
```

#### Python Library

```python
from fuzzywiz import FuzzyMatcher, FuzzyFinder

# Basic fuzzy matching
matcher = FuzzyMatcher()
results = matcher.match("abc", ["abc", "a-b-c", "xyz", "abcdef"])

for r in results:
    print(f"{r.item}: {r.score:.1f}")
# Output:
# abc: 100.0
# abcdef: 85.0
# a-b-c: 70.0

# Use advanced finder
finder = FuzzyFinder()

# Search files
files = finder.search_files("test", path=".", extension=".py")

# Search Git branches
branches = finder.search_git_branches("feature")

# Quick search function
from fuzzywiz import quick_search
results = quick_search("app", ["apple", "banana", "application"], limit=5)
```

---

## 📖 Detailed Guide

### Scoring Algorithms

FuzzyWiz provides multiple scoring algorithms:

```python
from fuzzywiz import DefaultScorer, PrefixScorer, ExactScorer, SmartScorer
from fuzzywiz import FuzzyMatcher

# Default scorer - balances coverage and position
matcher = FuzzyMatcher(scorer=DefaultScorer())

# Prefix scorer - prioritizes prefix matches
matcher = FuzzyMatcher(scorer=PrefixScorer())

# Exact scorer - only matches exact and substring
matcher = FuzzyMatcher(scorer=ExactScorer())

# Smart scorer - automatically adjusts by match type
matcher = FuzzyMatcher(scorer=SmartScorer())
```

### Custom Search Sources

```python
from fuzzywiz import FuzzyFinder, SearchSource

finder = FuzzyFinder()

# Register custom search source
source = SearchSource(
    name="todos",
    fetcher=lambda: ["buy milk", "write code", "sleep"],
    formatter=lambda x: f"☐ {x}",
)
finder.register_source(source)

# Search using custom source
results = finder.search_custom("code", "todos")
```

### CLI Arguments

| Argument | Description | Default |
|----------|-------------|---------|
| `query` | Search query string | - |
| `-m, --mode` | Search mode | `files` |
| `-p, --path` | Search path | `.` |
| `-l, --limit` | Result limit | `20` |
| `-s, --min-score` | Minimum score threshold | `10.0` |
| `-c, --case-sensitive` | Case sensitive matching | `False` |
| `-n, --no-color` | Disable colored output | `False` |
| `-f, --file` | Read candidates from file | - |
| `-e, --extension` | File extension filter | - |
| `--hidden` | Include hidden files | `False` |

---

## 💡 Design Philosophy

### Technology Choices

- **Pure Python** - Easy integration, no compilation needed
- **Zero Dependencies** - Reduced installation complexity, better compatibility
- **Type Annotations** - Complete type hints for IDE autocomplete
- **Modular Design** - Separated core matching, finder, and scorers

### Roadmap

- [ ] Interactive TUI interface
- [ ] More search modes (JSON, YAML, databases)
- [ ] Plugin system
- [ ] Performance optimization (multithreading, caching)
- [ ] More highlight themes

---

## 📦 Build & Deploy

### Build for Release

```bash
# Install build tools
pip install build twine

# Build
python -m build

# Upload to PyPI
twine upload dist/*
```

### Local Development

```bash
# Clone repository
git clone https://github.com/gitstq/FuzzyWiz.git
cd FuzzyWiz

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or venv\Scripts\activate  # Windows

# Install dev dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/ -v

# Format code
black fuzzywiz/
ruff check fuzzywiz/
```

---

## 🤝 Contributing

Issues and Pull Requests are welcome!

### Commit Convention

Please follow [Conventional Commits](https://www.conventionalcommits.org/):

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tool related

---

## 📄 License

This project is licensed under the [MIT](LICENSE) License.

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
