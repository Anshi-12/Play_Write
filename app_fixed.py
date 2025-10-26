"""
Longest-Match & Priority Debugger - Enhanced Streamlit Web Application (Fixed)
Beautiful web interface for visualizing lexer behavior with maximal munch and conflict detection.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import re
import json
from io import StringIO
from typing import List, Dict, Any, Tuple, Optional

# Import our existing modules
from lexer_debugger import LongestMatchDebugger, Token, PositionTrace, RuleMatch
from examples import get_rule_set, get_example_texts, list_available_examples
from config import (
    APP_CONFIG, get_token_colors, get_ui_message, apply_custom_styling
)

# Page configuration
st.set_page_config(
    page_title=APP_CONFIG["title"],
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styling
apply_custom_styling()

def initialize_session_state():
    """Initialize session state variables."""
    defaults = {
        'rules': [],
        'debugger': None,
        'tokens': [],
        'trace': [],
        'input_text': "",
        'current_theme': "default",
        'show_advanced_viz': True
    }
    
    for key, default_value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = default_value

def create_token_color_map() -> Dict[str, str]:
    """Create a color mapping for different token types."""
    return get_token_colors(st.session_state.current_theme)

def render_header():
    """Render the main application header."""
    st.markdown(
        f'''
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 2rem;
            border-radius: 20px;
            margin-bottom: 2rem;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            position: relative;
            overflow: hidden;
        ">
            <div style="
                position: absolute;
                top: -50%;
                right: -20%;
                width: 200px;
                height: 200px;
                background: rgba(255,255,255,0.1);
                border-radius: 50%;
                transform: rotate(45deg);
            "></div>
            <h1 style="
                color: white;
                font-size: 3rem;
                margin: 0;
                text-align: center;
                font-weight: 800;
                letter-spacing: -2px;
                text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
            ">{APP_CONFIG["title"]}</h1>
            <p style="
                color: rgba(255,255,255,0.9);
                text-align: center;
                font-size: 1.2rem;
                margin: 1rem 0 0 0;
                font-weight: 300;
            ">{APP_CONFIG["subtitle"]}</p>
        </div>
        ''',
        unsafe_allow_html=True
    )

def render_sidebar():
    """Render the sidebar with configuration options."""
    with st.sidebar:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(45deg, #ff6b6b, #feca57);
                padding: 1.5rem;
                border-radius: 15px;
                margin-bottom: 1.5rem;
                text-align: center;
            ">
                <h2 style="
                    color: white;
                    margin: 0;
                    font-size: 1.5rem;
                    font-weight: 700;
                    text-shadow: 1px 1px 2px rgba(0,0,0,0.3);
                ">⚡ Control Center</h2>
            </div>
            ''',
            unsafe_allow_html=True
        )
        
        # Mode selection with custom styling
        st.markdown(
            '''
            <style>
            .stSelectbox > div > div {
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                border-radius: 10px;
                border: none;
            }
            </style>
            ''',
            unsafe_allow_html=True
        )
        
        mode = st.selectbox(
            "🎯 Choose Your Path",
            ["🚀 Rocket Launch", "🎨 Creative Studio", "📚 Knowledge Vault"],
            help="Select your preferred configuration method"
        )
        
        st.markdown(
            '<div style="height: 20px; background: linear-gradient(90deg, #ff7675, #fd79a8, #fdcb6e, #6c5ce7); border-radius: 10px; margin: 1rem 0;"></div>',
            unsafe_allow_html=True
        )
        
        if mode == "🚀 Rocket Launch":
            render_quick_start_config()
        elif mode == "🎨 Creative Studio":
            render_custom_rules_config()
        elif mode == "📚 Knowledge Vault":
            render_examples_gallery()
        
        return mode

def render_quick_start_config():
    """Render quick start configuration."""
    st.markdown("### 🎯 Quick Start")
    
    # Predefined rule sets
    available_examples = list_available_examples()
    rule_sets = list(available_examples["rule_sets"].keys())
    
    selected_ruleset = st.selectbox(
        "Choose Rule Set",
        rule_sets,
        format_func=lambda x: f"{x} - {available_examples['rule_sets'][x]}"
    )
    
    # Load rules
    if st.button("🔄 Load Rules", type="primary"):
        try:
            rules = get_rule_set(selected_ruleset)
            st.session_state.rules = rules
            st.success(f"✅ Loaded {len(rules)} rules from '{selected_ruleset}'")
            st.rerun()
        except Exception as e:
            st.error(f"❌ Error loading rules: {e}")
    
    # Quick text examples
    st.markdown("### 📝 Quick Text Examples")
    example_texts = get_example_texts()
    text_examples = list(example_texts.keys())
    
    selected_text = st.selectbox("Choose Example Text", text_examples)
    
    if st.button("📋 Load Text"):
        st.session_state.input_text = example_texts[selected_text]
        st.success("✅ Text loaded!")
        st.rerun()

def render_custom_rules_config():
    """Render custom rules configuration."""
    st.markdown("### 🎨 Custom Rules Builder")
    
    # Rule input form
    with st.form("add_rule_form"):
        rule_name = st.text_input("Rule Name", placeholder="e.g., IF")
        rule_pattern = st.text_input("Regex Pattern", placeholder="e.g., if")
        rule_priority = st.number_input("Priority", min_value=1, max_value=100, value=1)
        
        submitted = st.form_submit_button("➕ Add Rule", type="primary")
        
        if submitted and rule_name and rule_pattern:
            try:
                # Validate regex
                re.compile(rule_pattern)
                
                # Add to session state
                new_rule = (rule_name, rule_pattern, rule_priority)
                st.session_state.rules.append(new_rule)
                st.success(f"✅ Added rule: {rule_name}")
                st.rerun()
                
            except re.error as e:
                st.error(f"❌ Invalid regex pattern: {e}")
    
    # Display current rules
    if st.session_state.rules:
        st.markdown("### 📋 Current Rules")
        
        for idx, (name, pattern, priority) in enumerate(st.session_state.rules):
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.markdown(
                    f'<div class="rule-card">'
                    f'<strong>{name}</strong> (Priority: {priority})<br>'
                    f'<code>{pattern}</code>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            
            with col2:
                if st.button("🗑️", key=f"delete_{idx}", help="Delete rule"):
                    st.session_state.rules.pop(idx)
                    st.rerun()
        
        if st.button("🗑️ Clear All Rules", type="secondary"):
            st.session_state.rules = []
            st.rerun()

def render_examples_gallery():
    """Render examples gallery."""
    st.markdown("### 📚 Examples Gallery")
    
    examples = list_available_examples()
    
    # Rule sets
    st.markdown("#### 🔧 Rule Sets")
    for name, desc in examples["rule_sets"].items():
        if st.button(f"📖 {name}", key=f"ruleset_{name}"):
            rules = get_rule_set(name)
            st.session_state.rules = rules
            st.success(f"✅ Loaded {len(rules)} rules from '{name}'")
            st.rerun()
    
    # Test texts
    st.markdown("#### 📝 Test Texts")
    test_texts = get_example_texts()
    for name, text in test_texts.items():
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"**{name}**: `{text[:50]}{'...' if len(text) > 50 else ''}`")
        with col2:
            if st.button("📋", key=f"text_{name}", help="Load text"):
                st.session_state.input_text = text
                st.success("✅ Text loaded!")
                st.rerun()

def render_text_input():
    """Render the text input section."""
    st.markdown('<div class="sub-header">📝 Input Text</div>', unsafe_allow_html=True)
    
    # Text input
    text = st.text_area(
        "Enter text to tokenize:",
        value=st.session_state.input_text,
        height=100,
        placeholder="Type or paste your text here...",
        help="Enter the text you want to analyze with the lexer"
    )
    
    st.session_state.input_text = text
    
    # File upload option
    uploaded_file = st.file_uploader(
        "Or upload a text file",
        type=['txt', 'py', 'js', 'c', 'cpp', 'java'],
        help="Upload a source code file to analyze"
    )
    
    if uploaded_file is not None:
        content = str(uploaded_file.read(), "utf-8")
        st.session_state.input_text = content
        st.success(f"✅ Loaded {len(content)} characters from {uploaded_file.name}")
        st.rerun()

def create_tokens_visualization(tokens: List[Token]) -> go.Figure:
    """Create a beautiful visualization of tokens."""
    if not tokens:
        fig = go.Figure()
        fig.add_annotation(text="No tokens to display", x=0.5, y=0.5, showarrow=False)
        return fig
    
    color_map = create_token_color_map()
    
    fig = go.Figure()
    
    for i, token in enumerate(tokens):
        color = color_map.get(token.type.upper(), '#34495e')
        
        fig.add_trace(go.Bar(
            x=[token.end - token.start],
            y=[token.type],
            orientation='h',
            name=f"{token.type}: {token.value}",
            text=token.value,
            textposition='inside',
            marker_color=color,
            hovertemplate=f"<b>{token.type}</b><br>Value: {token.value}<br>Position: {token.start}-{token.end}<br>Length: {len(token.value)}<extra></extra>"
        ))
    
    fig.update_layout(
        title="🎯 Token Visualization",
        xaxis_title="Token Length",
        yaxis_title="Token Type",
        showlegend=False,
        height=max(400, len(tokens) * 40),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def render_analysis_results():
    """Render the detailed analysis results."""
    tokens = st.session_state.tokens
    trace = st.session_state.trace
    debugger = st.session_state.debugger
    
    # Metrics overview
    st.markdown('<div class="sub-header">📊 Analysis Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Modern metric cards with 3D effects
    metric_style = '''
    <style>
    .modern-metric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        color: white;
        box-shadow: 0 15px 35px rgba(102, 126, 234, 0.3);
        transform: perspective(1000px) rotateX(5deg);
        transition: all 0.3s ease;
        margin: 0.5rem;
        position: relative;
        overflow: hidden;
    }
    .modern-metric::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(255,255,255,0.1), transparent);
        transform: rotate(45deg);
        transition: all 0.6s ease;
    }
    .modern-metric:hover {
        transform: perspective(1000px) rotateX(0deg) translateY(-10px);
        box-shadow: 0 25px 50px rgba(102, 126, 234, 0.4);
    }
    .metric-number {
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
    }
    .metric-label {
        font-size: 1rem;
        opacity: 0.9;
        margin: 0.5rem 0 0 0;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    </style>
    '''
    st.markdown(metric_style, unsafe_allow_html=True)
    
    with col1:
        st.markdown(
            f'''
            <div class="modern-metric">
                <h3 class="metric-number">{len(tokens)}</h3>
                <p class="metric-label">🎯 Tokens Found</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    with col2:
        conflicts = sum(1 for entry in trace if entry.conflicts)
        gradient = "linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)" if conflicts > 0 else "linear-gradient(135deg, #00b894 0%, #00cec9 100%)"
        st.markdown(
            f'''
            <div class="modern-metric" style="background: {gradient}; box-shadow: 0 15px 35px rgba(255, 107, 107, 0.3);">
                <h3 class="metric-number">{conflicts}</h3>
                <p class="metric-label">⚡ Conflicts</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    with col3:
        total_chars = len(st.session_state.input_text)
        tokenized_chars = sum(len(token.value) for token in tokens)
        coverage = (tokenized_chars / total_chars * 100) if total_chars > 0 else 0
        st.markdown(
            f'''
            <div class="modern-metric" style="background: linear-gradient(135deg, #fd79a8 0%, #fdcb6e 100%); box-shadow: 0 15px 35px rgba(253, 121, 168, 0.3);">
                <h3 class="metric-number">{coverage:.1f}%</h3>
                <p class="metric-label">📊 Coverage</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    with col4:
        st.markdown(
            f'''
            <div class="modern-metric" style="background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%); box-shadow: 0 15px 35px rgba(108, 92, 231, 0.3);">
                <h3 class="metric-number">{len(debugger.rules)}</h3>
                <p class="metric-label">🔧 Rules Used</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["🎯 Tokens", "📋 Rules", "⚠️ Conflicts", "� Detailed Trace"])
    
    with tab1:
        render_tokens_tab(tokens)
    
    with tab2:
        render_rules_tab(debugger)
    
    with tab3:
        render_conflicts_tab(trace)
    
    with tab4:
        render_trace_tab(trace)

def render_tokens_tab(tokens: List[Token]):
    """Render the tokens analysis tab."""
    if not tokens:
        st.warning("No tokens found!")
        return
    
    # Token visualization
    fig = create_tokens_visualization(tokens)
    st.plotly_chart(fig, use_container_width=True, key="main_tokens_viz")
    
    # Tokens table
    st.markdown("### 📋 Tokens Table")
    
    tokens_data = []
    for i, token in enumerate(tokens):
        tokens_data.append({
            '#': i + 1,
            'Type': token.type,
            'Value': token.value,
            'Start': token.start,
            'End': token.end,
            'Length': len(token.value)
        })
    
    df = pd.DataFrame(tokens_data)
    st.dataframe(df, use_container_width=True)
    
    # Statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Token Type Distribution")
        type_counts = pd.Series([token.type for token in tokens]).value_counts()
        fig_pie = px.pie(
            values=type_counts.values, 
            names=type_counts.index, 
            title="Token Types"
        )
        st.plotly_chart(fig_pie, use_container_width=True, key="token_types_pie")
    
    with col2:
        st.markdown("### 📏 Token Length Distribution")
        lengths = [len(token.value) for token in tokens]
        fig_hist = px.histogram(x=lengths, title="Token Lengths", nbins=20)
        st.plotly_chart(fig_hist, use_container_width=True, key="token_lengths_hist")

def render_rules_tab(debugger):
    """Render the rules analysis tab."""
    st.markdown("### 🔧 Lexer Rules")
    
    rules_data = []
    for i, rule in enumerate(debugger.rules):
        rules_data.append({
            'Index': i,
            'Name': rule.name,
            'Pattern': rule.pattern,
            'Priority': rule.priority
        })
    
    df = pd.DataFrame(rules_data)
    st.dataframe(df, use_container_width=True)
    
    if st.session_state.tokens:
        st.markdown("### 📈 Rule Usage Statistics")
        
        rule_usage = {}
        for token in st.session_state.tokens:
            rule_name = debugger.rules[token.rule_index].name
            rule_usage[rule_name] = rule_usage.get(rule_name, 0) + 1
        
        if rule_usage:
            fig_usage = px.bar(
                x=list(rule_usage.keys()),
                y=list(rule_usage.values()),
                title="Rule Usage Count"
            )
            st.plotly_chart(fig_usage, use_container_width=True, key="rule_usage_chart")

def render_conflicts_tab(trace: List[PositionTrace]):
    """Render the conflicts analysis tab."""
    total_conflicts = sum(len(entry.conflicts) for entry in trace)
    conflict_positions = [entry.position for entry in trace if entry.conflicts]
    
    if total_conflicts == 0:
        st.markdown(
            '<div class="success-alert">'
            '✅ <strong>No conflicts detected!</strong><br>'
            'All token boundaries are unambiguous.'
            '</div>',
            unsafe_allow_html=True
        )
        return
    
    st.markdown(
        f'<div class="conflict-alert">'
        f'⚠️ <strong>{total_conflicts} conflicts detected</strong><br>'
        f'Found at {len(set(conflict_positions))} positions: {sorted(set(conflict_positions))}'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Detailed conflict list
    st.markdown("### 📋 Conflict Details")
    
    for entry in trace:
        if entry.conflicts:
            with st.expander(f"Position {entry.position}: '{entry.character}'"):
                st.write(f"**Character:** `{entry.character}`")
                st.write(f"**Position:** {entry.position}")
                
                st.write("**All matches at this position:**")
                for match in entry.all_matches:
                    selected = "← SELECTED" if entry.selected_match and match.rule_index == entry.selected_match.rule_index else ""
                    st.write(f"- **{match.rule_name}**: `{match.matched_text}` (length={match.match_length}, priority={match.priority}) {selected}")
                
                st.write("**Conflicts:**")
                for rule1, rule2 in entry.conflicts:
                    st.error(f"⚠️ {rule1} vs {rule2}")

def render_trace_tab(trace: List[PositionTrace]):
    """Render the detailed trace tab."""
    st.markdown("### 🔍 Step-by-Step Tokenization Trace")
    
    if not trace:
        st.warning("No trace data available!")
        return
    
    # Input text with position markers
    text = st.session_state.input_text
    st.markdown("#### 📝 Input Text with Position Markers")
    
    # Create ruler
    ruler1 = "".join(str(i // 10) if i % 10 == 0 and i > 0 else " " for i in range(len(text)))
    ruler2 = "".join(str(i % 10) for i in range(len(text)))
    
    st.markdown(
        f'<div class="token-display">'
        f'Text: {text}\n'
        f'      {ruler1}\n'
        f'      {ruler2}'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Filter options
    col1, col2 = st.columns(2)
    with col1:
        show_only_conflicts = st.checkbox("🔍 Show only positions with conflicts")
    with col2:
        show_only_matches = st.checkbox("🎯 Show only positions with matches", value=True)
    
    # Trace entries
    for entry in trace:
        # Apply filters
        if show_only_conflicts and not entry.conflicts:
            continue
        if show_only_matches and not entry.all_matches:
            continue
        
        with st.expander(
            f"Position {entry.position}: '{entry.character}'" + 
            (" ⚠️" if entry.conflicts else "") +
            (" ✅" if entry.selected_match else ""),
            expanded=bool(entry.conflicts)
        ):
            
            if entry.all_matches:
                st.write("**Possible matches:**")
                for match in entry.all_matches:
                    if entry.selected_match and match.rule_index == entry.selected_match.rule_index:
                        st.success(f"✅ **{match.rule_name}**: `{match.matched_text}` (len={match.match_length}, pri={match.priority}) 🎯 **SELECTED**")
                    else:
                        st.info(f"• **{match.rule_name}**: `{match.matched_text}` (len={match.match_length}, pri={match.priority})")
            else:
                st.warning("No matches found at this position")
            
            if entry.conflicts:
                st.markdown("**⚠️ Conflicts:**")
                for rule1, rule2 in entry.conflicts:
                    st.error(f"{rule1} vs {rule2}")

def render_results():
    """Render the analysis results."""
    if not st.session_state.rules:
        st.warning("⚠️ Please configure some lexer rules first!")
        return
    
    if not st.session_state.input_text.strip():
        st.warning("⚠️ Please enter some text to analyze!")
        return
    
    # Run analysis button
    if st.button("🚀 Analyze Text", type="primary", use_container_width=True):
        with st.spinner("🔍 Analyzing text..."):
            try:
                # Create debugger and run analysis
                debugger = LongestMatchDebugger(st.session_state.rules)
                tokens, trace = debugger.tokenize_with_trace(st.session_state.input_text)
                
                # Store results
                st.session_state.debugger = debugger
                st.session_state.tokens = tokens
                st.session_state.trace = trace
                
                st.success("✅ Analysis complete!")
                st.rerun()
                
            except Exception as e:
                st.error(f"❌ Analysis failed: {e}")

def main():
    """Main application function."""
    initialize_session_state()
    
    # Render header
    render_header()
    
    # Render sidebar
    mode = render_sidebar()
    
    # Main content area
    if st.session_state.tokens or st.session_state.trace:
        # Add New Analysis button with modern design
        st.markdown(
            '''
            <style>
            .new-analysis-btn {
                background: linear-gradient(135deg, #ff6b6b, #feca57);
                color: white;
                padding: 1rem 2rem;
                border-radius: 25px;
                border: none;
                font-size: 1.1rem;
                font-weight: 600;
                text-align: center;
                cursor: pointer;
                box-shadow: 0 10px 25px rgba(255, 107, 107, 0.3);
                transition: all 0.3s ease;
                margin: 1rem auto;
                display: block;
                width: fit-content;
            }
            .new-analysis-btn:hover {
                transform: translateY(-5px);
                box-shadow: 0 15px 35px rgba(255, 107, 107, 0.4);
            }
            </style>
            ''',
            unsafe_allow_html=True
        )
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("� Launch New Analysis", type="secondary", use_container_width=True):
                # Clear previous results
                st.session_state.tokens = []
                st.session_state.trace = []
                st.session_state.debugger = None
                st.success("✨ Ready for your next adventure!")
                st.rerun()
        
        st.markdown("---")
        
        # Full width for analysis results
        render_analysis_results()
    else:
        # Two column layout for setup
        col1, col2 = st.columns([2, 3])
        
        with col1:
            render_text_input()
            st.markdown("---")
            render_results()
        
        with col2:
            st.markdown(
                '<div style="text-align: center; padding: 4rem; color: #7f8c8d;">'
                '<h3>👋 Welcome to Lexer Debugger Pro!</h3>'
                '<p>Configure your rules and enter text to see beautiful lexer analysis</p>'
                '<ul style="text-align: left; display: inline-block;">'
                '<li>🚀 Choose Quick Start for predefined examples</li>'
                '<li>🎨 Use Custom Rules to build your own lexer</li>'
                '<li>📚 Browse Examples Gallery for inspiration</li>'
                '</ul>'
                '</div>',
                unsafe_allow_html=True
            )
    
    # Footer
    st.markdown("---")
    st.markdown(
        f'<div style="text-align: center; color: #7f8c8d; padding: 1rem;">'
        f'Made with ❤️ using Streamlit | {APP_CONFIG["title"]} v{APP_CONFIG["version"]}'
        f'</div>',
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()