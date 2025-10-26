"""
Longest-Match & Priority Debugger - Enhanced Streamlit Web Application
Beautiful web interface for visualizing lexer behavior with maximal munch and conflict detection.
Features: Interactive visualizations, animations, performance metrics, and advanced export options.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import re
import json
import base64
import time
from io import StringIO, BytesIO
from typing import List, Dict, Any, Tuple, Optional
import numpy as np

# Import our existing modules
from lexer_debugger import LongestMatchDebugger, Token, PositionTrace, RuleMatch
from examples import get_rule_set, get_example_texts, list_available_examples
from config import (
    APP_CONFIG, THEMES, TOKEN_COLORS, UI_MESSAGES, FEATURES, 
    CHART_CONFIG, get_theme, get_token_colors, get_performance_rating,
    validate_input_length, validate_rules_count, get_ui_message, apply_custom_styling
)

try:
    from advanced_visualizations import (
        create_advanced_token_timeline, create_rule_priority_matrix,
        create_conflict_heatmap, create_animated_tokenization,
        create_performance_metrics, render_performance_dashboard,
        create_interactive_text_highlighter
    )
    ADVANCED_VIZ_AVAILABLE = True
except ImportError:
    ADVANCED_VIZ_AVAILABLE = False

# Page configuration
st.set_page_config(
    page_title=APP_CONFIG["title"],
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': APP_CONFIG.get("docs_url", "#"),
        'Report a bug': APP_CONFIG.get("github_url", "#"),
        'About': f"{APP_CONFIG['title']} v{APP_CONFIG['version']} - {APP_CONFIG['subtitle']}"
    }
)

# Apply custom styling
apply_custom_styling()

# Custom styling is now handled by config.py

def initialize_session_state():
    """Initialize session state variables with enhanced features."""
    if 'rules' not in st.session_state:
        st.session_state.rules = []
    if 'debugger' not in st.session_state:
        st.session_state.debugger = None
    if 'tokens' not in st.session_state:
        st.session_state.tokens = []
    if 'trace' not in st.session_state:
        st.session_state.trace = []
    if 'input_text' not in st.session_state:
        st.session_state.input_text = ""
    if 'current_theme' not in st.session_state:
        st.session_state.current_theme = "default"
    if 'animation_speed' not in st.session_state:
        st.session_state.animation_speed = FEATURES["default_animation_speed"]
    if 'show_advanced_viz' not in st.session_state:
        st.session_state.show_advanced_viz = FEATURES["enable_advanced_charts"]
    if 'auto_analyze' not in st.session_state:
        st.session_state.auto_analyze = False
    if 'performance_metrics' not in st.session_state:
        st.session_state.performance_metrics = {}

def create_token_color_map() -> Dict[str, str]:
    """Create a color mapping for different token types using current theme."""
    return get_token_colors(st.session_state.current_theme)

def render_header():
    """Render the enhanced application header."""
    st.markdown(f'<div class="main-header">{APP_CONFIG["title"]}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div style="text-align: center; color: #7f8c8d; font-size: 1.2rem; margin-bottom: 2rem;">'
        f'{APP_CONFIG["subtitle"]}'
        f'</div>', 
        unsafe_allow_html=True
    )
    
    # Quick stats if analysis is available
    if st.session_state.tokens:
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("🎯 Tokens", len(st.session_state.tokens))
        with col2:
            conflicts = sum(1 for entry in st.session_state.trace if entry.conflicts)
            st.metric("⚠️ Conflicts", conflicts)
        with col3:
            st.metric("🔧 Rules", len(st.session_state.rules))
        with col4:
            coverage = st.session_state.performance_metrics.get('coverage_percentage', 0)
            st.metric("📊 Coverage", f"{coverage:.1f}%")

def render_sidebar():
    """Render the enhanced sidebar with configuration options."""
    with st.sidebar:
        st.markdown("## ⚙️ Configuration")
        
        # Theme selection
        theme_options = list(THEMES.keys())
        current_theme = st.selectbox(
            "🎨 Theme",
            theme_options,
            index=theme_options.index(st.session_state.current_theme),
            help="Choose your preferred color theme"
        )
        if current_theme != st.session_state.current_theme:
            st.session_state.current_theme = current_theme
            st.rerun()
        
        st.markdown("---")
        
        # Mode selection
        mode = st.selectbox(
            "🎯 Select Mode",
            ["🚀 Quick Start", "🎨 Custom Rules", "📚 Examples Gallery", "📊 Analytics", "🔧 Advanced"],
            help="Choose how you want to configure your lexer rules"
        )
        
        st.markdown("---")
        
        # Feature toggles
        st.markdown("### 🎛️ Features")
        st.session_state.show_advanced_viz = st.checkbox(
            "📈 Advanced Visualizations", 
            value=st.session_state.show_advanced_viz,
            help="Enable advanced charts and animations"
        )
        
        if FEATURES["enable_animations"]:
            enable_animations = st.checkbox(
                "🎬 Animations", 
                value=True,
                help="Enable animated tokenization process"
            )
            
            if enable_animations:
                st.session_state.animation_speed = st.slider(
                    "Animation Speed",
                    *FEATURES["animation_speed_range"],
                    st.session_state.animation_speed,
                    0.1,
                    help="Control animation playback speed"
                )
        
        st.session_state.auto_analyze = st.checkbox(
            "⚡ Auto-analyze", 
            value=st.session_state.auto_analyze,
            help="Automatically analyze when text or rules change"
        )
        
        st.markdown("---")
        
        if mode == "🚀 Quick Start":
            render_quick_start_config()
        elif mode == "🎨 Custom Rules":
            render_custom_rules_config()
        elif mode == "📚 Examples Gallery":
            render_examples_gallery()
        elif mode == "📊 Analytics":
            render_analytics_config()
        elif mode == "🔧 Advanced":
            render_advanced_config()
        
        # Performance indicators at bottom
        if st.session_state.performance_metrics:
            st.markdown("---")
            render_sidebar_performance()
        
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
        except Exception as e:
            st.error(f"❌ Error loading rules: {e}")
    
    # Quick text examples
    st.markdown("### 📝 Quick Text Examples")
    example_texts = get_example_texts()
    text_examples = list(example_texts.keys())
    
    selected_text = st.selectbox(
        "Choose Example Text",
        text_examples,
        format_func=lambda x: f"{x}"
    )
    
    if st.button("📋 Load Text"):
        st.session_state.input_text = example_texts[selected_text]
        st.success("✅ Text loaded!")

def render_custom_rules_config():
    """Render custom rules configuration."""
    st.markdown("### 🎨 Custom Rules Builder")
    
    # Rule input form
    with st.form("add_rule_form"):
        col1, col2, col3 = st.columns([2, 3, 1])
        
        with col1:
            rule_name = st.text_input("Rule Name", placeholder="e.g., IF")
        
        with col2:
            rule_pattern = st.text_input("Regex Pattern", placeholder="e.g., if")
        
        with col3:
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
        
        # Create editable dataframe
        rules_df = pd.DataFrame(st.session_state.rules, columns=["Name", "Pattern", "Priority"])
        rules_df.index.name = "Index"
        
        # Display with option to remove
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

def render_analytics_config():
    """Render analytics configuration options."""
    st.markdown("### 📊 Analytics Options")
    
    st.checkbox("🎯 Show detailed traces", value=True, key="show_traces")
    st.checkbox("⚠️ Highlight conflicts", value=True, key="highlight_conflicts")
    st.checkbox("📈 Show performance metrics", value=True, key="show_metrics")
    st.checkbox("🎨 Enable animations", value=True, key="enable_animations")
    
    st.markdown("### 🎨 Display Options")
    st.selectbox("Color Theme", ["Default", "Dark", "High Contrast", "Colorblind Friendly"])
    st.slider("Animation Speed", 0.5, 3.0, 1.0, 0.1)

def render_advanced_config():
    """Render advanced configuration options."""
    st.markdown("### 🔧 Advanced Settings")
    
    # Input validation settings
    st.markdown("#### Input Validation")
    max_length = st.number_input(
        "Max Input Length", 
        min_value=100, 
        max_value=50000, 
        value=FEATURES["max_input_length"],
        help="Maximum allowed input text length"
    )
    
    max_rules = st.number_input(
        "Max Rules", 
        min_value=10, 
        max_value=500, 
        value=FEATURES["max_rules"],
        help="Maximum number of lexer rules"
    )
    
    # Performance settings
    st.markdown("#### Performance")
    st.checkbox("Enable rule caching", value=True, help="Cache compiled regex patterns")
    st.checkbox("Parallel processing", value=False, help="Use parallel processing for large inputs")
    
    # Export settings
    st.markdown("#### Export Options")
    export_formats = st.multiselect(
        "Available Export Formats",
        ["TXT", "JSON", "CSV", "HTML", "PDF"],
        default=["TXT", "JSON"],
        help="Choose which export formats to enable"
    )
    
    include_metadata = st.checkbox("Include metadata in exports", value=True)
    include_visualizations = st.checkbox("Include charts in exports", value=False)

def render_sidebar_performance():
    """Render performance indicators in sidebar."""
    st.markdown("### 📊 Quick Stats")
    
    metrics = st.session_state.performance_metrics
    
    # Coverage indicator
    coverage = metrics.get('coverage_percentage', 0)
    rating, color = get_performance_rating('coverage', coverage)
    st.markdown(
        f'<div style="background: {color}; color: white; padding: 0.5rem; border-radius: 4px; margin: 0.25rem 0;">'
        f'Coverage: {coverage:.1f}% ({rating})'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Conflict indicator
    conflict_density = metrics.get('conflict_density', 0)
    rating, color = get_performance_rating('conflict_density', conflict_density)
    st.markdown(
        f'<div style="background: {color}; color: white; padding: 0.5rem; border-radius: 4px; margin: 0.25rem 0;">'
        f'Conflicts: {conflict_density:.1f}% ({rating})'
        f'</div>',
        unsafe_allow_html=True
    )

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

def create_tokens_visualization(tokens: List[Token]) -> go.Figure:
    """Create a beautiful visualization of tokens."""
    if not tokens:
        fig = go.Figure()
        fig.add_annotation(text="No tokens to display", x=0.5, y=0.5, showarrow=False)
        return fig
    
    # Create token timeline
    fig = go.Figure()
    
    color_map = create_token_color_map()
    
    for i, token in enumerate(tokens):
        color = color_map.get(token.type.upper(), '#34495e')
        
        # Add token bar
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

def create_conflict_chart(trace: List[PositionTrace]) -> go.Figure:
    """Create a chart showing conflicts."""
    conflict_data = []
    
    for entry in trace:
        if entry.conflicts:
            for rule1, rule2 in entry.conflicts:
                conflict_data.append({
                    'Position': entry.position,
                    'Character': entry.character,
                    'Conflict': f"{rule1} vs {rule2}",
                    'Rule1': rule1,
                    'Rule2': rule2
                })
    
    if not conflict_data:
        fig = go.Figure()
        fig.add_annotation(text="✅ No conflicts detected!", x=0.5, y=0.5, showarrow=False)
        return fig
    
    df = pd.DataFrame(conflict_data)
    
    fig = px.scatter(
        df, 
        x='Position', 
        y='Conflict',
        color='Rule1',
        hover_data=['Character', 'Rule2'],
        title="⚠️ Token Conflicts by Position"
    )
    
    fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def render_results():
    """Render the analysis results with enhanced features."""
    if not st.session_state.rules:
        st.warning(get_ui_message("no_rules"))
        return
    
    if not st.session_state.input_text.strip():
        st.warning(get_ui_message("no_text"))
        return
    
    # Input validation
    if not validate_input_length(st.session_state.input_text):
        st.error(f"⚠️ Input text too long! Maximum length: {FEATURES['max_input_length']} characters")
        return
    
    if not validate_rules_count(st.session_state.rules):
        st.error(f"⚠️ Too many rules! Maximum: {FEATURES['max_rules']} rules")
        return
    
    # Auto-analyze or manual trigger
    should_analyze = st.session_state.auto_analyze
    
    if not should_analyze:
        should_analyze = st.button("🚀 Analyze Text", type="primary", use_container_width=True)
    
    if should_analyze:
        with st.spinner("🔍 Analyzing text..."):
            try:
                # Create debugger and run analysis
                debugger = LongestMatchDebugger(st.session_state.rules)
                tokens, trace = debugger.tokenize_with_trace(st.session_state.input_text)
                
                # Store results
                st.session_state.debugger = debugger
                st.session_state.tokens = tokens
                st.session_state.trace = trace
                
                # Calculate performance metrics if advanced viz is available
                if ADVANCED_VIZ_AVAILABLE and FEATURES["enable_performance_metrics"]:
                    st.session_state.performance_metrics = create_performance_metrics(
                        tokens, trace, debugger, st.session_state.input_text
                    )
                
                st.success(get_ui_message("analysis_complete"))
                
            except Exception as e:
                st.error(get_ui_message("analysis_failed", str(e)))
                return
    
    # Display results if available
    if st.session_state.tokens or st.session_state.trace:
        render_analysis_results()

def render_analysis_results():
    """Render the detailed analysis results."""
    tokens = st.session_state.tokens
    trace = st.session_state.trace
    debugger = st.session_state.debugger
    
    # Metrics overview
    st.markdown('<div class="sub-header">📊 Analysis Overview</div>', unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            f'<div class="metric-card">'
            f'<h3>{len(tokens)}</h3>'
            f'<p>Tokens Found</p>'
            f'</div>',
            unsafe_allow_html=True
        )
    
    with col2:
        conflicts = sum(1 for entry in trace if entry.conflicts)
        st.markdown(
            f'<div class="metric-card">'
            f'<h3>{conflicts}</h3>'
            f'<p>Conflicts</p>'
            f'</div>',
            unsafe_allow_html=True
        )
    
    with col3:
        total_chars = len(st.session_state.input_text)
        tokenized_chars = sum(len(token.value) for token in tokens)
        coverage = (tokenized_chars / total_chars * 100) if total_chars > 0 else 0
        st.markdown(
            f'<div class="metric-card">'
            f'<h3>{coverage:.1f}%</h3>'
            f'<p>Coverage</p>'
            f'</div>',
            unsafe_allow_html=True
        )
    
    with col4:
        st.markdown(
            f'<div class="metric-card">'
            f'<h3>{len(debugger.rules)}</h3>'
            f'<p>Rules Used</p>'
            f'</div>',
            unsafe_allow_html=True
        )
    
    # Tabs for different views
    if st.session_state.show_advanced_viz and FEATURES["enable_performance_metrics"]:
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎯 Tokens", "📋 Rules", "⚠️ Conflicts", "🔍 Detailed Trace", "📊 Performance"])
        
        with tab5:
            if ADVANCED_VIZ_AVAILABLE and st.session_state.performance_metrics:
                render_performance_dashboard(st.session_state.performance_metrics)
            else:
                st.info("Performance metrics not available")
    else:
        tab1, tab2, tab3, tab4 = st.tabs(["🎯 Tokens", "📋 Rules", "⚠️ Conflicts", "🔍 Detailed Trace"])
    
    with tab1:
        render_tokens_tab(tokens)
    
    with tab2:
        render_rules_tab(debugger)
    
    with tab3:
        render_conflicts_tab(trace)
    
    with tab4:
        render_trace_tab(trace)

def render_tokens_tab(tokens: List[Token]):
    """Render the enhanced tokens analysis tab."""
    if not tokens:
        st.warning("No tokens found!")
        return
    
    # Interactive text highlighter
    st.markdown("### 🎨 Interactive Token Visualization")
    if ADVANCED_VIZ_AVAILABLE:
        highlighted_text = create_interactive_text_highlighter(st.session_state.input_text, tokens)
        st.markdown(highlighted_text, unsafe_allow_html=True)
    else:
        # Fallback simple highlighting
        st.code(st.session_state.input_text, language="text")
    
    # Advanced timeline if available
    if ADVANCED_VIZ_AVAILABLE and st.session_state.show_advanced_viz:
        st.markdown("### 📈 Advanced Token Timeline")
        fig_timeline = create_advanced_token_timeline(tokens, st.session_state.input_text)
        st.plotly_chart(fig_timeline, use_container_width=True)
    else:
        # Standard token visualization
        fig = create_tokens_visualization(tokens)
        st.plotly_chart(fig, use_container_width=True)
    
    # Tokens table with enhanced features
    st.markdown("### 📋 Tokens Table")
    
    tokens_data = []
    for i, token in enumerate(tokens):
        tokens_data.append({
            '#': i + 1,
            'Type': token.type,
            'Value': token.value,
            'Start': token.start,
            'End': token.end,
            'Length': len(token.value),
            'Rule Index': token.rule_index
        })
    
    df = pd.DataFrame(tokens_data)
    
    # Add filtering options
    col1, col2, col3 = st.columns(3)
    with col1:
        filter_type = st.multiselect(
            "Filter by Type",
            options=df['Type'].unique(),
            default=df['Type'].unique()
        )
    with col2:
        min_length = st.number_input("Min Length", min_value=0, value=0)
    with col3:
        max_length = st.number_input("Max Length", min_value=1, value=df['Length'].max())
    
    # Apply filters
    filtered_df = df[
        (df['Type'].isin(filter_type)) &
        (df['Length'] >= min_length) &
        (df['Length'] <= max_length)
    ]
    
    st.dataframe(filtered_df, use_container_width=True)
    
    # Enhanced statistics
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📊 Token Type Distribution")
        type_counts = pd.Series([token.type for token in tokens]).value_counts()
        fig_pie = px.pie(
            values=type_counts.values, 
            names=type_counts.index, 
            title="Token Types",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    with col2:
        st.markdown("### 📏 Token Length Distribution")
        lengths = [len(token.value) for token in tokens]
        fig_hist = px.histogram(
            x=lengths, 
            title="Token Lengths", 
            nbins=20,
            color_discrete_sequence=['#3498db']
        )
        fig_hist.update_layout(
            xaxis_title="Token Length",
            yaxis_title="Count"
        )
        st.plotly_chart(fig_hist, use_container_width=True)
    
    # Token sequence analysis
    if len(tokens) > 1:
        st.markdown("### 🔗 Token Sequence Analysis")
        
        # Most common token pairs
        pairs = [(tokens[i].type, tokens[i+1].type) for i in range(len(tokens)-1)]
        pair_counts = pd.Series(pairs).value_counts().head(10)
        
        if not pair_counts.empty:
            st.markdown("**Most Common Token Pairs:**")
            for (type1, type2), count in pair_counts.items():
                st.write(f"- `{type1}` → `{type2}`: {count} times")
    
    # Export tokens
    if st.button("📥 Export Tokens", key="export_tokens"):
        csv_data = df.to_csv(index=False)
        st.download_button(
            "Download CSV",
            data=csv_data,
            file_name="tokens.csv",
            mime="text/csv"
        )

def render_rules_tab(debugger):
    """Render the enhanced rules analysis tab."""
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
    
    # Rule visualization
    col1, col2 = st.columns(2)
    
    with col1:
        # Rule usage statistics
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
                    title="Rule Usage Count",
                    color=list(rule_usage.values()),
                    color_continuous_scale="Blues"
                )
                fig_usage.update_layout(
                    xaxis_title="Rule Name",
                    yaxis_title="Usage Count"
                )
                st.plotly_chart(fig_usage, use_container_width=True)
    
    with col2:
        # Priority vs Usage matrix (if advanced viz available)
        if ADVANCED_VIZ_AVAILABLE and st.session_state.show_advanced_viz and st.session_state.tokens:
            st.markdown("### 🎯 Priority vs Usage Matrix")
            fig_matrix = create_rule_priority_matrix(debugger, st.session_state.tokens)
            st.plotly_chart(fig_matrix, use_container_width=True)
        else:
            # Simple priority distribution
            st.markdown("### 📊 Priority Distribution")
            priorities = [rule.priority for rule in debugger.rules]
            fig_pri = px.histogram(
                x=priorities,
                title="Rule Priority Distribution",
                nbins=10,
                color_discrete_sequence=['#e74c3c']
            )
            st.plotly_chart(fig_pri, use_container_width=True)
    
    # Rule validation and suggestions
    st.markdown("### 🔍 Rule Analysis")
    
    with st.expander("📋 Rule Validation Report"):
        validate_rules(debugger.rules)
    
    # Export rules
    if st.button("📥 Export Rules", key="export_rules"):
        rules_text = generate_rules_export()
        st.download_button(
            "Download Rules",
            data=rules_text,
            file_name="lexer_rules.txt",
            mime="text/plain"
        )

def validate_rules(rules):
    """Validate rules and provide suggestions."""
    issues = []
    suggestions = []
    
    # Check for duplicate patterns
    patterns = [rule.pattern for rule in rules]
    for i, pattern in enumerate(patterns):
        if patterns.count(pattern) > 1:
            issues.append(f"Duplicate pattern detected: '{pattern}'")
    
    # Check for unreachable rules (same priority, pattern conflicts)
    priority_groups = {}
    for rule in rules:
        if rule.priority not in priority_groups:
            priority_groups[rule.priority] = []
        priority_groups[rule.priority].append(rule)
    
    for priority, group in priority_groups.items():
        if len(group) > 1:
            suggestions.append(f"Priority {priority} has {len(group)} rules - consider different priorities")
    
    # Check for overly complex patterns
    for rule in rules:
        if len(rule.pattern) > 50:
            suggestions.append(f"Rule '{rule.name}' has a complex pattern - consider simplification")
    
    # Display results
    if issues:
        st.error("⚠️ Issues Found:")
        for issue in issues:
            st.write(f"- {issue}")
    
    if suggestions:
        st.warning("💡 Suggestions:")
        for suggestion in suggestions:
            st.write(f"- {suggestion}")
    
    if not issues and not suggestions:
        st.success("✅ All rules look good!")
    
    # Performance analysis
    st.markdown("**Performance Analysis:**")
    st.write(f"- Total rules: {len(rules)}")
    st.write(f"- Unique priorities: {len(set(rule.priority for rule in rules))}")
    st.write(f"- Average pattern length: {sum(len(rule.pattern) for rule in rules) / len(rules):.1f} chars")

def render_conflicts_tab(trace: List[PositionTrace]):
    """Render the conflicts analysis tab."""
    # Count conflicts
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
    
    # Conflict summary
    st.markdown(
        f'<div class="conflict-alert">'
        f'⚠️ <strong>{total_conflicts} conflicts detected</strong><br>'
        f'Found at {len(set(conflict_positions))} positions: {sorted(set(conflict_positions))}'
        f'</div>',
        unsafe_allow_html=True
    )
    
    # Conflict visualization
    fig = create_conflict_chart(trace)
    st.plotly_chart(fig, use_container_width=True)
    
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
        
        # Create trace step
        with st.expander(
            f"Position {entry.position}: '{entry.character}'" + 
            (" ⚠️" if entry.conflicts else "") +
            (" ✅" if entry.selected_match else ""),
            expanded=bool(entry.conflicts)
        ):
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                if entry.all_matches:
                    st.write("**Possible matches:**")
                    for match in entry.all_matches:
                        selected_indicator = ""
                        if entry.selected_match and match.rule_index == entry.selected_match.rule_index:
                            selected_indicator = " 🎯 **SELECTED**"
                            st.success(f"✅ **{match.rule_name}**: `{match.matched_text}` (len={match.match_length}, pri={match.priority}){selected_indicator}")
                        else:
                            st.info(f"• **{match.rule_name}**: `{match.matched_text}` (len={match.match_length}, pri={match.priority})")
                else:
                    st.warning("No matches found at this position")
            
            with col2:
                if entry.conflicts:
                    st.markdown("**⚠️ Conflicts:**")
                    for rule1, rule2 in entry.conflicts:
                        st.error(f"{rule1} vs {rule2}")

def render_export_section():
    """Render export functionality."""
    if not (st.session_state.tokens and st.session_state.trace):
        return
    
    st.markdown('<div class="sub-header">💾 Export Results</div>', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Export Report", use_container_width=True):
            report = generate_text_report()
            st.download_button(
                "📥 Download Report",
                data=report,
                file_name="lexer_analysis_report.txt",
                mime="text/plain"
            )
    
    with col2:
        if st.button("📊 Export Data", use_container_width=True):
            data = generate_json_data()
            st.download_button(
                "📥 Download JSON",
                data=data,
                file_name="lexer_analysis_data.json",
                mime="application/json"
            )
    
    with col3:
        if st.button("🔧 Export Rules", use_container_width=True):
            rules_text = generate_rules_export()
            st.download_button(
                "📥 Download Rules",
                data=rules_text,
                file_name="lexer_rules.txt",
                mime="text/plain"
            )

def generate_text_report() -> str:
    """Generate a text report of the analysis."""
    report = StringIO()
    
    report.write("LEXER ANALYSIS REPORT\n")
    report.write("=" * 50 + "\n\n")
    
    report.write(f"Input Text: {st.session_state.input_text}\n")
    report.write(f"Tokens Found: {len(st.session_state.tokens)}\n")
    report.write(f"Rules Used: {len(st.session_state.debugger.rules)}\n\n")
    
    report.write("TOKENS:\n")
    report.write("-" * 30 + "\n")
    for i, token in enumerate(st.session_state.tokens):
        report.write(f"{i+1:3d}. {token.type:<15} '{token.value}' @ {token.start}-{token.end}\n")
    
    report.write("\nCONFLICTS:\n")
    report.write("-" * 30 + "\n")
    conflicts_found = False
    for entry in st.session_state.trace:
        if entry.conflicts:
            conflicts_found = True
            report.write(f"Position {entry.position}: {entry.conflicts}\n")
    
    if not conflicts_found:
        report.write("No conflicts detected.\n")
    
    return report.getvalue()

def generate_json_data() -> str:
    """Generate JSON data of the analysis."""
    data = {
        "input_text": st.session_state.input_text,
        "rules": [{"name": name, "pattern": pattern, "priority": priority} 
                 for name, pattern, priority in st.session_state.rules],
        "tokens": [{"type": token.type, "value": token.value, "start": token.start, 
                   "end": token.end, "rule_index": token.rule_index} 
                  for token in st.session_state.tokens],
        "conflicts": [{"position": entry.position, "character": entry.character, 
                      "conflicts": entry.conflicts} 
                     for entry in st.session_state.trace if entry.conflicts]
    }
    
    return json.dumps(data, indent=2)

def generate_rules_export() -> str:
    """Generate rules export in various formats."""
    rules_text = StringIO()
    
    rules_text.write("# Lexer Rules Export\n")
    rules_text.write("# Format: name,pattern,priority\n\n")
    
    for name, pattern, priority in st.session_state.rules:
        rules_text.write(f"{name},{pattern},{priority}\n")
    
    return rules_text.getvalue()

def main():
    """Enhanced main application function."""
    initialize_session_state()
    
    # Render header
    render_header()
    
    # Render sidebar
    mode = render_sidebar()
    
    # Main content area with responsive layout
    if st.session_state.tokens or st.session_state.trace:
        # Analysis view - use full width
        render_analysis_results()
        
        # Animation section (if enabled and data available)
        if (FEATURES["enable_animations"] and 
            st.session_state.show_advanced_viz and 
            ADVANCED_VIZ_AVAILABLE and 
            st.session_state.tokens):
            
            st.markdown("---")
            create_animated_tokenization(
                st.session_state.tokens, 
                st.session_state.trace, 
                st.session_state.input_text
            )
    else:
        # Setup view - use columns
        col1, col2 = st.columns([2, 3])
        
        with col1:
            render_text_input()
            st.markdown("---")
            render_results()
        
        with col2:
            welcome_msg = get_ui_message("welcome")
            st.markdown(
                f'<div class="feature-card fade-in">'
                f'<div style="text-align: center; padding: 2rem; color: #7f8c8d;">'
                f'<h3>{welcome_msg["title"]}</h3>'
                f'<div style="text-align: left; margin: 1rem 0;">{welcome_msg["content"]}</div>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True
            )
            
            # Quick examples showcase
            st.markdown("### 🚀 Quick Examples")
            examples = get_example_texts()
            for name, text in list(examples.items())[:3]:  # Show first 3 examples
                with st.expander(f"📝 {name.replace('_', ' ').title()}"):
                    st.code(text[:100] + "..." if len(text) > 100 else text)
                    if st.button(f"Try {name}", key=f"try_{name}"):
                        st.session_state.input_text = text
                        # Load appropriate rules
                        if name in ["basic_c", "conflict_demo", "maximal_munch", "python_like"]:
                            try:
                                st.session_state.rules = get_rule_set(name)
                                st.success(f"✅ Loaded example: {name}")
                                st.rerun()
                            except:
                                st.session_state.rules = get_rule_set("basic_c")
    
    # Export section (if results available)
    if st.session_state.tokens and FEATURES["enable_export"]:
        st.markdown("---")
        render_export_section()
    
    # Footer with enhanced information
    st.markdown("---")
    render_footer()

def render_footer():
    """Render enhanced footer."""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**🔗 Links**")
        st.markdown(f"• [Documentation]({APP_CONFIG.get('docs_url', '#')})")
        st.markdown(f"• [GitHub]({APP_CONFIG.get('github_url', '#')})")
        st.markdown("• [Report Issues](#)")
    
    with col2:
        st.markdown("**📊 Stats**")
        if st.session_state.tokens:
            st.markdown(f"• {len(st.session_state.tokens)} tokens analyzed")
            st.markdown(f"• {len(st.session_state.rules)} rules configured")
            conflicts = sum(1 for entry in st.session_state.trace if entry.conflicts)
            st.markdown(f"• {conflicts} conflicts detected")
    
    with col3:
        st.markdown("**ℹ️ About**")
        st.markdown(f"Version: {APP_CONFIG['version']}")
        st.markdown("Made with ❤️ using Streamlit")
        
        # Performance indicator
        if st.session_state.performance_metrics:
            coverage = st.session_state.performance_metrics.get('coverage_percentage', 0)
            rating, color = get_performance_rating('coverage', coverage)
            st.markdown(
                f'<small>Coverage: <span style="color: {color};">{coverage:.1f}% ({rating})</span></small>',
                unsafe_allow_html=True
            )

if __name__ == "__main__":
    main()