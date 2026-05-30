#!/usr/bin/env python3
"""
Unit tests for FuzzyWiz core module.
"""

import pytest
from fuzzywiz.core import (
    FuzzyMatcher,
    FuzzyResult,
    MatchType,
    DefaultScorer,
    PrefixScorer,
    ExactScorer,
)


class TestDefaultScorer:
    """Tests for DefaultScorer."""
    
    def test_exact_match_score(self):
        """Exact matches should score high."""
        scorer = DefaultScorer()
        score = scorer.score("test", "test", [0, 1, 2, 3])
        assert score > 60.0  # High score for exact match
    
    def test_prefix_match_score(self):
        """Prefix matches should score high."""
        scorer = DefaultScorer()
        score = scorer.score("test", "testing", [0, 1, 2, 3])
        assert score > 60.0  # High score for prefix match
    
    def test_no_match_score(self):
        """No match should return 0."""
        scorer = DefaultScorer()
        score = scorer.score("xyz", "abc", [])
        assert score == 0.0
    
    def test_consecutive_bonus(self):
        """Consecutive matches should get bonus."""
        scorer = DefaultScorer()
        consecutive_score = scorer.score("ab", "ab", [0, 1])
        scattered_score = scorer.score("ab", "a-b", [0, 2])
        assert consecutive_score > scattered_score


class TestPrefixScorer:
    """Tests for PrefixScorer."""
    
    def test_prefix_match_max_score(self):
        """True prefix matches should score 100."""
        scorer = PrefixScorer()
        score = scorer.score("test", "testing", [0, 1, 2, 3])
        assert score == 100.0
    
    def test_non_prefix_reduced(self):
        """Non-prefix matches should be reduced."""
        scorer = PrefixScorer()
        score = scorer.score("test", "atest", [1, 2, 3, 4])
        assert score < 100.0


class TestExactScorer:
    """Tests for ExactScorer."""
    
    def test_exact_match(self):
        """Exact matches should score 100."""
        scorer = ExactScorer()
        score = scorer.score("test", "test", [0, 1, 2, 3])
        assert score == 100.0
    
    def test_substring_match(self):
        """Substring matches should score high."""
        scorer = ExactScorer()
        score = scorer.score("test", "testing", [0, 1, 2, 3])
        assert 50.0 <= score < 100.0
    
    def test_no_substring_match(self):
        """Non-substring fuzzy matches should score 0."""
        scorer = ExactScorer()
        score = scorer.score("tst", "testing", [0, 2, 4])
        assert score == 0.0


class TestFuzzyMatcher:
    """Tests for FuzzyMatcher."""
    
    def test_basic_match(self):
        """Test basic fuzzy matching."""
        matcher = FuzzyMatcher()
        results = matcher.match("abc", ["abc", "a-b-c", "xyz"])
        
        assert len(results) == 2
        assert results[0].item == "abc"
        assert results[0].match_type == MatchType.EXACT
    
    def test_case_insensitive(self):
        """Test case-insensitive matching."""
        matcher = FuzzyMatcher(case_sensitive=False)
        results = matcher.match("ABC", ["abc", "ABC", "Abc"])
        
        assert len(results) == 3
        assert all(r.score > 0 for r in results)
    
    def test_case_sensitive(self):
        """Test case-sensitive matching."""
        matcher = FuzzyMatcher(case_sensitive=True)
        results = matcher.match("ABC", ["abc", "ABC", "Abc"])
        
        assert len(results) == 1
        assert results[0].item == "ABC"
    
    def test_limit_results(self):
        """Test result limiting."""
        matcher = FuzzyMatcher()
        candidates = ["test1", "test2", "test3", "test4", "test5"]
        results = matcher.match("test", candidates, limit=3)
        
        assert len(results) == 3
    
    def test_min_score_filter(self):
        """Test minimum score filtering."""
        matcher = FuzzyMatcher(min_score=50.0)
        results = matcher.match("abc", ["abc", "xyzabcxyz"])
        
        # Only exact match should pass
        assert len(results) >= 1
        assert all(r.score >= 50.0 for r in results)
    
    def test_empty_query(self):
        """Test empty query returns all candidates."""
        matcher = FuzzyMatcher()
        candidates = ["a", "b", "c"]
        results = matcher.match("", candidates)
        
        assert len(results) == 3
        assert all(r.score == 0.0 for r in results)
    
    def test_highlight(self):
        """Test highlighting of matched characters."""
        matcher = FuzzyMatcher()
        results = matcher.match("abc", ["abc"])
        
        assert "\033[1;32m" in results[0].highlighted
        assert "\033[0m" in results[0].highlighted
    
    def test_filter_method(self):
        """Test filter method returns strings only."""
        matcher = FuzzyMatcher()
        candidates = ["test1", "test2", "other"]
        results = matcher.filter("test", candidates)
        
        assert len(results) == 2
        assert all(isinstance(r, str) for r in results)
    
    def test_match_type_detection(self):
        """Test correct match type detection."""
        matcher = FuzzyMatcher()
        
        # Exact match
        results = matcher.match("test", ["test"])
        assert results[0].match_type == MatchType.EXACT
        
        # Prefix match
        results = matcher.match("test", ["testing"])
        assert results[0].match_type == MatchType.PREFIX
        
        # Fuzzy match
        results = matcher.match("tst", ["testing"])
        assert results[0].match_type == MatchType.FUZZY
    
    def test_sorting_by_score(self):
        """Test results are sorted by score descending."""
        matcher = FuzzyMatcher()
        candidates = ["xyzabc", "abc", "aabbcc"]
        results = matcher.match("abc", candidates)
        
        scores = [r.score for r in results]
        assert scores == sorted(scores, reverse=True)


class TestFuzzyResult:
    """Tests for FuzzyResult dataclass."""
    
    def test_comparison(self):
        """Test sorting by score."""
        r1 = FuzzyResult(item="a", score=50.0)
        r2 = FuzzyResult(item="b", score=100.0)
        r3 = FuzzyResult(item="c", score=75.0)
        
        results = sorted([r1, r2, r3])
        assert results[0].item == "b"  # Highest score first
    
    def test_repr(self):
        """Test string representation."""
        result = FuzzyResult(item="test", score=85.5, match_type=MatchType.PREFIX)
        repr_str = repr(result)
        
        assert "test" in repr_str
        assert "85.5" in repr_str
        assert "prefix" in repr_str


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
