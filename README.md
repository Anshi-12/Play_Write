# Longest-Match & Priority Debugger (lite)

A tool to visualize lexer behavior showing **maximal munch** (longest match) and **token conflicts** with clear, colorful output. Perfect for understanding how real lexers work and debugging tokenization issues.

## 🌟 Features

- **Real Lexer Behavior**: Shows how longest-match and priority rules work in practice
- **Conflict Detection**: Highlights when multiple rules match the same text (e.g., "ID vs IF")
- **Colorful Output**: Clear, readable traces with syntax highlighting
- **Preloaded Examples**: Ready-to-use rule sets for common programming languages
- **Flexible Input**: Command-line interface, custom rules, or predefined examples
- **Detailed Traces**: Shows exactly which rules matched at each position

## 🚀 Quick Start

### Basic Usage

```bash
# Run a predefined example
python main.py --example basic_c

# List all available examples
python main.py --list-examples

# Use custom text with predefined rules
python main.py --rules conflict_demo --text "if identifier ++"

# Create custom rules
python main.py --custom-rules "IF,if,1" "ID,[a-z]+,10" --text "if identifier"
```

### Example Output

The debugger shows:
1. **Rules Table**: All lexer rules with priorities
2. **Tokens Found**: Final tokenization results
3. **Conflicts Summary**: Where multiple rules matched
4. **Detailed Trace**: Step-by-step analysis of each position

```
════════════════════════════════════════════════════════════════════════════════
LEXER RULES
════════════════════════════════════════════════════════════════════════════════
#   PRIORITY NAME            PATTERN
--------------------------------------------------------------------------------
0   1        IF               if
1   10       IDENTIFIER       [a-zA-Z][a-zA-Z0-9]*
2   1        INCREMENT        \+\+
3   2        PLUS             \+

POSITION 0: 'i'
  Possible matches:
    • IF: 'if' (len=2, pri=1) ← SELECTED
    • IDENTIFIER: 'if' (len=2, pri=10)
  ⚠️  CONFLICTS DETECTED:
    - IF vs IDENTIFIER
```

## 📋 Command Line Options

```bash
# Input options (choose one)
--text "code"           # Tokenize this text
--file input.txt        # Read text from file
--example basic_c       # Use predefined example
--list-examples         # Show all examples

# Rule options (choose one)
--rules basic_c         # Use predefined rule set
--custom-rules "A,a,1"  # Define custom rules
--rules-file rules.txt  # Load rules from file

# Output options
--summary-only          # Show only tokens, skip trace
--conflicts-only        # Show only conflicts
--no-color             # Disable colored output
--output file.txt      # Save to file
```

## 🎯 Key Concepts Demonstrated

### 1. Longest Match (Maximal Munch)
When multiple rules match, the **longest** match wins:
```
Input: "+++"
Rules: LONG_OP(\+\+\+), INCREMENT(\+\+), PLUS(\+)
Result: LONG_OP wins (3 chars > 2 chars > 1 char)
```

### 2. Priority Resolution
When matches have equal length, **priority** decides (lower number = higher priority):
```
Input: "if"
Rules: IF(if, pri=1), IDENTIFIER([a-z]+, pri=10)  
Result: IF wins (priority 1 < priority 10)
```

### 3. Conflict Detection
Shows when multiple rules could match the same text:
```
⚠️  CONFLICTS DETECTED:
  - IF vs IDENTIFIER (both match "if")
```

## 📚 Predefined Examples

### Rule Sets
- **basic_c**: C-like language (keywords, operators, identifiers)
- **conflict_demo**: Rules designed to show conflicts
- **maximal_munch**: Demonstrates longest-match behavior  
- **python_like**: Python-style tokens

### Test Texts
- **basic_c**: `if (x == 42) { return x + 1; }`
- **conflict_demo**: `if identifier ++ += // comment`
- **maximal_munch**: `+++ interface 123.45e-6`
- **keyword_vs_id**: `if ifx interface int integer`

## 🔧 File Structure

```
lexer_debugger/
├── lexer_debugger.py  # Core tokenization engine
├── formatter.py       # Colorful output formatting
├── examples.py        # Predefined rule sets and test cases
├── main.py           # Command-line interface
├── test_debugger.py  # Test suite and demonstrations
└── README.md         # This file
```

## 🧪 Testing

Run the test suite to verify everything works:

```bash
python test_debugger.py
```

This will run tests and show a demonstration of the debugger in action.

## 💡 Use Cases

### Learning Compiler Design
- Understand how lexical analysis works
- See maximal munch in action
- Learn about token priority and conflict resolution

### Debugging Lexers
- Identify why certain text isn't tokenizing as expected
- Find conflicts between token patterns
- Verify longest-match behavior

### Teaching
- Visual demonstrations of lexer concepts
- Interactive examples for students
- Clear traces showing decision-making process

## 🎨 Example Scenarios

### Scenario 1: Keyword vs Identifier Conflict
```bash
python main.py --custom-rules "IF,if,1" "ID,[a-z]+,10" --text "if ifx"
```
Shows how "if" matches both IF and ID rules, but IF wins due to higher priority.

### Scenario 2: Maximal Munch
```bash
python main.py --custom-rules "LONG,\+\+\+" "INC,\+\+" "PLUS,\+" --text "+++"
```
Demonstrates how the longest pattern (+++) beats shorter ones (++ or +).

### Scenario 3: Number Format Conflicts
```bash
python main.py --custom-rules "FLOAT,\d+\.\d+" "INT,\d+" "DOT,\." --text "123.45"
```
Shows how "123.45" could be INT+DOT+INT but FLOAT wins due to longest match.

## 🚀 What Makes This Great

### ✅ **Why it looks great:**
- **Real lexer behavior**: Shows actual maximal munch algorithm
- **Clear visualization**: Colorful, step-by-step traces
- **Practical examples**: Real programming language patterns
- **Conflict highlighting**: Makes problems visible

### ✅ **Why it's achievable:**
- **Table-driven approach**: Simple rule matching with regex
- **No complex state machines**: Uses Python's built-in regex engine
- **Focused scope**: Just tokenization, no parsing
- **1-2 day implementation**: Core functionality complete

### 🎯 **"Practical compiler" feel:**
- Uses real lexer terminology (tokens, conflicts, priorities)
- Demonstrates actual techniques used in compiler construction
- Shows common problems (keyword/identifier conflicts)
- Provides debugging workflow similar to real compiler tools

## 🏆 Wow Factor Potential

Add these features for extra impact:
- **Web interface**: Upload rules and text, see interactive results
- **Export reports**: Generate PDF/HTML reports of tokenization analysis  
- **Rule validation**: Warn about unreachable rules or poor priorities
- **Performance metrics**: Show tokenization speed and rule usage stats
- **Grammar integration**: Connect to simple parser for full pipeline demo

---

**Perfect for**: Compiler courses, lexer debugging, understanding tokenization, teaching maximal munch behavior.