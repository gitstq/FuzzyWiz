#!/usr/bin/env python3
"""
Command-line interface for FuzzyWiz.
Provides interactive terminal-based fuzzy finding.
"""

import argparse
import sys
import os
from typing import List, Optional

from .core import FuzzyMatcher, FuzzyResult
from .finder import FuzzyFinder, SearchMode


def create_parser() -> argparse.ArgumentParser:
    """Create CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="fuzzywiz",
        description="🧙 FuzzyWiz - Lightweight Terminal Fuzzy Finder",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "main"                    # Search files in current directory
  %(prog)s --mode history "git"      # Search command history
  %(prog)s --mode git-branches "dev" # Search git branches
  %(prog)s --mode env "PATH"         # Search environment variables
  %(prog)s --list-files              # List all files (no filtering)
  %(prog)s -f items.txt "query"      # Search items from file
        """,
    )
    
    parser.add_argument(
        "query",
        nargs="?",
        default="",
        help="Search query string",
    )
    
    parser.add_argument(
        "-m", "--mode",
        choices=["files", "dirs", "history", "git-branches", "git-commits", "processes", "env"],
        default="files",
        help="Search mode (default: files)",
    )
    
    parser.add_argument(
        "-p", "--path",
        default=".",
        help="Base path for file/dir search (default: current directory)",
    )
    
    parser.add_argument(
        "-l", "--limit",
        type=int,
        default=20,
        help="Maximum number of results (default: 20)",
    )
    
    parser.add_argument(
        "-s", "--min-score",
        type=float,
        default=10.0,
        help="Minimum score threshold (default: 10.0)",
    )
    
    parser.add_argument(
        "-c", "--case-sensitive",
        action="store_true",
        help="Enable case-sensitive matching",
    )
    
    parser.add_argument(
        "-n", "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    
    parser.add_argument(
        "-f", "--file",
        help="Read candidates from file (one per line)",
    )
    
    parser.add_argument(
        "--list-files",
        action="store_true",
        help="List all files without filtering",
    )
    
    parser.add_argument(
        "--list-dirs",
        action="store_true",
        help="List all directories without filtering",
    )
    
    parser.add_argument(
        "-e", "--extension",
        help="Filter files by extension (e.g., .py)",
    )
    
    parser.add_argument(
        "--hidden",
        action="store_true",
        help="Include hidden files/directories",
    )
    
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="%(prog)s 1.0.0",
    )
    
    return parser


def print_results(
    results: List[FuzzyResult],
    no_color: bool = False,
    show_score: bool = True,
) -> None:
    """Print search results to stdout."""
    if not results:
        print("No matches found.", file=sys.stderr)
        return
    
    for i, result in enumerate(results, 1):
        if no_color:
            output = result.item
        else:
            output = result.highlighted
        
        if show_score:
            print(f"{i:3d}. [{result.score:5.1f}] {output}")
        else:
            print(f"{i:3d}. {output}")


def read_candidates_from_file(filepath: str) -> List[str]:
    """Read candidate strings from a file."""
    candidates = []
    try:
        with open(filepath, "r", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line:
                    candidates.append(line)
    except IOError as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)
    
    return candidates


def get_mode_from_string(mode_str: str) -> SearchMode:
    """Convert mode string to SearchMode enum."""
    mode_map = {
        "files": SearchMode.FILES,
        "dirs": SearchMode.DIRS,
        "history": SearchMode.HISTORY,
        "git-branches": SearchMode.GIT_BRANCHES,
        "git-commits": SearchMode.GIT_COMMITS,
        "processes": SearchMode.PROCESSES,
        "env": SearchMode.ENV_VARS,
    }
    return mode_map.get(mode_str, SearchMode.FILES)


def main(argv: Optional[List[str]] = None) -> int:
    """Main CLI entry point."""
    parser = create_parser()
    args = parser.parse_args(argv)
    
    # Initialize finder
    finder = FuzzyFinder(
        case_sensitive=args.case_sensitive,
        min_score=args.min_score,
        max_results=args.limit,
    )
    
    # Handle list modes
    if args.list_files:
        files = finder._list_files(args.path, args.extension, args.hidden)
        for f in sorted(files):
            print(f)
        return 0
    
    if args.list_dirs:
        dirs = finder._list_dirs(args.path, args.hidden)
        for d in sorted(dirs):
            print(d)
        return 0
    
    # Get candidates
    if args.file:
        candidates = read_candidates_from_file(args.file)
        if not args.query:
            for c in candidates:
                print(c)
            return 0
        results = finder.matcher.match(args.query, candidates, args.limit)
    else:
        mode = get_mode_from_string(args.mode)
        
        # Special handling for file/dir modes with extension filter
        if mode == SearchMode.FILES and args.extension:
            results = finder.search_files(
                args.query,
                path=args.path,
                extension=args.extension,
                hidden=args.hidden,
            )
        elif mode == SearchMode.FILES:
            results = finder.search_files(
                args.query,
                path=args.path,
                hidden=args.hidden,
            )
        elif mode == SearchMode.DIRS:
            results = finder.search_dirs(
                args.query,
                path=args.path,
                hidden=args.hidden,
            )
        else:
            results = finder.search(args.query, mode=mode, limit=args.limit)
    
    # Print results
    print_results(results, no_color=args.no_color)
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
