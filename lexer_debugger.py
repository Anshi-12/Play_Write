"""
Longest-Match & Priority Debugger (lite)
A tool to visualize lexer behavior showing maximal munch and token conflicts.
"""

import re
from dataclasses import dataclass
from typing import List, Tuple, Optional, Dict, Any
from enum import Enum


class MatchResult(Enum):
    NO_MATCH = "no_match"
    PARTIAL_MATCH = "partial"
    FULL_MATCH = "full"


@dataclass
class Token:
    """Represents a tokenized piece of input."""
    type: str
    value: str
    start: int
    end: int
    rule_index: int


@dataclass
class RuleMatch:
    """Information about a rule matching at a specific position."""
    rule_index: int
    rule_name: str
    pattern: str
    match_length: int
    matched_text: str
    priority: int


@dataclass
class PositionTrace:
    """Trace information for a specific position in the input."""
    position: int
    character: str
    all_matches: List[RuleMatch]
    selected_match: Optional[RuleMatch]
    conflicts: List[Tuple[str, str]]  # Pairs of conflicting rule names


@dataclass
class LexerRule:
    """A lexer rule with pattern, name, and priority."""
    name: str
    pattern: str
    regex: re.Pattern
    priority: int = 0  # Lower number = higher priority


class LongestMatchDebugger:
    """
    A lexer debugger that shows longest-match behavior and rule conflicts.
    """
    
    def __init__(self, rules: List[Tuple[str, str, int]] = None):
        """
        Initialize with a list of (name, pattern, priority) tuples.
        Lower priority number means higher precedence.
        """
        self.rules: List[LexerRule] = []
        self.tokens: List[Token] = []
        self.trace: List[PositionTrace] = []
        
        if rules:
            self.set_rules(rules)
    
    def set_rules(self, rules: List[Tuple[str, str, int]]):
        """Set the lexer rules from (name, pattern, priority) tuples."""
        self.rules = []
        for name, pattern, priority in rules:
            try:
                compiled_regex = re.compile(pattern)
                self.rules.append(LexerRule(name, pattern, compiled_regex, priority))
            except re.error as e:
                raise ValueError(f"Invalid regex pattern '{pattern}' for rule '{name}': {e}")
    
    def add_rule(self, name: str, pattern: str, priority: int = 0):
        """Add a single lexer rule."""
        try:
            compiled_regex = re.compile(pattern)
            self.rules.append(LexerRule(name, pattern, compiled_regex, priority))
        except re.error as e:
            raise ValueError(f"Invalid regex pattern '{pattern}' for rule '{name}': {e}")
    
    def _find_matches_at_position(self, text: str, position: int) -> List[RuleMatch]:
        """Find all rules that match at the given position."""
        matches = []
        
        for i, rule in enumerate(self.rules):
            match = rule.regex.match(text, position)
            if match:
                match_length = match.end() - match.start()
                matched_text = text[position:position + match_length]
                
                matches.append(RuleMatch(
                    rule_index=i,
                    rule_name=rule.name,
                    pattern=rule.pattern,
                    match_length=match_length,
                    matched_text=matched_text,
                    priority=rule.priority
                ))
        
        return matches
    
    def _select_best_match(self, matches: List[RuleMatch]) -> Optional[RuleMatch]:
        """Select the best match using longest-match and priority rules."""
        if not matches:
            return None
        
        # First, find the longest matches
        max_length = max(match.match_length for match in matches)
        longest_matches = [m for m in matches if m.match_length == max_length]
        
        # If only one longest match, return it
        if len(longest_matches) == 1:
            return longest_matches[0]
        
        # If multiple longest matches, use priority (lower number = higher priority)
        best_match = min(longest_matches, key=lambda m: m.priority)
        return best_match
    
    def _detect_conflicts(self, matches: List[RuleMatch]) -> List[Tuple[str, str]]:
        """Detect conflicts between rules that match the same text."""
        conflicts = []
        
        # Group matches by their matched text
        text_groups: Dict[str, List[RuleMatch]] = {}
        for match in matches:
            text = match.matched_text
            if text not in text_groups:
                text_groups[text] = []
            text_groups[text].append(match)
        
        # Find conflicts (multiple rules matching the same text)
        for text, rule_matches in text_groups.items():
            if len(rule_matches) > 1:
                for i in range(len(rule_matches)):
                    for j in range(i + 1, len(rule_matches)):
                        conflicts.append((rule_matches[i].rule_name, rule_matches[j].rule_name))
        
        return conflicts
    
    def tokenize_with_trace(self, text: str) -> Tuple[List[Token], List[PositionTrace]]:
        """
        Tokenize the input text and generate a detailed trace.
        Returns both the token list and trace information.
        """
        self.tokens = []
        self.trace = []
        position = 0
        
        while position < len(text):
            char = text[position]
            
            # Skip whitespace (you might want to make this configurable)
            if char.isspace():
                position += 1
                continue
            
            # Find all matches at this position
            matches = self._find_matches_at_position(text, position)
            selected_match = self._select_best_match(matches)
            conflicts = self._detect_conflicts(matches)
            
            # Create trace entry
            trace_entry = PositionTrace(
                position=position,
                character=char,
                all_matches=matches,
                selected_match=selected_match,
                conflicts=conflicts
            )
            self.trace.append(trace_entry)
            
            if selected_match:
                # Create token
                token = Token(
                    type=selected_match.rule_name,
                    value=selected_match.matched_text,
                    start=position,
                    end=position + selected_match.match_length,
                    rule_index=selected_match.rule_index
                )
                self.tokens.append(token)
                position += selected_match.match_length
            else:
                # No match found - this is an error condition
                # For now, we'll just skip the character
                position += 1
        
        return self.tokens, self.trace