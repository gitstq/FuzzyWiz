#!/usr/bin/env python3
"""
High-level fuzzy finder with multiple search modes.
Supports file search, command history, git branches, and more.
"""

import os
import subprocess
from pathlib import Path
from typing import List, Optional, Callable, Dict, Any, Union, Iterator
from dataclasses import dataclass
from enum import Enum

from .core import FuzzyMatcher, FuzzyResult, DefaultScorer


class SearchMode(Enum):
    """Available search modes."""
    FILES = "files"
    DIRS = "dirs"
    HISTORY = "history"
    GIT_BRANCHES = "git_branches"
    GIT_COMMITS = "git_commits"
    PROCESSES = "processes"
    ENV_VARS = "env_vars"
    CUSTOM = "custom"


@dataclass
class SearchSource:
    """Configuration for a search source."""
    name: str
    fetcher: Callable[[], List[str]]
    formatter: Optional[Callable[[str], str]] = None
    preview: Optional[Callable[[str], str]] = None


class FuzzyFinder:
    """
    High-level fuzzy finder with multiple search modes.
    
    Provides a unified interface for fuzzy searching across different
    data sources like files, command history, git branches, etc.
    
    Example:
        >>> finder = FuzzyFinder()
        >>> results = finder.search("main", mode=SearchMode.GIT_BRANCHES)
        >>> for r in results[:5]:
        ...     print(r.item)
        main
        main-feature
        hotfix-main
    """
    
    def __init__(
        self,
        case_sensitive: bool = False,
        min_score: float = 10.0,
        max_results: int = 100,
    ):
        """
        Initialize fuzzy finder.
        
        Args:
            case_sensitive: Whether to match case-sensitively
            min_score: Minimum score threshold for results
            max_results: Maximum number of results to return
        """
        self.matcher = FuzzyMatcher(
            case_sensitive=case_sensitive,
            min_score=min_score,
        )
        self.max_results = max_results
        self._custom_sources: Dict[str, SearchSource] = {}
    
    def search(
        self,
        query: str,
        mode: SearchMode = SearchMode.FILES,
        path: Optional[str] = None,
        limit: Optional[int] = None,
    ) -> List[FuzzyResult]:
        """
        Perform fuzzy search in specified mode.
        
        Args:
            query: Search query string
            mode: Search mode to use
            path: Base path for file/dir searches
            limit: Maximum number of results
            
        Returns:
            List of FuzzyResult sorted by score
        """
        candidates = self._fetch_candidates(mode, path)
        return self.matcher.match(query, candidates, limit or self.max_results)
    
    def search_files(
        self,
        query: str,
        path: str = ".",
        extension: Optional[str] = None,
        hidden: bool = False,
    ) -> List[FuzzyResult]:
        """
        Search for files by name.
        
        Args:
            query: Search query string
            path: Directory to search
            extension: Filter by file extension
            hidden: Include hidden files
            
        Returns:
            List of matching files
        """
        candidates = self._list_files(path, extension, hidden)
        return self.matcher.match(query, candidates, self.max_results)
    
    def search_dirs(
        self,
        query: str,
        path: str = ".",
        hidden: bool = False,
    ) -> List[FuzzyResult]:
        """
        Search for directories by name.
        
        Args:
            query: Search query string
            path: Directory to search
            hidden: Include hidden directories
            
        Returns:
            List of matching directories
        """
        candidates = self._list_dirs(path, hidden)
        return self.matcher.match(query, candidates, self.max_results)
    
    def search_history(
        self,
        query: str,
        shell: str = "bash",
        limit: int = 50,
    ) -> List[FuzzyResult]:
        """
        Search command history.
        
        Args:
            query: Search query string
            shell: Shell type (bash, zsh, fish)
            limit: Maximum number of history entries
            
        Returns:
            List of matching commands
        """
        candidates = self._get_history(shell, limit)
        # Remove duplicates while preserving order
        seen = set()
        unique = []
        for cmd in candidates:
            if cmd not in seen:
                seen.add(cmd)
                unique.append(cmd)
        
        return self.matcher.match(query, unique, self.max_results)
    
    def search_git_branches(
        self,
        query: str,
        include_remote: bool = True,
    ) -> List[FuzzyResult]:
        """
        Search git branches.
        
        Args:
            query: Search query string
            include_remote: Include remote branches
            
        Returns:
            List of matching branches
        """
        candidates = self._get_git_branches(include_remote)
        return self.matcher.match(query, candidates, self.max_results)
    
    def search_git_commits(
        self,
        query: str,
        limit: int = 100,
    ) -> List[FuzzyResult]:
        """
        Search git commit messages.
        
        Args:
            query: Search query string
            limit: Maximum number of commits to search
            
        Returns:
            List of matching commits
        """
        candidates = self._get_git_commits(limit)
        return self.matcher.match(query, candidates, self.max_results)
    
    def search_processes(
        self,
        query: str,
    ) -> List[FuzzyResult]:
        """
        Search running processes.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching processes
        """
        candidates = self._get_processes()
        return self.matcher.match(query, candidates, self.max_results)
    
    def search_env_vars(
        self,
        query: str,
    ) -> List[FuzzyResult]:
        """
        Search environment variables.
        
        Args:
            query: Search query string
            
        Returns:
            List of matching environment variables
        """
        candidates = [f"{k}={v}" for k, v in os.environ.items()]
        return self.matcher.match(query, candidates, self.max_results)
    
    def register_source(self, source: SearchSource) -> None:
        """
        Register a custom search source.
        
        Args:
            source: SearchSource configuration
        """
        self._custom_sources[source.name] = source
    
    def search_custom(
        self,
        query: str,
        source_name: str,
    ) -> List[FuzzyResult]:
        """
        Search using a custom source.
        
        Args:
            query: Search query string
            source_name: Name of registered source
            
        Returns:
            List of matching results
        """
        source = self._custom_sources.get(source_name)
        if not source:
            raise ValueError(f"Unknown source: {source_name}")
        
        candidates = source.fetcher()
        results = self.matcher.match(query, candidates, self.max_results)
        
        if source.formatter:
            for r in results:
                r.highlighted = source.formatter(r.item)
        
        return results
    
    def _fetch_candidates(
        self,
        mode: SearchMode,
        path: Optional[str] = None,
    ) -> List[str]:
        """Fetch candidates for the specified mode."""
        fetchers = {
            SearchMode.FILES: lambda: self._list_files(path or "."),
            SearchMode.DIRS: lambda: self._list_dirs(path or "."),
            SearchMode.HISTORY: lambda: self._get_history("bash", 1000),
            SearchMode.GIT_BRANCHES: lambda: self._get_git_branches(),
            SearchMode.GIT_COMMITS: lambda: self._get_git_commits(),
            SearchMode.PROCESSES: lambda: self._get_processes(),
            SearchMode.ENV_VARS: lambda: [f"{k}={v}" for k, v in os.environ.items()],
        }
        
        fetcher = fetchers.get(mode)
        if fetcher:
            return fetcher()
        
        return []
    
    def _list_files(
        self,
        path: str,
        extension: Optional[str] = None,
        hidden: bool = False,
    ) -> List[str]:
        """List files in directory."""
        files = []
        base = Path(path)
        
        try:
            for item in base.rglob("*"):
                if item.is_file():
                    # Skip hidden files unless requested
                    if not hidden and any(part.startswith(".") for part in item.parts):
                        continue
                    
                    # Filter by extension
                    if extension and item.suffix != extension:
                        continue
                    
                    files.append(str(item.relative_to(base)))
        except (PermissionError, OSError):
            pass
        
        return files
    
    def _list_dirs(
        self,
        path: str,
        hidden: bool = False,
    ) -> List[str]:
        """List directories."""
        dirs = []
        base = Path(path)
        
        try:
            for item in base.rglob("*"):
                if item.is_dir():
                    if not hidden and any(part.startswith(".") for part in item.parts):
                        continue
                    
                    dirs.append(str(item.relative_to(base)))
        except (PermissionError, OSError):
            pass
        
        return dirs
    
    def _get_history(
        self,
        shell: str,
        limit: int,
    ) -> List[str]:
        """Get command history for specified shell."""
        history_files = {
            "bash": "~/.bash_history",
            "zsh": "~/.zsh_history",
            "fish": "~/.local/share/fish/fish_history",
        }
        
        history_file = history_files.get(shell, history_files["bash"])
        history_path = Path(history_file).expanduser()
        
        if not history_path.exists():
            return []
        
        try:
            with open(history_path, "r", errors="ignore") as f:
                lines = f.readlines()[-limit:]
                # Clean up history entries
                commands = []
                for line in lines:
                    line = line.strip()
                    # Handle zsh extended history format
                    if line.startswith(": "):
                        parts = line.split(";", 1)
                        if len(parts) > 1:
                            line = parts[1]
                    if line:
                        commands.append(line)
                return commands
        except (IOError, OSError):
            return []
    
    def _get_git_branches(
        self,
        include_remote: bool = True,
    ) -> List[str]:
        """Get git branches."""
        try:
            cmd = ["git", "branch", "--list"]
            if include_remote:
                cmd.append("--all")
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=5,
            )
            
            if result.returncode != 0:
                return []
            
            branches = []
            for line in result.stdout.splitlines():
                # Remove leading markers
                branch = line.lstrip("* ").strip()
                if branch and not branch.startswith("remotes/origin/HEAD"):
                    branches.append(branch)
            
            return branches
        except (subprocess.SubprocessError, FileNotFoundError):
            return []
    
    def _get_git_commits(
        self,
        limit: int = 100,
    ) -> List[str]:
        """Get recent git commits."""
        try:
            result = subprocess.run(
                ["git", "log", f"-{limit}", "--oneline", "--no-decorate"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            
            if result.returncode != 0:
                return []
            
            return [
                line.strip()
                for line in result.stdout.splitlines()
                if line.strip()
            ]
        except (subprocess.SubprocessError, FileNotFoundError):
            return []
    
    def _get_processes(self) -> List[str]:
        """Get running processes."""
        try:
            result = subprocess.run(
                ["ps", "aux"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            
            if result.returncode != 0:
                return []
            
            return [
                line.strip()
                for line in result.stdout.splitlines()[1:]  # Skip header
                if line.strip()
            ]
        except (subprocess.SubprocessError, FileNotFoundError):
            return []


def quick_search(
    query: str,
    candidates: List[str],
    limit: int = 10,
) -> List[str]:
    """
    Quick fuzzy search helper function.
    
    Args:
        query: Search query string
        candidates: List of strings to search
        limit: Maximum number of results
        
    Returns:
        List of matched strings
    """
    finder = FuzzyFinder()
    results = finder.matcher.match(query, candidates, limit)
    return [r.item for r in results]
