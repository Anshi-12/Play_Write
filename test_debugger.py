"""
Test script for the Longest-Match & Priority Debugger.
Run this to verify the debugger works correctly.
"""

import sys
import os

# Add the current directory to path so we can import our modules
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from lexer_debugger import LongestMatchDebugger
from formatter import DebuggerFormatter
from examples import get_rule_set, get_example_texts


def test_basic_functionality():
    """Test basic debugger functionality."""
    print("🧪 Testing basic functionality...")
    
    # Create simple rules
    rules = [
        ("IF", r"if", 1),
        ("IDENTIFIER", r"[a-zA-Z][a-zA-Z0-9]*", 10),
        ("NUMBER", r"\d+", 5),
        ("PLUS", r"\+", 5),
    ]
    
    # Create debugger
    debugger = LongestMatchDebugger(rules)
    
    # Test tokenization
    text = "if x 42 +"
    tokens, trace = debugger.tokenize_with_trace(text)
    
    # Verify results
    assert len(tokens) == 4, f"Expected 4 tokens, got {len(tokens)}"
    assert tokens[0].type == "IF", f"Expected IF token, got {tokens[0].type}"
    assert tokens[1].type == "IDENTIFIER", f"Expected IDENTIFIER token, got {tokens[1].type}"
    assert tokens[2].type == "NUMBER", f"Expected NUMBER token, got {tokens[2].type}"
    assert tokens[3].type == "PLUS", f"Expected PLUS token, got {tokens[3].type}"
    
    print("✅ Basic functionality test passed!")


def test_conflict_detection():
    """Test conflict detection between keywords and identifiers."""
    print("\n🧪 Testing conflict detection...")
    
    rules = [
        ("IF", r"if", 1),
        ("IDENTIFIER", r"[a-zA-Z][a-zA-Z0-9]*", 10),
    ]
    
    debugger = LongestMatchDebugger(rules)
    text = "if ifx"
    tokens, trace = debugger.tokenize_with_trace(text)
    
    # Should find conflict at position 0 (both IF and IDENTIFIER match "if")
    conflicts_found = any(entry.conflicts for entry in trace)
    assert conflicts_found, "Expected to find conflicts but none were detected"
    
    # IF should win due to higher priority
    assert tokens[0].type == "IF", f"Expected IF to win conflict, got {tokens[0].type}"
    
    print("✅ Conflict detection test passed!")


def test_maximal_munch():
    """Test maximal munch (longest match) behavior."""
    print("\n🧪 Testing maximal munch...")
    
    rules = [
        ("INCREMENT", r"\+\+", 1),
        ("PLUS", r"\+", 2),
    ]
    
    debugger = LongestMatchDebugger(rules)
    text = "++"
    tokens, trace = debugger.tokenize_with_trace(text)
    
    # Should choose INCREMENT (longer match) over PLUS
    assert len(tokens) == 1, f"Expected 1 token, got {len(tokens)}"
    assert tokens[0].type == "INCREMENT", f"Expected INCREMENT (longest match), got {tokens[0].type}"
    
    print("✅ Maximal munch test passed!")


def test_formatter_output():
    """Test that formatter produces output without errors."""
    print("\n🧪 Testing formatter output...")
    
    rules = get_rule_set("conflict_demo")
    debugger = LongestMatchDebugger(rules)
    text = get_example_texts()["conflict_demo"]
    
    tokens, trace = debugger.tokenize_with_trace(text)
    formatter = DebuggerFormatter(use_colors=False)  # Disable colors for testing
    
    # Test that all formatter methods work
    rules_output = formatter.format_rules_table(debugger)
    tokens_output = formatter.format_tokens_summary(tokens)
    conflicts_output = formatter.format_conflicts_summary(trace)
    trace_output = formatter.format_detailed_trace(text, trace)
    full_report = formatter.format_full_report(debugger, text, tokens, trace)
    
    # Basic sanity checks
    assert len(rules_output) > 0, "Rules output should not be empty"
    assert len(tokens_output) > 0, "Tokens output should not be empty"
    assert len(conflicts_output) > 0, "Conflicts output should not be empty"
    assert len(trace_output) > 0, "Trace output should not be empty"
    assert len(full_report) > 0, "Full report should not be empty"
    
    print("✅ Formatter output test passed!")


def run_demo():
    """Run a demonstration showing the debugger in action."""
    print("\n🎯 DEMONSTRATION: Longest-Match & Priority Debugger")
    print("=" * 60)
    
    # Use conflict demo rules to show interesting behavior
    rules = get_rule_set("conflict_demo")
    debugger = LongestMatchDebugger(rules)
    
    # Use a text that shows conflicts and maximal munch
    text = "if identifier ++ = == //"
    
    tokens, trace = debugger.tokenize_with_trace(text)
    formatter = DebuggerFormatter(use_colors=True)
    
    # Show the full report
    report = formatter.format_full_report(debugger, text, tokens, trace)
    print(report)


def main():
    """Run all tests and demonstrations."""
    print("🚀 Longest-Match & Priority Debugger Test Suite")
    print("=" * 50)
    
    try:
        test_basic_functionality()
        test_conflict_detection()
        test_maximal_munch()
        test_formatter_output()
        
        print("\n🎉 All tests passed!")
        
        run_demo()
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        return 1
    except Exception as e:
        print(f"\n💥 Unexpected error: {e}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())