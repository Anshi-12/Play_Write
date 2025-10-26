"""
Longest-Match & Priority Debugger (lite)
A tool to visualize lexer behavior showing maximal munch and token conflicts.
"""

__version__ = "1.0.0"
__author__ = "GitHub Copilot"

from .lexer_debugger import LongestMatchDebugger, Token, PositionTrace, RuleMatch
from .formatter import DebuggerFormatter
from .examples import get_rule_set, get_example_texts, list_available_examples

__all__ = [
    "LongestMatchDebugger",
    "Token", 
    "PositionTrace", 
    "RuleMatch",
    "DebuggerFormatter",
    "get_rule_set",
    "get_example_texts", 
    "list_available_examples"
]