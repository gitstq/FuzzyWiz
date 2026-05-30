#!/usr/bin/env python3
"""
Unit tests for FuzzyWiz finder module.
"""

import pytest
import os
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock

from fuzzywiz.finder import (
    FuzzyFinder,
    SearchMode,
    SearchSource,
    quick_search,
)


class TestFuzzyFinder:
    """Tests for FuzzyFinder class."""
    
    def test_initialization(self):
        """Test finder initialization."""
        finder = FuzzyFinder(
            case_sensitive=True,
            min_score=25.0,
            max_results=50,
        )
        
        assert finder.matcher.case_sensitive is True
        assert finder.matcher.min_score == 25.0
        assert finder.max_results == 50
    
    def test_search_files(self):
        """Test file search."""
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create test files
            Path(tmpdir, "test1.py").touch()
            Path(tmpdir, "test2.py").touch()
            Path(tmpdir, "other.txt").touch()
            
            finder = FuzzyFinder()
            results = finder.search_files("test", path=tmpdir)
            
            assert len(results) >= 2
            items = [r.item for r in results]
            assert any("test1.py" in i for i in items)
            assert any("test2.py" in i for i in items)
    
    def test_search_files_with_extension(self):
        """Test file search with extension filter."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, "test.py").touch()
            Path(tmpdir, "test.txt").touch()
            
            finder = FuzzyFinder()
            results = finder.search_files("test", path=tmpdir, extension=".py")
            
            assert len(results) == 1
            assert "test.py" in results[0].item
    
    def test_search_dirs(self):
        """Test directory search."""
        with tempfile.TemporaryDirectory() as tmpdir:
            os.makedirs(Path(tmpdir, "test_dir1"))
            os.makedirs(Path(tmpdir, "test_dir2"))
            
            finder = FuzzyFinder()
            results = finder.search_dirs("test", path=tmpdir)
            
            assert len(results) >= 2
    
    def test_search_env_vars(self):
        """Test environment variable search."""
        finder = FuzzyFinder()
        results = finder.search_env_vars("PATH")
        
        assert len(results) >= 1
        assert any("PATH" in r.item for r in results)
    
    def test_search_mode_selection(self):
        """Test different search modes."""
        finder = FuzzyFinder()
        
        # Test that mode selection works
        candidates = finder._fetch_candidates(SearchMode.ENV_VARS)
        assert len(candidates) > 0
        assert all("=" in c for c in candidates)
    
    def test_custom_source(self):
        """Test custom search source."""
        finder = FuzzyFinder()
        
        source = SearchSource(
            name="test",
            fetcher=lambda: ["apple", "banana", "cherry"],
        )
        
        finder.register_source(source)
        results = finder.search_custom("app", "test")
        
        assert len(results) >= 1
        assert results[0].item == "apple"
    
    def test_custom_source_not_found(self):
        """Test error for unknown custom source."""
        finder = FuzzyFinder()
        
        with pytest.raises(ValueError, match="Unknown source"):
            finder.search_custom("query", "nonexistent")
    
    def test_hidden_files_excluded_by_default(self):
        """Test that hidden files are excluded by default."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, ".hidden").touch()
            Path(tmpdir, "visible").touch()
            
            finder = FuzzyFinder()
            results = finder.search_files("", path=tmpdir)
            
            items = [r.item for r in results]
            assert ".hidden" not in items
            assert "visible" in items
    
    def test_hidden_files_included(self):
        """Test that hidden files can be included."""
        with tempfile.TemporaryDirectory() as tmpdir:
            Path(tmpdir, ".hidden").touch()
            
            finder = FuzzyFinder()
            results = finder.search_files("", path=tmpdir, hidden=True)
            
            items = [r.item for r in results]
            assert ".hidden" in items


class TestSearchSource:
    """Tests for SearchSource dataclass."""
    
    def test_basic_source(self):
        """Test basic source creation."""
        source = SearchSource(
            name="test",
            fetcher=lambda: ["a", "b", "c"],
        )
        
        assert source.name == "test"
        assert source.fetcher() == ["a", "b", "c"]
    
    def test_source_with_formatter(self):
        """Test source with custom formatter."""
        source = SearchSource(
            name="test",
            fetcher=lambda: ["item"],
            formatter=lambda x: f"[{x}]",
        )
        
        assert source.formatter("item") == "[item]"
    
    def test_source_with_preview(self):
        """Test source with preview function."""
        source = SearchSource(
            name="test",
            fetcher=lambda: ["file.py"],
            preview=lambda x: f"Preview of {x}",
        )
        
        assert source.preview("file.py") == "Preview of file.py"


class TestQuickSearch:
    """Tests for quick_search helper function."""
    
    def test_basic_search(self):
        """Test basic quick search."""
        candidates = ["apple", "banana", "apricot", "cherry"]
        results = quick_search("app", candidates)
        
        assert len(results) >= 1
        assert "apple" in results
    
    def test_limit(self):
        """Test result limiting."""
        candidates = ["test1", "test2", "test3", "test4", "test5"]
        results = quick_search("test", candidates, limit=2)
        
        assert len(results) == 2
    
    def test_no_matches(self):
        """Test with no matches."""
        candidates = ["apple", "banana"]
        results = quick_search("xyz", candidates)
        
        assert len(results) == 0


class TestGitIntegration:
    """Tests for git-related functionality."""
    
    def test_git_branches_no_repo(self):
        """Test git branches outside a repo."""
        finder = FuzzyFinder()
        
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=1, stdout="")
            branches = finder._get_git_branches()
            assert branches == []
    
    def test_git_commits_no_repo(self):
        """Test git commits outside a repo."""
        finder = FuzzyFinder()
        
        with patch("subprocess.run") as mock_run:
            mock_run.return_value = MagicMock(returncode=1, stdout="")
            commits = finder._get_git_commits()
            assert commits == []


class TestHistorySearch:
    """Tests for command history search."""
    
    def test_history_no_file(self):
        """Test history when file doesn't exist."""
        finder = FuzzyFinder()
        
        with patch("pathlib.Path.exists", return_value=False):
            history = finder._get_history("bash", 100)
            assert history == []
    
    def test_history_with_file(self):
        """Test history with valid file."""
        finder = FuzzyFinder()
        
        with tempfile.NamedTemporaryFile(mode="w", suffix="_history", delete=False) as f:
            f.write("git status\n")
            f.write("ls -la\n")
            f.write("vim file.txt\n")
            f.flush()
            
            with patch("pathlib.Path.expanduser", return_value=Path(f.name)):
                with patch("pathlib.Path.exists", return_value=True):
                    history = finder._get_history("bash", 100)
                    assert len(history) == 3
                    assert "git status" in history


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
