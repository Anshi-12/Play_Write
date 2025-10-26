"""
Simple Longest-Match & Priority Debugger - Streamlit Web App
Clean interface for visualizing lexer behavior.
"""

import streamlit as st
import pandas as pd
import re
from typing import List, Dict, Any, Tuple, Optional

# Import our existing modules
from lexer_debugger import LongestMatchDebugger, Token, PositionTrace, RuleMatch
from examples import get_rule_set, get_example_texts, list_available_examples

# Page configuration
st.set_page_config(
    page_title="Lexer Debugger",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

def initialize_session_state():
    """Initialize session state variables."""
    if 'rules' not in st.session_state:
        st.session_state.rules = []
    if 'input_text' not in st.session_state:
        st.session_state.input_text = ""
    if 'tokens' not in st.session_state:
        st.session_state.tokens = []
    if 'trace' not in st.session_state:
        st.session_state.trace = []

def main():
    """Main application function."""
    initialize_session_state()
    
    # Header
    st.title("🔍 Lexer Debugger")
    st.markdown("Visual debugging for longest-match lexers with priority handling")
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Load example rules
        available_examples = list_available_examples()
        rule_sets = list(available_examples["rule_sets"].keys())
        
        selected_ruleset = st.selectbox("Choose Rule Set:", rule_sets)
        
        if st.button("Load Rules"):
            try:
                rules = get_rule_set(selected_ruleset)
                st.session_state.rules = rules
                st.success(f"Loaded {len(rules)} rules")
                st.rerun()
            except Exception as e:
                st.error(f"Error: {e}")
        
        # Load example text
        example_texts = get_example_texts()
        text_examples = list(example_texts.keys())
        
        selected_text = st.selectbox("Choose Example Text:", text_examples)
        
        if st.button("Load Text"):
            st.session_state.input_text = example_texts[selected_text]
            st.success("Text loaded!")
            st.rerun()
        
        # Show current rules
        if st.session_state.rules:
            st.markdown("### Current Rules")
            for i, (name, pattern, priority) in enumerate(st.session_state.rules):
                st.markdown(f"**{name}** (P:{priority}): `{pattern}`")
    
    # Main content
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.header("📝 Input")
        
        # Text input
        text = st.text_area(
            "Enter text to analyze:",
            value=st.session_state.input_text,
            height=200
        )
        st.session_state.input_text = text
        
        # Analyze button
        if st.button("🚀 Analyze", type="primary"):
            if not st.session_state.rules:
                st.error("Please load some rules first!")
            elif not text.strip():
                st.error("Please enter some text!")
            else:
                with st.spinner("Analyzing..."):
                    try:
                        debugger = LongestMatchDebugger(st.session_state.rules)
                        tokens, trace = debugger.tokenize_with_trace(text)
                        
                        st.session_state.tokens = tokens
                        st.session_state.trace = trace
                        
                        st.success("Analysis complete!")
                        st.rerun()
                        
                    except Exception as e:
                        st.error(f"Analysis failed: {e}")
    
    with col2:
        st.header("📊 Results")
        
        if st.session_state.tokens:
            # Tokens table
            tokens_data = []
            for i, token in enumerate(st.session_state.tokens):
                tokens_data.append({
                    'Index': i,
                    'Type': token.type,
                    'Value': token.value,
                    'Start': token.start,
                    'End': token.end,
                    'Length': len(token.value)
                })
            
            df = pd.DataFrame(tokens_data)
            st.dataframe(df, use_container_width=True)
            
            # Statistics
            st.markdown("### 📈 Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Tokens", len(st.session_state.tokens))
            
            with col2:
                conflicts = sum(1 for entry in st.session_state.trace if entry.conflicts)
                st.metric("Conflicts", conflicts)
            
            with col3:
                total_chars = len(st.session_state.input_text)
                tokenized_chars = sum(len(token.value) for token in st.session_state.tokens)
                coverage = (tokenized_chars / total_chars * 100) if total_chars > 0 else 0
                st.metric("Coverage", f"{coverage:.1f}%")
            
            # Conflicts details
            if any(entry.conflicts for entry in st.session_state.trace):
                st.markdown("### ⚠️ Conflicts")
                for entry in st.session_state.trace:
                    if entry.conflicts:
                        st.warning(f"Position {entry.position}: {', '.join(f'{r1} vs {r2}' for r1, r2 in entry.conflicts)}")
        
        else:
            st.info("👈 Configure rules and analyze text to see results")

if __name__ == "__main__":
    main()