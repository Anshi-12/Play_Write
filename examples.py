"""
Preloaded example rule sets for the Longest-Match Debugger.
Contains common programming language patterns that demonstrate conflicts and longest-match behavior.
"""

from typing import List, Tuple, Dict


def get_basic_c_rules() -> List[Tuple[str, str, int]]:
    """
    Basic C-like language rules with common conflicts.
    Returns list of (name, pattern, priority) tuples.
    """
    return [
        # Keywords (high priority to beat identifiers)
        ("IF", r"if", 1),
        ("ELSE", r"else", 1),
        ("WHILE", r"while", 1),
        ("FOR", r"for", 1),
        ("INT", r"int", 1),
        ("FLOAT", r"float", 1),
        ("RETURN", r"return", 1),
        
        # Identifiers (lower priority, will lose to keywords)
        ("IDENTIFIER", r"[a-zA-Z_][a-zA-Z0-9_]*", 10),
        
        # Numbers
        ("FLOAT_LITERAL", r"\d+\.\d+", 2),
        ("INTEGER", r"\d+", 3),
        
        # Operators and punctuation
        ("ASSIGN", r"=", 5),
        ("PLUS", r"\+", 5),
        ("MINUS", r"-", 5),
        ("MULTIPLY", r"\*", 5),
        ("DIVIDE", r"/", 5),
        ("SEMICOLON", r";", 5),
        ("LPAREN", r"\(", 5),
        ("RPAREN", r"\)", 5),
        ("LBRACE", r"\{", 5),
        ("RBRACE", r"\}", 5),
    ]


def get_conflict_demo_rules() -> List[Tuple[str, str, int]]:
    """
    Rules specifically designed to show interesting conflicts.
    """
    return [
        # Classic keyword vs identifier conflict
        ("IF", r"if", 1),
        ("IDENTIFIER", r"[a-zA-Z][a-zA-Z0-9]*", 10),
        
        # Number format conflicts
        ("FLOAT", r"\d+\.\d+", 1),
        ("INTEGER", r"\d+", 2),
        ("DOT", r"\.", 3),
        
        # Operator conflicts
        ("INCREMENT", r"\+\+", 1),
        ("PLUS", r"\+", 2),
        ("ASSIGN", r"=", 2),
        ("EQUALS", r"==", 1),
        
        # Comment vs operator conflicts
        ("COMMENT", r"//.*", 1),
        ("DIVIDE", r"/", 2),
        
        # String vs character conflicts
        ("STRING", r'"[^"]*"', 1),
        ("CHAR", r"'[^']'", 1),
        ("QUOTE", r'"', 3),
        ("APOSTROPHE", r"'", 3),
    ]


def get_maximal_munch_demo_rules() -> List[Tuple[str, str, int]]:
    """
    Rules to demonstrate maximal munch (longest match) behavior.
    """
    return [
        # Demonstrates that longer matches win
        ("LONG_OPERATOR", r"\+\+\+", 1),
        ("INCREMENT", r"\+\+", 1),
        ("PLUS", r"\+", 1),
        
        # Nested keywords
        ("INTERFACE", r"interface", 1),
        ("INT", r"int", 1),
        ("IF", r"if", 1),
        
        # Numbers with different lengths
        ("SCIENTIFIC", r"\d+[eE][+-]?\d+", 1),
        ("FLOAT", r"\d+\.\d+", 1),
        ("INTEGER", r"\d+", 1),
        
        ("IDENTIFIER", r"[a-zA-Z][a-zA-Z0-9]*", 10),
    ]


def get_python_like_rules() -> List[Tuple[str, str, int]]:
    """
    Python-like language rules.
    """
    return [
        # Keywords
        ("DEF", r"def", 1),
        ("CLASS", r"class", 1),
        ("IF", r"if", 1),
        ("ELIF", r"elif", 1),
        ("ELSE", r"else", 1),
        ("FOR", r"for", 1),
        ("WHILE", r"while", 1),
        ("IMPORT", r"import", 1),
        ("FROM", r"from", 1),
        ("AS", r"as", 1),
        ("RETURN", r"return", 1),
        ("PASS", r"pass", 1),
        ("BREAK", r"break", 1),
        ("CONTINUE", r"continue", 1),
        ("AND", r"and", 1),
        ("OR", r"or", 1),
        ("NOT", r"not", 1),
        ("IN", r"in", 1),
        ("IS", r"is", 1),
        ("NONE", r"None", 1),
        ("TRUE", r"True", 1),
        ("FALSE", r"False", 1),
        
        # Identifiers
        ("IDENTIFIER", r"[a-zA-Z_][a-zA-Z0-9_]*", 10),
        
        # Numbers
        ("FLOAT", r"\d+\.\d+", 2),
        ("INTEGER", r"\d+", 3),
        
        # Strings
        ("TRIPLE_STRING", r'"""[^"]*"""', 1),
        ("STRING", r'"[^"]*"', 2),
        ("SINGLE_STRING", r"'[^']*'", 2),
        
        # Operators
        ("POWER", r"\*\*", 1),
        ("FLOOR_DIV", r"//", 1),
        ("EQUALS", r"==", 1),
        ("NOT_EQUALS", r"!=", 1),
        ("LESS_EQUAL", r"<=", 1),
        ("GREATER_EQUAL", r">=", 1),
        ("ASSIGN", r"=", 2),
        ("PLUS", r"\+", 2),
        ("MINUS", r"-", 2),
        ("MULTIPLY", r"\*", 2),
        ("DIVIDE", r"/", 2),
        ("MODULO", r"%", 2),
        ("LESS", r"<", 2),
        ("GREATER", r">", 2),
        
        # Punctuation
        ("COLON", r":", 5),
        ("SEMICOLON", r";", 5),
        ("COMMA", r",", 5),
        ("DOT", r"\.", 5),
        ("LPAREN", r"\(", 5),
        ("RPAREN", r"\)", 5),
        ("LBRACKET", r"\[", 5),
        ("RBRACKET", r"\]", 5),
        ("LBRACE", r"\{", 5),
        ("RBRACE", r"\}", 5),
    ]


def get_example_texts() -> Dict[str, str]:
    """Get example texts for testing different scenarios."""
    return {
        "basic_c": "if (x == 42) { return x + 1; }",
        "conflict_demo": "if identifier ++ += // comment",
        "maximal_munch": "+++ interface 123.45e-6",
        "python_like": 'def hello(): return "Hello, World!"',
        "keyword_vs_id": "if ifx interface int integer",
        "number_formats": "123 123.45 123. .45 123e4 123.45e-6",
        "operator_conflicts": "+ ++ +++ = == / // /* */",
        "edge_cases": "a aa aaa if iff ifff",
    }


def get_rule_set(name: str) -> List[Tuple[str, str, int]]:
    """Get a rule set by name."""
    rule_sets = {
        "basic_c": get_basic_c_rules,
        "conflict_demo": get_conflict_demo_rules,
        "maximal_munch": get_maximal_munch_demo_rules,
        "python_like": get_python_like_rules,
    }
    
    if name not in rule_sets:
        available = ", ".join(rule_sets.keys())
        raise ValueError(f"Unknown rule set '{name}'. Available: {available}")
    
    return rule_sets[name]()


def list_available_examples() -> Dict[str, Dict[str, str]]:
    """List all available examples with descriptions."""
    return {
        "rule_sets": {
            "basic_c": "Basic C-like language with keywords, identifiers, and operators",
            "conflict_demo": "Rules specifically designed to show conflicts",
            "maximal_munch": "Rules demonstrating longest-match behavior",
            "python_like": "Python-like language tokens",
        },
        "test_texts": {
            "basic_c": "Simple C-like code: if statement with arithmetic",
            "conflict_demo": "Text that triggers multiple rule conflicts",
            "maximal_munch": "Text showing longest-match selection",
            "python_like": "Simple Python function definition",
            "keyword_vs_id": "Keywords vs similar identifiers",
            "number_formats": "Various number formats and edge cases",
            "operator_conflicts": "Operators with overlapping patterns",
            "edge_cases": "Edge cases for identifier/keyword conflicts",
        }
    }