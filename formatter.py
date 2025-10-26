"""
Output formatting and visualization for the Longest-Match Debugger.
Provides colorful, readable output showing tokenization traces and conflicts.
"""

import sys
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from lexer_debugger import Token, PositionTrace, RuleMatch, LongestMatchDebugger


class Colors:
    """ANSI color codes for terminal output."""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'
    
    # Foreground colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    
    # Bright colors
    BRIGHT_RED = '\033[91m'
    BRIGHT_GREEN = '\033[92m'
    BRIGHT_YELLOW = '\033[93m'
    BRIGHT_BLUE = '\033[94m'
    BRIGHT_MAGENTA = '\033[95m'
    BRIGHT_CYAN = '\033[96m'
    BRIGHT_WHITE = '\033[97m'
    
    # Background colors
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'


def colorize(text: str, color: str) -> str:
    """Apply color to text if terminal supports it."""
    if sys.stdout.isatty():
        return f"{color}{text}{Colors.RESET}"
    return text


class DebuggerFormatter:
    """Formats debugger output with colors and clear structure."""
    
    def __init__(self, use_colors: bool = True):
        self.use_colors = use_colors and sys.stdout.isatty()
        
        # Assign colors to token types
        self.token_colors = {
            'KEYWORD': Colors.BRIGHT_BLUE,
            'IDENTIFIER': Colors.GREEN,
            'NUMBER': Colors.BRIGHT_YELLOW,
            'STRING': Colors.BRIGHT_GREEN,
            'OPERATOR': Colors.BRIGHT_MAGENTA,
            'PUNCTUATION': Colors.CYAN,
            'WHITESPACE': Colors.DIM,
            'COMMENT': Colors.DIM + Colors.GREEN,
        }
    
    def _colorize(self, text: str, color: str) -> str:
        """Apply color if colors are enabled."""
        if self.use_colors:
            return colorize(text, color)
        return text
    
    def _get_token_color(self, token_type: str) -> str:
        """Get the color for a specific token type."""
        return self.token_colors.get(token_type.upper(), Colors.WHITE)
    
    def format_rules_table(self, debugger: LongestMatchDebugger) -> str:
        """Format the rules table showing all lexer rules."""
        if not debugger.rules:
            return "No rules defined.\n"
        
        output = []
        output.append(self._colorize("═" * 80, Colors.BRIGHT_CYAN))
        output.append(self._colorize("LEXER RULES", Colors.BRIGHT_CYAN + Colors.BOLD))
        output.append(self._colorize("═" * 80, Colors.BRIGHT_CYAN))
        
        # Header
        output.append(f"{'#':<3} {'PRIORITY':<8} {'NAME':<15} {'PATTERN':<40}")
        output.append(self._colorize("-" * 80, Colors.DIM))
        
        # Rules
        for i, rule in enumerate(debugger.rules):
            priority_str = f"{rule.priority}"
            name_colored = self._colorize(rule.name, self._get_token_color(rule.name))
            pattern_colored = self._colorize(rule.pattern, Colors.YELLOW)
            
            output.append(f"{i:<3} {priority_str:<8} {name_colored:<25} {pattern_colored}")
        
        output.append("")
        return "\n".join(output)
    
    def format_tokens_summary(self, tokens: List[Token]) -> str:
        """Format a summary of all tokens found."""
        if not tokens:
            return "No tokens found.\n"
        
        output = []
        output.append(self._colorize("═" * 80, Colors.BRIGHT_GREEN))
        output.append(self._colorize("TOKENS FOUND", Colors.BRIGHT_GREEN + Colors.BOLD))
        output.append(self._colorize("═" * 80, Colors.BRIGHT_GREEN))
        
        # Header
        output.append(f"{'POS':<8} {'TYPE':<15} {'VALUE':<20} {'LENGTH':<6}")
        output.append(self._colorize("-" * 80, Colors.DIM))
        
        for token in tokens:
            pos_str = f"{token.start}-{token.end}"
            type_colored = self._colorize(token.type, self._get_token_color(token.type))
            value_colored = self._colorize(repr(token.value), Colors.BRIGHT_WHITE)
            length_str = str(len(token.value))
            
            output.append(f"{pos_str:<8} {type_colored:<25} {value_colored:<30} {length_str:<6}")
        
        output.append("")
        return "\n".join(output)
    
    def format_detailed_trace(self, text: str, trace: List[PositionTrace]) -> str:
        """Format detailed trace showing matches at each position."""
        if not trace:
            return "No trace information available.\n"
        
        output = []
        output.append(self._colorize("═" * 100, Colors.BRIGHT_YELLOW))
        output.append(self._colorize("DETAILED TOKENIZATION TRACE", Colors.BRIGHT_YELLOW + Colors.BOLD))
        output.append(self._colorize("═" * 100, Colors.BRIGHT_YELLOW))
        output.append("")
        
        # Show input text with position markers
        output.append(self._colorize("INPUT TEXT:", Colors.BOLD))
        output.append(f"'{text}'")
        
        # Position ruler
        ruler1 = "".join(str(i // 10) if i % 10 == 0 and i > 0 else " " for i in range(len(text)))
        ruler2 = "".join(str(i % 10) for i in range(len(text)))
        output.append(self._colorize(f" {ruler1}", Colors.DIM))
        output.append(self._colorize(f" {ruler2}", Colors.DIM))
        output.append("")
        
        for entry in trace:
            if not entry.all_matches:
                continue  # Skip positions with no matches
                
            output.append(self._colorize(f"POSITION {entry.position}: '{entry.character}'", Colors.BOLD))
            
            # Show all matches at this position
            output.append("  Possible matches:")
            for match in entry.all_matches:
                match_info = f"    • {match.rule_name}: '{match.matched_text}' (len={match.match_length}, pri={match.priority})"
                if entry.selected_match and match.rule_index == entry.selected_match.rule_index:
                    match_info = self._colorize(match_info + " ← SELECTED", Colors.BRIGHT_GREEN)
                else:
                    match_info = self._colorize(match_info, Colors.WHITE)
                output.append(match_info)
            
            # Show conflicts if any
            if entry.conflicts:
                output.append(self._colorize("  ⚠️  CONFLICTS DETECTED:", Colors.BRIGHT_RED))
                for rule1, rule2 in entry.conflicts:
                    conflict_msg = f"    - {rule1} vs {rule2}"
                    output.append(self._colorize(conflict_msg, Colors.RED))
            
            output.append("")
        
        return "\n".join(output)
    
    def format_conflicts_summary(self, trace: List[PositionTrace]) -> str:
        """Format a summary of all conflicts found."""
        all_conflicts = []
        conflict_positions = []
        
        for entry in trace:
            if entry.conflicts:
                all_conflicts.extend(entry.conflicts)
                conflict_positions.append(entry.position)
        
        if not all_conflicts:
            output = [self._colorize("✅ NO CONFLICTS DETECTED", Colors.BRIGHT_GREEN)]
            output.append("All token boundaries are unambiguous.")
            return "\n".join(output)
        
        output = []
        output.append(self._colorize("⚠️  CONFLICTS SUMMARY", Colors.BRIGHT_RED + Colors.BOLD))
        output.append(self._colorize("=" * 50, Colors.RED))
        
        # Group conflicts by type
        conflict_counts = {}
        for rule1, rule2 in all_conflicts:
            conflict_key = tuple(sorted([rule1, rule2]))
            conflict_counts[conflict_key] = conflict_counts.get(conflict_key, 0) + 1
        
        output.append(f"Total conflicts found: {len(all_conflicts)} at {len(set(conflict_positions))} positions")
        output.append("")
        
        output.append("Conflict types:")
        for (rule1, rule2), count in sorted(conflict_counts.items()):
            output.append(f"  • {rule1} vs {rule2}: {count} occurrence{'s' if count > 1 else ''}")
        
        output.append("")
        output.append(f"Positions with conflicts: {sorted(set(conflict_positions))}")
        
        return "\n".join(output)
    
    def format_full_report(self, debugger: LongestMatchDebugger, text: str, 
                          tokens: List[Token], trace: List[PositionTrace]) -> str:
        """Format a complete report with all information."""
        sections = [
            self.format_rules_table(debugger),
            self.format_tokens_summary(tokens),
            self.format_conflicts_summary(trace),
            self.format_detailed_trace(text, trace)
        ]
        
        return "\n".join(sections)