"""
Command-line interface for the Longest-Match & Priority Debugger.
"""

import argparse
import sys
from typing import List, Tuple, Optional

from lexer_debugger import LongestMatchDebugger
from formatter import DebuggerFormatter
from examples import get_rule_set, get_example_texts, list_available_examples


def create_parser() -> argparse.ArgumentParser:
    """Create the command-line argument parser."""
    parser = argparse.ArgumentParser(
        description="Longest-Match & Priority Debugger - Visualize lexer behavior",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --example basic_c
  %(prog)s --rules basic_c --text "if (x == 42) return x;"
  %(prog)s --list-examples
  %(prog)s --custom-rules "KEYWORD,if,1" "ID,[a-z]+,10" --text "if identifier"
  %(prog)s --file input.txt --rules python_like
        """
    )
    
    # Input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "--text", "-t",
        help="Text to tokenize"
    )
    input_group.add_argument(
        "--file", "-f",
        help="File containing text to tokenize"
    )
    input_group.add_argument(
        "--example", "-e",
        help="Use a predefined example (run --list-examples to see options)"
    )
    input_group.add_argument(
        "--list-examples", "-l",
        action="store_true",
        help="List all available examples and exit"
    )
    
    # Rule options
    rules_group = parser.add_mutually_exclusive_group()
    rules_group.add_argument(
        "--rules", "-r",
        help="Use a predefined rule set (basic_c, conflict_demo, maximal_munch, python_like)"
    )
    rules_group.add_argument(
        "--custom-rules", "-c",
        nargs="+",
        help="Custom rules in format 'name,pattern,priority' (e.g., 'IF,if,1' 'ID,[a-z]+,10')"
    )
    rules_group.add_argument(
        "--rules-file",
        help="File containing rules (one per line: name,pattern,priority)"
    )
    
    # Output options
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output"
    )
    parser.add_argument(
        "--summary-only", "-s",
        action="store_true",
        help="Show only token summary, skip detailed trace"
    )
    parser.add_argument(
        "--conflicts-only",
        action="store_true",
        help="Show only conflicts summary"
    )
    parser.add_argument(
        "--output", "-o",
        help="Output file (default: stdout)"
    )
    
    return parser


def parse_custom_rules(custom_rules: List[str]) -> List[Tuple[str, str, int]]:
    """Parse custom rules from command line arguments."""
    rules = []
    for rule_str in custom_rules:
        parts = rule_str.split(',')
        if len(parts) != 3:
            raise ValueError(f"Invalid rule format: '{rule_str}'. Expected 'name,pattern,priority'")
        
        name, pattern, priority_str = parts
        try:
            priority = int(priority_str)
        except ValueError:
            raise ValueError(f"Invalid priority '{priority_str}' in rule '{rule_str}'. Must be an integer.")
        
        rules.append((name.strip(), pattern.strip(), priority))
    
    return rules


def load_rules_from_file(filename: str) -> List[Tuple[str, str, int]]:
    """Load rules from a file."""
    rules = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split(',')
                if len(parts) != 3:
                    raise ValueError(f"Line {line_num}: Invalid format. Expected 'name,pattern,priority'")
                
                name, pattern, priority_str = parts
                try:
                    priority = int(priority_str)
                except ValueError:
                    raise ValueError(f"Line {line_num}: Invalid priority '{priority_str}'. Must be an integer.")
                
                rules.append((name.strip(), pattern.strip(), priority))
    
    except FileNotFoundError:
        raise ValueError(f"Rules file not found: {filename}")
    except IOError as e:
        raise ValueError(f"Error reading rules file: {e}")
    
    return rules


def load_text_from_file(filename: str) -> str:
    """Load text from a file."""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        raise ValueError(f"Text file not found: {filename}")
    except IOError as e:
        raise ValueError(f"Error reading text file: {e}")


def list_examples():
    """Print all available examples."""
    examples = list_available_examples()
    
    print("Available Rule Sets:")
    print("=" * 50)
    for name, desc in examples["rule_sets"].items():
        print(f"  {name:<15} - {desc}")
    
    print("\nAvailable Test Texts:")
    print("=" * 50)
    for name, desc in examples["test_texts"].items():
        print(f"  {name:<15} - {desc}")
    
    print("\nExample usage:")
    print("  python main.py --example basic_c")
    print("  python main.py --rules conflict_demo --text 'if identifier ++'")


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    # Handle list examples
    if args.list_examples:
        list_examples()
        return 0
    
    # Determine input text
    text = None
    if args.text:
        text = args.text
    elif args.file:
        try:
            text = load_text_from_file(args.file)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    elif args.example:
        example_texts = get_example_texts()
        if args.example not in example_texts:
            available = ", ".join(example_texts.keys())
            print(f"Error: Unknown example '{args.example}'. Available: {available}", file=sys.stderr)
            return 1
        text = example_texts[args.example]
    
    # Determine rules
    rules = None
    if args.example:
        # For examples, try to use a matching rule set, or default to basic_c
        rule_set_name = args.example if args.example in ["basic_c", "conflict_demo", "maximal_munch", "python_like"] else "basic_c"
        try:
            rules = get_rule_set(rule_set_name)
        except ValueError:
            rules = get_rule_set("basic_c")
    elif args.rules:
        try:
            rules = get_rule_set(args.rules)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    elif args.custom_rules:
        try:
            rules = parse_custom_rules(args.custom_rules)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    elif args.rules_file:
        try:
            rules = load_rules_from_file(args.rules_file)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    else:
        print("Error: Must specify rules using --rules, --custom-rules, --rules-file, or use --example", file=sys.stderr)
        return 1
    
    # Create debugger and run analysis
    try:
        debugger = LongestMatchDebugger(rules)
        tokens, trace = debugger.tokenize_with_trace(text)
        
        # Create formatter
        formatter = DebuggerFormatter(use_colors=not args.no_color)
        
        # Generate output
        if args.conflicts_only:
            output = formatter.format_conflicts_summary(trace)
        elif args.summary_only:
            output = formatter.format_rules_table(debugger) + "\n" + formatter.format_tokens_summary(tokens)
        else:
            output = formatter.format_full_report(debugger, text, tokens, trace)
        
        # Write output
        if args.output:
            try:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(output)
                print(f"Output written to {args.output}")
            except IOError as e:
                print(f"Error writing to output file: {e}", file=sys.stderr)
                return 1
        else:
            print(output)
    
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())