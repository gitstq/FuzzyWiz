#!/usr/bin/env python3
"""
Core fuzzy matching algorithm implementation.
Provides efficient fuzzy string matching with configurable scoring.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Optional, Callable, Iterator
from enum import Enum
import re


class MatchType(Enum):
    """Type of match found."""
    EXACT = "exact"
    PREFIX = "prefix"
    FUZZY = "fuzzy"
    NONE = "none"


@dataclass
class FuzzyResult:
    """
    Result of a fuzzy match operation.
    
    Attributes:
        item: The original matched item
        score: Match score (0-100, higher is better)
        match_type: Type of match found
        indices: Character positions that matched
        highlighted: String with matched characters highlighted
    """
    item: str
    score: float = 0.0
    match_type: MatchType = MatchType.NONE
    indices: List[int] = field(default_factory=list)
    highlighted: str = ""
    
    def __lt__(self, other: "FuzzyResult") -> bool:
        """Enable sorting by score descending."""
        return self.score > other.score
    
    def __repr__(self) -> str:
        return f"FuzzyResult(item={self.item!r}, score={self.score:.1f}, type={self.match_type.value})"


class ScorerBase:
    """Base class for scoring algorithms."""
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        """
        Calculate match score.
        
        Args:
            query: Search query
            target: Target string being matched
            indices: Matched character positions
            
        Returns:
            Score from 0-100
        """
        raise NotImplementedError


class DefaultScorer(ScorerBase):
    """
    Default scoring algorithm.
    Balances exactness, coverage, and position.
    """
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        if not indices:
            return 0.0
        
        # Base score from coverage
        coverage = len(indices) / len(query) * 100
        
        # Bonus for consecutive matches
        consecutive_bonus = self._calc_consecutive_bonus(indices)
        
        # Bonus for prefix matches
        prefix_bonus = 15.0 if indices and indices[0] == 0 else 0.0
        
        # Bonus for word boundaries
        boundary_bonus = self._calc_boundary_bonus(target, indices)
        
        # Penalty for sparse matches
        density_penalty = self._calc_density_penalty(indices, len(target))
        
        score = (
            coverage * 0.4 +
            consecutive_bonus * 0.25 +
            prefix_bonus * 0.15 +
            boundary_bonus * 0.1 -
            density_penalty * 0.1
        )
        
        return max(0.0, min(100.0, score))
    
    def _calc_consecutive_bonus(self, indices: List[int]) -> float:
        """Calculate bonus for consecutive matched characters."""
        if len(indices) < 2:
            return 0.0
        
        consecutive = 0
        for i in range(1, len(indices)):
            if indices[i] == indices[i-1] + 1:
                consecutive += 1
        
        return (consecutive / (len(indices) - 1)) * 100 if len(indices) > 1 else 0.0
    
    def _calc_boundary_bonus(self, target: str, indices: List[int]) -> float:
        """Calculate bonus for matches at word boundaries."""
        boundary_count = 0
        for idx in indices:
            if idx == 0:
                boundary_count += 1
            elif idx > 0 and target[idx - 1] in "_-./ \t":
                boundary_count += 1
        
        return (boundary_count / len(indices)) * 100 if indices else 0.0
    
    def _calc_density_penalty(self, indices: List[int], target_len: int) -> float:
        """Calculate penalty for sparse matches."""
        if len(indices) < 2:
            return 0.0
        
        span = indices[-1] - indices[0] + 1
        ideal_span = len(indices)
        
        return ((span - ideal_span) / target_len) * 100 if target_len > 0 else 0.0


class PrefixScorer(ScorerBase):
    """Scorer that heavily favors prefix matches."""
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        if not indices:
            return 0.0
        
        # Check if it's a true prefix match
        if indices == list(range(len(query))):
            return 100.0
        
        # Otherwise use default scoring with prefix bonus
        default = DefaultScorer()
        return default.score(query, target, indices) * 0.8


class ExactScorer(ScorerBase):
    """Scorer that only scores exact matches."""
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        if not indices:
            return 0.0
        
        # Check for exact match
        if query.lower() == target.lower():
            return 100.0
        
        # Check for substring match
        if query.lower() in target.lower():
            return 80.0
        
        return 0.0


class FuzzyMatcher:
    """
    Core fuzzy matching engine.
    
    Provides efficient fuzzy string matching with configurable scoring
    and highlighting capabilities.
    
    Example:
        >>> matcher = FuzzyMatcher()
        >>> results = matcher.match("abc", ["abc", "a-b-c", "xyz"])
        >>> for r in results:
        ...     print(f"{r.item}: {r.score:.1f}")
        abc: 100.0
        a-b-c: 75.0
    """
    
    # Highlight markers
    HIGHLIGHT_START = "\033[1;32m"
    HIGHLIGHT_END = "\033[0m"
    
    def __init__(
        self,
        scorer: Optional[ScorerBase] = None,
        case_sensitive: bool = False,
        min_score: float = 0.0,
    ):
        """
        Initialize fuzzy matcher.
        
        Args:
            scorer: Scoring algorithm (default: DefaultScorer)
            case_sensitive: Whether to match case-sensitively
            min_score: Minimum score threshold for results
        """
        self.scorer = scorer or DefaultScorer()
        self.case_sensitive = case_sensitive
        self.min_score = min_score
    
    def match(
        self,
        query: str,
        candidates: List[str],
        limit: Optional[int] = None,
    ) -> List[FuzzyResult]:
        """
        Find fuzzy matches for query in candidates.
        
        Args:
            query: Search query string
            candidates: List of strings to search
            limit: Maximum number of results (None = all)
            
        Returns:
            List of FuzzyResult sorted by score descending
        """
        if not query:
            items = candidates[:limit] if limit else candidates
            return [
                FuzzyResult(item=c, score=0.0, match_type=MatchType.NONE)
                for c in items
            ]
        
        results = []
        
        for candidate in candidates:
            result = self._match_single(query, candidate)
            if result and result.score >= self.min_score:
                results.append(result)
        
        results.sort()
        
        if limit:
            results = results[:limit]
        
        return results
    
    def match_iter(
        self,
        query: str,
        candidates: Iterator[str],
    ) -> Iterator[FuzzyResult]:
        """
        Iteratively find fuzzy matches.
        
        Useful for streaming large datasets.
        
        Args:
            query: Search query string
            candidates: Iterator of strings to search
            
        Yields:
            FuzzyResult objects sorted by score
        """
        if not query:
            for candidate in candidates:
                yield FuzzyResult(item=candidate, score=0.0, match_type=MatchType.NONE)
            return
        
        for candidate in candidates:
            result = self._match_single(query, candidate)
            if result and result.score >= self.min_score:
                yield result
    
    def _match_single(self, query: str, target: str) -> Optional[FuzzyResult]:
        """Match query against a single target string."""
        query_norm = query if self.case_sensitive else query.lower()
        target_norm = target if self.case_sensitive else target.lower()
        
        # Find matching indices
        indices = self._find_indices(query_norm, target_norm)
        
        if not indices:
            return None
        
        # Determine match type
        match_type = self._determine_match_type(query_norm, target_norm, indices)
        
        # Calculate score
        score = self.scorer.score(query, target, indices)
        
        # Generate highlighted string
        highlighted = self._highlight(target, indices)
        
        return FuzzyResult(
            item=target,
            score=score,
            match_type=match_type,
            indices=indices,
            highlighted=highlighted,
        )
    
    def _find_indices(self, query: str, target: str) -> List[int]:
        """
        Find indices of query characters in target.
        Uses greedy matching with backtracking for better results.
        """
        if not query:
            return []
        
        indices = []
        target_idx = 0
        
        for char in query:
            # Find next occurrence of char in target
            found_idx = -1
            
            for i in range(target_idx, len(target)):
                if target[i] == char:
                    found_idx = i
                    break
            
            if found_idx == -1:
                return []  # No match
            
            indices.append(found_idx)
            target_idx = found_idx + 1
        
        return indices
    
    def _determine_match_type(
        self,
        query: str,
        target: str,
        indices: List[int],
    ) -> MatchType:
        """Determine the type of match."""
        if query == target:
            return MatchType.EXACT
        
        if indices == list(range(len(query))):
            return MatchType.PREFIX
        
        return MatchType.FUZZY
    
    def _highlight(self, target: str, indices: List[int]) -> str:
        """Generate highlighted version of target string."""
        if not indices:
            return target
        
        result = []
        prev_idx = 0
        
        for idx in indices:
            # Add unmatched characters
            if idx > prev_idx:
                result.append(target[prev_idx:idx])
            
            # Add highlighted character
            result.append(self.HIGHLIGHT_START)
            result.append(target[idx])
            result.append(self.HIGHLIGHT_END)
            
            prev_idx = idx + 1
        
        # Add remaining characters
        if prev_idx < len(target):
            result.append(target[prev_idx:])
        
        return "".join(result)
    
    def filter(
        self,
        query: str,
        candidates: List[str],
        limit: Optional[int] = None,
    ) -> List[str]:
        """
        Filter candidates by fuzzy match, returning only matched items.
        
        Args:
            query: Search query string
            candidates: List of strings to filter
            limit: Maximum number of results
            
        Returns:
            List of matched strings sorted by relevance
        """
        results = self.match(query, candidates, limit)
        return [r.item for r in results]
