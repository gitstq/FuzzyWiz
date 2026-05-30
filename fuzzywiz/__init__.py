#!/usr/bin/env python3
"""
FuzzyWiz - Lightweight Terminal Fuzzy Finder
A pure Python fuzzy finder with zero external dependencies.
"""

__version__ = "1.0.0"
__author__ = "FuzzyWiz Team"
__license__ = "MIT"

from .core import FuzzyMatcher, FuzzyResult
from .finder import FuzzyFinder
from .scorers import DefaultScorer, PrefixScorer, ExactScorer

__all__ = [
    "FuzzyMatcher",
    "FuzzyResult", 
    "FuzzyFinder",
    "DefaultScorer",
    "PrefixScorer",
    "ExactScorer",
]
