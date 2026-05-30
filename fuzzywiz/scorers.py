#!/usr/bin/env python3
"""
Scoring algorithms for fuzzy matching.
Provides different scoring strategies for various use cases.
"""

from .core import ScorerBase
from typing import List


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
        
        # Otherwise use default scoring with penalty
        default = DefaultScorer()
        return default.score(query, target, indices) * 0.7


class ExactScorer(ScorerBase):
    """Scorer that only scores exact and substring matches."""
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        if not indices:
            return 0.0
        
        query_lower = query.lower()
        target_lower = target.lower()
        
        # Check for exact match
        if query_lower == target_lower:
            return 100.0
        
        # Check for substring match
        if query_lower in target_lower:
            # Score based on position
            pos = target_lower.find(query_lower)
            position_score = 100.0 - (pos / len(target)) * 50.0
            return max(50.0, position_score)
        
        return 0.0


class SmartScorer(ScorerBase):
    """
    Intelligent scorer that adapts based on query type.
    Uses different strategies for different match patterns.
    """
    
    def __init__(
        self,
        exact_weight: float = 1.0,
        prefix_weight: float = 0.8,
        fuzzy_weight: float = 0.6,
    ):
        """
        Initialize smart scorer.
        
        Args:
            exact_weight: Weight for exact matches
            prefix_weight: Weight for prefix matches
            fuzzy_weight: Weight for fuzzy matches
        """
        self.exact_weight = exact_weight
        self.prefix_weight = prefix_weight
        self.fuzzy_weight = fuzzy_weight
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        if not indices:
            return 0.0
        
        query_lower = query.lower()
        target_lower = target.lower()
        
        # Exact match
        if query_lower == target_lower:
            return 100.0 * self.exact_weight
        
        # Prefix match
        if target_lower.startswith(query_lower):
            return 90.0 * self.prefix_weight
        
        # Substring match
        if query_lower in target_lower:
            pos = target_lower.find(query_lower)
            return (80.0 - pos) * self.fuzzy_weight
        
        # Fuzzy match - use default scoring
        default = DefaultScorer()
        base_score = default.score(query, target, indices)
        
        return base_score * self.fuzzy_weight


class WeightedScorer(ScorerBase):
    """
    Configurable weighted scorer.
    Allows fine-tuning of different scoring factors.
    """
    
    def __init__(
        self,
        coverage_weight: float = 0.4,
        consecutive_weight: float = 0.25,
        prefix_weight: float = 0.15,
        boundary_weight: float = 0.1,
        density_weight: float = 0.1,
    ):
        """
        Initialize weighted scorer.
        
        Args:
            coverage_weight: Weight for character coverage
            consecutive_weight: Weight for consecutive matches
            prefix_weight: Weight for prefix matches
            boundary_weight: Weight for word boundary matches
            density_weight: Weight for match density
        """
        self.coverage_weight = coverage_weight
        self.consecutive_weight = consecutive_weight
        self.prefix_weight = prefix_weight
        self.boundary_weight = boundary_weight
        self.density_weight = density_weight
    
    def score(self, query: str, target: str, indices: List[int]) -> float:
        if not indices:
            return 0.0
        
        default = DefaultScorer()
        
        coverage = len(indices) / len(query) * 100
        consecutive = default._calc_consecutive_bonus(indices)
        prefix = 15.0 if indices and indices[0] == 0 else 0.0
        boundary = default._calc_boundary_bonus(target, indices)
        density_penalty = default._calc_density_penalty(indices, len(target))
        
        score = (
            coverage * self.coverage_weight +
            consecutive * self.consecutive_weight +
            prefix * self.prefix_weight +
            boundary * self.boundary_weight -
            density_penalty * self.density_weight
        )
        
        return max(0.0, min(100.0, score))
