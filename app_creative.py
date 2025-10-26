"""
Longest-Match & Priority Debugger - Enhanced Streamlit Web Application (Creative UI)
Beautiful, modern web interface for visualizing lexer behavior with maximal munch and conflict detection.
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
    page_icon="🚀",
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
    """Render the main application header with modern design."""
    st.markdown(
        f'''
        <div style="
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 3rem 2rem;
            border-radius: 25px;
            margin-bottom: 2rem;
            box-shadow: 0 25px 50px rgba(0,0,0,0.15);
            position: relative;
            overflow: hidden;
        ">
            <div style="
                position: absolute;
                top: -50%;
                right: -20%;
                width: 300px;
                height: 300px;
                background: rgba(255,255,255,0.05);
                border-radius: 50%;
                transform: rotate(45deg);
            "></div>
            <div style="
                position: absolute;
                bottom: -30%;
                left: -10%;
                width: 200px;
                height: 200px;
                background: rgba(255,255,255,0.03);
                border-radius: 50%;
            "></div>
            <h1 style="
                color: white;
                font-size: 3.5rem;
                margin: 0;
                text-align: center;
                font-weight: 900;
                letter-spacing: -3px;
                text-shadow: 3px 3px 6px rgba(0,0,0,0.3);
                background: linear-gradient(45deg, #fff, #f8f9fa);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            ">🚀 {APP_CONFIG["title"]}</h1>
            <p style="
                color: rgba(255,255,255,0.9);
                text-align: center;
                font-size: 1.3rem;
                margin: 1.5rem 0 0 0;
                font-weight: 300;
                letter-spacing: 0.5px;
            ">✨ {APP_CONFIG["subtitle"]} ✨</p>
        </div>
        ''',
        unsafe_allow_html=True
    )

def render_sidebar():
    """Render the sidebar with modern card-based design."""
    with st.sidebar:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(45deg, #ff6b6b, #feca57);
                padding: 2rem 1.5rem;
                border-radius: 20px;
                margin-bottom: 2rem;
                text-align: center;
                box-shadow: 0 15px 30px rgba(255, 107, 107, 0.3);
                position: relative;
                overflow: hidden;
            ">
                <div style="
                    position: absolute;
                    top: -20px;
                    right: -20px;
                    width: 60px;
                    height: 60px;
                    background: rgba(255,255,255,0.2);
                    border-radius: 50%;
                "></div>
                <h2 style="
                    color: white;
                    margin: 0;
                    font-size: 1.8rem;
                    font-weight: 800;
                    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
                ">⚡ Control Center</h2>
            </div>
            ''',
            unsafe_allow_html=True
        )
        
        # Custom selectbox styling
        st.markdown(
            '''
            <style>
            .stSelectbox > div > div {
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                border-radius: 15px;
                border: none;
                color: white;
                font-weight: 600;
            }
            </style>
            ''',
            unsafe_allow_html=True
        )
        
        mode = st.selectbox(
            "🎯 Choose Your Adventure",
            ["🚀 Rocket Launch", "🎨 Creative Studio", "📚 Knowledge Vault"],
            help="Select your preferred configuration method"
        )
        
        # Animated divider
        st.markdown(
            '''
            <div style="
                height: 8px; 
                background: linear-gradient(90deg, #ff7675, #fd79a8, #fdcb6e, #6c5ce7, #74b9ff); 
                border-radius: 10px; 
                margin: 2rem 0;
                animation: gradient 3s ease infinite;
                background-size: 200% 200%;
            "></div>
            <style>
            @keyframes gradient {
                0% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }
            </style>
            ''',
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
    """Render quick start configuration with modern cards."""
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #00b894, #00cec9);
            padding: 1.5rem;
            border-radius: 15px;
            margin-bottom: 1.5rem;
        ">
            <h3 style="color: white; margin: 0; text-align: center;">🎯 Quick Launch Pad</h3>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    # Predefined rule sets
    available_examples = list_available_examples()
    rule_sets = list(available_examples["rule_sets"].keys())
    
    selected_ruleset = st.selectbox(
        "🔧 Choose Rule Engine",
        rule_sets,
        format_func=lambda x: f"⚙️ {x} - {available_examples['rule_sets'][x]}"
    )
    
    # Load rules with custom button
    if st.button("🔄 Initialize Rules", type="primary"):
        try:
            rules = get_rule_set(selected_ruleset)
            st.session_state.rules = rules
            st.success(f"🎉 Loaded {len(rules)} rules from '{selected_ruleset}'")
            st.rerun()
        except Exception as e:
            st.error(f"💥 Error loading rules: {e}")
    
    # Quick text examples
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #fd79a8, #fdcb6e);
            padding: 1rem;
            border-radius: 15px;
            margin-top: 1rem;
        ">
            <h4 style="color: white; margin: 0; text-align: center;">📝 Text Samples</h4>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    example_texts = get_example_texts()
    text_examples = list(example_texts.keys())
    
    selected_text = st.selectbox("📄 Pick Example Text", text_examples)
    
    if st.button("📋 Load Into Editor"):
        st.session_state.input_text = example_texts[selected_text]
        st.success("✨ Text materialized!")
        st.rerun()

def render_custom_rules_config():
    """Render custom rules configuration with modern design."""
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #6c5ce7, #a29bfe);
            padding: 1.5rem;
            border-radius: 15px;
            margin-bottom: 1.5rem;
        ">
            <h3 style="color: white; margin: 0; text-align: center;">🎨 Rule Architect</h3>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    # Rule input form with custom styling
    with st.form("add_rule_form"):
        rule_name = st.text_input("🏷️ Rule Identity", placeholder="e.g., KEYWORD_IF")
        rule_pattern = st.text_input("🧬 Pattern DNA", placeholder="e.g., if\\b")
        rule_priority = st.number_input("⚡ Power Level", min_value=1, max_value=100, value=1)
        
        submitted = st.form_submit_button("➕ Forge Rule", type="primary")
        
        if submitted and rule_name and rule_pattern:
            try:
                # Validate regex
                re.compile(rule_pattern)
                
                # Add to session state
                new_rule = (rule_name, rule_pattern, rule_priority)
                st.session_state.rules.append(new_rule)
                st.success(f"🎉 Rule '{rule_name}' forged successfully!")
                st.rerun()
                
            except re.error as e:
                st.error(f"💥 Pattern malformed: {e}")
    
    # Display current rules with modern cards
    if st.session_state.rules:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                padding: 1rem;
                border-radius: 15px;
                margin: 1rem 0;
            ">
                <h4 style="color: white; margin: 0; text-align: center;">📋 Active Rules</h4>
            </div>
            ''',
            unsafe_allow_html=True
        )
        
        for idx, (name, pattern, priority) in enumerate(st.session_state.rules):
            col1, col2 = st.columns([4, 1])
            
            with col1:
                st.markdown(
                    f'''
                    <div style="
                        background: linear-gradient(135deg, #ff7675, #fd79a8);
                        padding: 1rem;
                        border-radius: 12px;
                        margin: 0.5rem 0;
                        color: white;
                        box-shadow: 0 5px 15px rgba(255, 118, 117, 0.3);
                    ">
                        <strong>🎯 {name}</strong> <span style="opacity: 0.8;">(Power: {priority})</span><br>
                        <code style="background: rgba(255,255,255,0.2); padding: 0.2rem 0.5rem; border-radius: 5px;">{pattern}</code>
                    </div>
                    ''',
                    unsafe_allow_html=True
                )
            
            with col2:
                if st.button("🗑️", key=f"delete_{idx}", help="Destroy rule"):
                    st.session_state.rules.pop(idx)
                    st.rerun()
        
        if st.button("💥 Clear Arsenal", type="secondary"):
            st.session_state.rules = []
            st.rerun()

def render_examples_gallery():
    """Render examples gallery with modern grid layout."""
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #00b894, #55a3ff);
            padding: 1.5rem;
            border-radius: 15px;
            margin-bottom: 1.5rem;
        ">
            <h3 style="color: white; margin: 0; text-align: center;">📚 Knowledge Vault</h3>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    examples = list_available_examples()
    
    # Rule sets with cards
    st.markdown("#### 🔧 Rule Collections")
    for name, desc in examples["rule_sets"].items():
        if st.button(f"⚙️ {name}", key=f"ruleset_{name}", use_container_width=True):
            rules = get_rule_set(name)
            st.session_state.rules = rules
            st.success(f"🎉 Acquired {len(rules)} rules from '{name}'")
            st.rerun()
    
    # Test texts with preview
    st.markdown("#### 📄 Sample Texts")
    test_texts = get_example_texts()
    for name, text in test_texts.items():
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(
                f'''
                <div style="
                    background: linear-gradient(135deg, #fdcb6e, #fd79a8);
                    padding: 0.8rem;
                    border-radius: 10px;
                    margin: 0.3rem 0;
                ">
                    <strong style="color: white;">{name}</strong><br>
                    <code style="color: rgba(255,255,255,0.9); font-size: 0.8rem;">{text[:60]}{'...' if len(text) > 60 else ''}</code>
                </div>
                ''',
                unsafe_allow_html=True
            )
        with col2:
            if st.button("📋", key=f"text_{name}", help="Load text"):
                st.session_state.input_text = text
                st.success("✨ Text loaded!")
                st.rerun()

def render_text_input():
    """Render the text input section with modern design."""
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #667eea, #764ba2);
            padding: 1.5rem;
            border-radius: 20px;
            margin-bottom: 1.5rem;
            text-align: center;
        ">
            <h2 style="color: white; margin: 0; font-size: 1.8rem;">📝 Text Laboratory</h2>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    # Text input with custom styling
    text = st.text_area(
        "🧪 Enter your specimen:",
        value=st.session_state.input_text,
        height=150,
        placeholder="Type or paste your code/text here for analysis...",
        help="Enter the text you want to analyze with the lexer"
    )
    
    st.session_state.input_text = text
    
    # File upload with modern design
    uploaded_file = st.file_uploader(
        "📁 Or upload a code file",
        type=['txt', 'py', 'js', 'c', 'cpp', 'java'],
        help="Upload a source code file to analyze"
    )
    
    if uploaded_file is not None:
        content = str(uploaded_file.read(), "utf-8")
        st.session_state.input_text = content
        st.success(f"🎉 Absorbed {len(content)} characters from {uploaded_file.name}")
        st.rerun()

def create_tokens_visualization(tokens: List[Token]) -> go.Figure:
    """Create a beautiful visualization of tokens with enhanced design."""
    if not tokens:
        fig = go.Figure()
        fig.add_annotation(
            text="🔍 No tokens discovered yet", 
            x=0.5, y=0.5, 
            showarrow=False,
            font=dict(size=20, color="#7f8c8d")
        )
        return fig
    
    color_map = create_token_color_map()
    
    fig = go.Figure()
    
    for i, token in enumerate(tokens):
        color = color_map.get(token.type.upper(), '#34495e')
        
        fig.add_trace(go.Bar(
            x=[token.end - token.start],
            y=[f"🎯 {token.type}"],
            orientation='h',
            name=f"{token.type}: {token.value}",
            text=f"✨ {token.value}",
            textposition='inside',
            marker_color=color,
            marker_line=dict(width=2, color='white'),
            hovertemplate=f"<b>🎯 {token.type}</b><br>Value: {token.value}<br>Position: {token.start}-{token.end}<br>Length: {len(token.value)}<extra></extra>"
        ))
    
    fig.update_layout(
        title="🌟 Token Universe Visualization",
        title_font=dict(size=24, color="#2c3e50"),
        xaxis_title="Token Length (characters)",
        yaxis_title="Token Type",
        showlegend=False,
        height=max(500, len(tokens) * 50),
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(size=12),
        margin=dict(l=20, r=20, t=60, b=20)
    )
    
    return fig

def render_analysis_results():
    """Render the detailed analysis results with modern design."""
    tokens = st.session_state.tokens
    trace = st.session_state.trace
    debugger = st.session_state.debugger
    
    # Modern metrics overview
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #ff6b6b, #feca57);
            padding: 1.5rem;
            border-radius: 20px;
            margin-bottom: 2rem;
            text-align: center;
        ">
            <h2 style="color: white; margin: 0; font-size: 2rem;">📊 Analysis Dashboard</h2>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    col1, col2, col3, col4 = st.columns(4)
    
    # Modern metric cards with 3D effects and animations
    metric_style = '''
    <style>
    .modern-metric {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2.5rem 1.5rem;
        border-radius: 25px;
        text-align: center;
        color: white;
        box-shadow: 0 20px 40px rgba(102, 126, 234, 0.3);
        transform: perspective(1000px) rotateX(5deg);
        transition: all 0.4s ease;
        margin: 0.5rem;
        position: relative;
        overflow: hidden;
        cursor: pointer;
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
        transition: all 0.8s ease;
    }
    .modern-metric:hover {
        transform: perspective(1000px) rotateX(0deg) translateY(-15px);
        box-shadow: 0 30px 60px rgba(102, 126, 234, 0.5);
    }
    .modern-metric:hover::before {
        left: 100%;
    }
    .metric-number {
        font-size: 3rem;
        font-weight: 900;
        margin: 0;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.3);
        background: linear-gradient(45deg, #fff, #f8f9fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .metric-label {
        font-size: 1.1rem;
        opacity: 0.95;
        margin: 1rem 0 0 0;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-weight: 600;
    }
    .metric-icon {
        font-size: 1.5rem;
        margin-bottom: 0.5rem;
    }
    </style>
    '''
    st.markdown(metric_style, unsafe_allow_html=True)
    
    with col1:
        st.markdown(
            f'''
            <div class="modern-metric">
                <div class="metric-icon">🎯</div>
                <h3 class="metric-number">{len(tokens)}</h3>
                <p class="metric-label">Tokens Found</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    with col2:
        conflicts = sum(1 for entry in trace if entry.conflicts)
        gradient = "linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%)" if conflicts > 0 else "linear-gradient(135deg, #00b894 0%, #00cec9 100%)"
        icon = "⚠️" if conflicts > 0 else "✅"
        st.markdown(
            f'''
            <div class="modern-metric" style="background: {gradient}; box-shadow: 0 20px 40px rgba(255, 107, 107, 0.3);">
                <div class="metric-icon">{icon}</div>
                <h3 class="metric-number">{conflicts}</h3>
                <p class="metric-label">Conflicts</p>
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
            <div class="modern-metric" style="background: linear-gradient(135deg, #fd79a8 0%, #fdcb6e 100%); box-shadow: 0 20px 40px rgba(253, 121, 168, 0.3);">
                <div class="metric-icon">📊</div>
                <h3 class="metric-number">{coverage:.1f}%</h3>
                <p class="metric-label">Coverage</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    with col4:
        st.markdown(
            f'''
            <div class="modern-metric" style="background: linear-gradient(135deg, #6c5ce7 0%, #a29bfe 100%); box-shadow: 0 20px 40px rgba(108, 92, 231, 0.3);">
                <div class="metric-icon">🔧</div>
                <h3 class="metric-number">{len(debugger.rules)}</h3>
                <p class="metric-label">Rules Used</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
    
    # Modern tabs with custom styling
    st.markdown(
        '''
        <style>
        .stTabs [data-baseweb="tab-list"] {
            gap: 15px;
            background: linear-gradient(90deg, #667eea, #764ba2);
            border-radius: 20px;
            padding: 1rem;
            margin: 2rem 0;
        }
        .stTabs [data-baseweb="tab"] {
            background: rgba(255,255,255,0.1);
            border-radius: 15px;
            color: white;
            font-weight: 700;
            font-size: 1.1rem;
            padding: 1rem 2rem;
            transition: all 0.3s ease;
            border: 2px solid transparent;
        }
        .stTabs [aria-selected="true"] {
            background: white !important;
            color: #667eea !important;
            box-shadow: 0 10px 25px rgba(0,0,0,0.2);
            transform: translateY(-3px);
            border: 2px solid #667eea;
        }
        .stTabs [data-baseweb="tab"]:hover {
            background: rgba(255,255,255,0.2);
            transform: translateY(-2px);
        }
        </style>
        ''',
        unsafe_allow_html=True
    )
    
    # Tabs for different views with creative names
    tab1, tab2, tab3, tab4 = st.tabs([
        "🌟 Token Universe", 
        "⚙️ Rule Engine", 
        "💥 Conflict Zone", 
        "🔬 Deep Analysis"
    ])
    
    with tab1:
        render_tokens_tab(tokens)
    
    with tab2:
        render_rules_tab(debugger)
    
    with tab3:
        render_conflicts_tab(trace)
    
    with tab4:
        render_trace_tab(trace)

def render_tokens_tab(tokens: List[Token]):
    """Render the tokens analysis tab with modern design."""
    if not tokens:
        st.markdown(
            '''
            <div style="
                text-align: center;
                padding: 4rem;
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                border-radius: 20px;
                color: white;
            ">
                <h3>🔍 No tokens discovered yet!</h3>
                <p>Configure rules and analyze text to see the magic happen</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
        return
    
    # Token visualization
    fig = create_tokens_visualization(tokens)
    st.plotly_chart(fig, use_container_width=True, key="main_tokens_viz")
    
    # Tokens table with modern styling
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #fd79a8, #fdcb6e);
            padding: 1rem;
            border-radius: 15px;
            margin: 2rem 0 1rem 0;
            text-align: center;
        ">
            <h3 style="color: white; margin: 0;">📋 Token Details</h3>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    tokens_data = []
    for i, token in enumerate(tokens):
        tokens_data.append({
            '🎯 #': i + 1,
            '🏷️ Type': token.type,
            '✨ Value': token.value,
            '📍 Start': token.start,
            '🏁 End': token.end,
            '📏 Length': len(token.value)
        })
    
    df = pd.DataFrame(tokens_data)
    st.dataframe(df, use_container_width=True)
    
    # Statistics with creative charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #6c5ce7, #a29bfe);
                padding: 1rem;
                border-radius: 15px;
                margin-bottom: 1rem;
                text-align: center;
            ">
                <h4 style="color: white; margin: 0;">🎨 Token Type Distribution</h4>
            </div>
            ''',
            unsafe_allow_html=True
        )
        type_counts = pd.Series([token.type for token in tokens]).value_counts()
        fig_pie = px.pie(
            values=type_counts.values, 
            names=type_counts.index, 
            title="🎯 Token Types",
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True, key="token_types_pie")
    
    with col2:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #00b894, #00cec9);
                padding: 1rem;
                border-radius: 15px;
                margin-bottom: 1rem;
                text-align: center;
            ">
                <h4 style="color: white; margin: 0;">📊 Length Distribution</h4>
            </div>
            ''',
            unsafe_allow_html=True
        )
        lengths = [len(token.value) for token in tokens]
        fig_hist = px.histogram(
            x=lengths, 
            title="📏 Token Lengths", 
            nbins=20,
            color_discrete_sequence=['#667eea']
        )
        fig_hist.update_layout(showlegend=False)
        st.plotly_chart(fig_hist, use_container_width=True, key="token_lengths_hist")

def render_rules_tab(debugger):
    """Render the rules analysis tab with modern design."""
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #ff7675, #fd79a8);
            padding: 1.5rem;
            border-radius: 15px;
            margin-bottom: 1.5rem;
            text-align: center;
        ">
            <h3 style="color: white; margin: 0;">⚙️ Rule Engine Status</h3>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    rules_data = []
    for i, rule in enumerate(debugger.rules):
        rules_data.append({
            '🎯 Index': i,
            '🏷️ Name': rule.name,
            '🧬 Pattern': rule.pattern,
            '⚡ Priority': rule.priority
        })
    
    df = pd.DataFrame(rules_data)
    st.dataframe(df, use_container_width=True)
    
    if st.session_state.tokens:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                padding: 1rem;
                border-radius: 15px;
                margin: 2rem 0 1rem 0;
                text-align: center;
            ">
                <h4 style="color: white; margin: 0;">📈 Rule Performance</h4>
            </div>
            ''',
            unsafe_allow_html=True
        )
        
        rule_usage = {}
        for token in st.session_state.tokens:
            rule_name = debugger.rules[token.rule_index].name
            rule_usage[rule_name] = rule_usage.get(rule_name, 0) + 1
        
        if rule_usage:
            fig_usage = px.bar(
                x=list(rule_usage.keys()),
                y=list(rule_usage.values()),
                title="🎯 Rule Usage Statistics",
                color=list(rule_usage.values()),
                color_continuous_scale='viridis'
            )
            fig_usage.update_layout(showlegend=False)
            st.plotly_chart(fig_usage, use_container_width=True, key="rule_usage_chart")

def render_conflicts_tab(trace: List[PositionTrace]):
    """Render the conflicts analysis tab with modern design."""
    total_conflicts = sum(len(entry.conflicts) for entry in trace)
    conflict_positions = [entry.position for entry in trace if entry.conflicts]
    
    if total_conflicts == 0:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #00b894, #00cec9);
                padding: 3rem;
                border-radius: 25px;
                text-align: center;
                color: white;
                box-shadow: 0 20px 40px rgba(0, 184, 148, 0.3);
            ">
                <h2 style="margin: 0; font-size: 2.5rem;">🎉</h2>
                <h3 style="margin: 1rem 0;">Perfect Harmony!</h3>
                <p style="margin: 0; font-size: 1.2rem;">No conflicts detected - your lexer is running smoothly!</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
        return
    
    st.markdown(
        f'''
        <div style="
            background: linear-gradient(135deg, #ff6b6b, #ee5a24);
            padding: 2rem;
            border-radius: 20px;
            text-align: center;
            color: white;
            box-shadow: 0 20px 40px rgba(255, 107, 107, 0.3);
            margin-bottom: 2rem;
        ">
            <h2 style="margin: 0; font-size: 2rem;">⚠️ Conflict Alert!</h2>
            <p style="margin: 1rem 0 0 0; font-size: 1.2rem;">
                {total_conflicts} conflicts detected at {len(set(conflict_positions))} positions
            </p>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">
                Positions: {sorted(set(conflict_positions))}
            </p>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    # Detailed conflict list
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #fdcb6e, #fd79a8);
            padding: 1rem;
            border-radius: 15px;
            margin-bottom: 1rem;
            text-align: center;
        ">
            <h4 style="color: white; margin: 0;">🔍 Conflict Analysis</h4>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    for entry in trace:
        if entry.conflicts:
            with st.expander(f"💥 Position {entry.position}: '{entry.character}'", expanded=True):
                st.markdown(f"**Character:** `{entry.character}`")
                st.markdown(f"**Position:** {entry.position}")
                
                st.markdown("**🎯 All matches at this position:**")
                for match in entry.all_matches:
                    selected = "🏆 **SELECTED**" if entry.selected_match and match.rule_index == entry.selected_match.rule_index else ""
                    st.markdown(f"- **{match.rule_name}**: `{match.matched_text}` (len={match.match_length}, pri={match.priority}) {selected}")
                
                st.markdown("**⚔️ Conflicts:**")
                for rule1, rule2 in entry.conflicts:
                    st.error(f"💥 {rule1} vs {rule2}")

def render_trace_tab(trace: List[PositionTrace]):
    """Render the detailed trace tab with modern design."""
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #667eea, #764ba2);
            padding: 2rem;
            border-radius: 20px;
            text-align: center;
            color: white;
            margin-bottom: 2rem;
        ">
            <h3 style="margin: 0; font-size: 2rem;">🔬 Deep Analysis Lab</h3>
            <p style="margin: 1rem 0 0 0; opacity: 0.9;">Step-by-step tokenization journey</p>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    if not trace:
        st.warning("🤔 No trace data available!")
        return
    
    # Input text with enhanced position markers
    text = st.session_state.input_text
    st.markdown(
        '''
        <div style="
            background: linear-gradient(135deg, #74b9ff, #0984e3);
            padding: 1rem;
            border-radius: 15px;
            margin-bottom: 1rem;
            text-align: center;
        ">
            <h4 style="color: white; margin: 0;">📝 Input Text Analysis</h4>
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    # Create enhanced ruler
    ruler1 = "".join(str(i // 10) if i % 10 == 0 and i > 0 else " " for i in range(len(text)))
    ruler2 = "".join(str(i % 10) for i in range(len(text)))
    
    st.markdown(
        f'''
        <div style="
            background: #2d3436;
            padding: 1.5rem;
            border-radius: 15px;
            font-family: 'Courier New', monospace;
            color: #ddd;
            margin: 1rem 0;
            border-left: 5px solid #667eea;
        ">
            <strong>Text:</strong> {text}<br>
            <strong>Tens:</strong> {ruler1}<br>
            <strong>Ones:</strong> {ruler2}
        </div>
        ''',
        unsafe_allow_html=True
    )
    
    # Enhanced filter options
    col1, col2, col3 = st.columns(3)
    with col1:
        show_only_conflicts = st.checkbox("💥 Conflicts only", help="Show only positions with conflicts")
    with col2:
        show_only_matches = st.checkbox("🎯 Matches only", value=True, help="Show only positions with matches")
    with col3:
        show_selected_only = st.checkbox("🏆 Selected only", help="Show only positions where a match was selected")
    
    # Enhanced trace entries
    for entry in trace:
        # Apply filters
        if show_only_conflicts and not entry.conflicts:
            continue
        if show_only_matches and not entry.all_matches:
            continue
        if show_selected_only and not entry.selected_match:
            continue
        
        # Determine status icons and colors
        status_icon = "💥" if entry.conflicts else ("🎯" if entry.selected_match else "🔍")
        status_color = "#ff6b6b" if entry.conflicts else ("#00b894" if entry.selected_match else "#74b9ff")
        
        with st.expander(
            f"{status_icon} Position {entry.position}: '{entry.character}'" + 
            (" ⚠️" if entry.conflicts else "") +
            (" ✅" if entry.selected_match else ""),
            expanded=bool(entry.conflicts)
        ):
            
            # Custom styling for the expander content
            if entry.all_matches:
                st.markdown("**🎯 Discovered matches:**")
                for match in entry.all_matches:
                    if entry.selected_match and match.rule_index == entry.selected_match.rule_index:
                        st.markdown(
                            f'''
                            <div style="
                                background: linear-gradient(135deg, #00b894, #00cec9);
                                padding: 1rem;
                                border-radius: 10px;
                                color: white;
                                margin: 0.5rem 0;
                            ">
                                🏆 <strong>{match.rule_name}</strong>: <code>{match.matched_text}</code> 
                                (length={match.match_length}, priority={match.priority}) 
                                <strong>🎯 SELECTED</strong>
                            </div>
                            ''',
                            unsafe_allow_html=True
                        )
                    else:
                        st.info(f"• **{match.rule_name}**: `{match.matched_text}` (len={match.match_length}, pri={match.priority})")
            else:
                st.markdown(
                    '''
                    <div style="
                        background: linear-gradient(135deg, #fdcb6e, #fd79a8);
                        padding: 1rem;
                        border-radius: 10px;
                        color: white;
                        text-align: center;
                    ">
                        🤔 No matches found at this position
                    </div>
                    ''',
                    unsafe_allow_html=True
                )
            
            if entry.conflicts:
                st.markdown("**💥 Battle conflicts:**")
                for rule1, rule2 in entry.conflicts:
                    st.error(f"⚔️ {rule1} vs {rule2}")

def render_results():
    """Render the analysis results section with modern design."""
    if not st.session_state.rules:
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #fdcb6e, #fd79a8);
                padding: 2rem;
                border-radius: 20px;
                text-align: center;
                color: white;
            ">
                <h3>⚙️ Configuration Required</h3>
                <p>Please configure some lexer rules first!</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
        return
    
    if not st.session_state.input_text.strip():
        st.markdown(
            '''
            <div style="
                background: linear-gradient(135deg, #74b9ff, #0984e3);
                padding: 2rem;
                border-radius: 20px;
                text-align: center;
                color: white;
            ">
                <h3>📝 Text Required</h3>
                <p>Please enter some text to analyze!</p>
            </div>
            ''',
            unsafe_allow_html=True
        )
        return
    
    # Enhanced analyze button
    st.markdown(
        '''
        <style>
        .analyze-btn {
            background: linear-gradient(135deg, #667eea, #764ba2);
            color: white;
            padding: 1.5rem 3rem;
            border-radius: 30px;
            border: none;
            font-size: 1.3rem;
            font-weight: 700;
            text-align: center;
            cursor: pointer;
            box-shadow: 0 15px 35px rgba(102, 126, 234, 0.4);
            transition: all 0.4s ease;
            margin: 2rem auto;
            display: block;
            width: 100%;
            text-transform: uppercase;
            letter-spacing: 2px;
        }
        .analyze-btn:hover {
            transform: translateY(-8px);
            box-shadow: 0 25px 50px rgba(102, 126, 234, 0.6);
            background: linear-gradient(135deg, #764ba2, #667eea);
        }
        </style>
        ''',
        unsafe_allow_html=True
    )
    
    if st.button("🚀 Launch Analysis", type="primary", use_container_width=True):
        with st.spinner("🔬 Analyzing your code..."):
            try:
                # Create debugger and run analysis
                debugger = LongestMatchDebugger(st.session_state.rules)
                tokens, trace = debugger.tokenize_with_trace(st.session_state.input_text)
                
                # Store results
                st.session_state.debugger = debugger
                st.session_state.tokens = tokens
                st.session_state.trace = trace
                
                st.success("🎉 Analysis complete! Your lexer has done its magic!")
                st.rerun()
                
            except Exception as e:
                st.error(f"💥 Analysis failed: {e}")

def main():
    """Main application function with modern layout."""
    initialize_session_state()
    
    # Render modern header
    render_header()
    
    # Render enhanced sidebar
    mode = render_sidebar()
    
    # Main content area with improved layout
    if st.session_state.tokens or st.session_state.trace:
        # Add enhanced New Analysis button
        st.markdown(
            '''
            <style>
            .new-analysis-container {
                text-align: center;
                margin: 2rem 0;
            }
            .new-analysis-btn {
                background: linear-gradient(135deg, #ff6b6b, #feca57);
                color: white;
                padding: 1rem 3rem;
                border-radius: 25px;
                border: none;
                font-size: 1.2rem;
                font-weight: 600;
                cursor: pointer;
                box-shadow: 0 10px 25px rgba(255, 107, 107, 0.3);
                transition: all 0.3s ease;
                text-transform: uppercase;
                letter-spacing: 1px;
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
            if st.button("🚀 Launch New Analysis", type="secondary", use_container_width=True):
                # Clear previous results
                st.session_state.tokens = []
                st.session_state.trace = []
                st.session_state.debugger = None
                st.success("✨ Ready for your next adventure!")
                st.rerun()
        
        st.markdown(
            '''
            <div style="
                height: 3px; 
                background: linear-gradient(90deg, #ff7675, #fd79a8, #fdcb6e, #6c5ce7, #74b9ff); 
                border-radius: 10px; 
                margin: 2rem 0;
            "></div>
            ''',
            unsafe_allow_html=True
        )
        
        # Full width for analysis results
        render_analysis_results()
    else:
        # Enhanced two column layout for setup
        col1, col2 = st.columns([2, 3])
        
        with col1:
            render_text_input()
            st.markdown(
                '''
                <div style="
                    height: 3px; 
                    background: linear-gradient(90deg, #667eea, #764ba2); 
                    border-radius: 10px; 
                    margin: 2rem 0;
                "></div>
                ''',
                unsafe_allow_html=True
            )
            render_results()
        
        with col2:
            st.markdown(
                '''
                <div style="
                    text-align: center; 
                    padding: 4rem 2rem; 
                    background: linear-gradient(135deg, #667eea, #764ba2);
                    border-radius: 25px;
                    color: white;
                    box-shadow: 0 20px 40px rgba(102, 126, 234, 0.3);
                    margin: 2rem 0;
                ">
                    <h2 style="margin: 0 0 2rem 0; font-size: 2.5rem;">🚀 Welcome Aboard!</h2>
                    <p style="font-size: 1.3rem; margin-bottom: 2rem; opacity: 0.9;">
                        Ready to explore the fascinating world of lexical analysis?
                    </p>
                    <div style="text-align: left; display: inline-block; font-size: 1.1rem;">
                        <div style="margin: 1rem 0; padding: 1rem; background: rgba(255,255,255,0.1); border-radius: 10px;">
                            🚀 <strong>Rocket Launch</strong> - Quick start with predefined examples
                        </div>
                        <div style="margin: 1rem 0; padding: 1rem; background: rgba(255,255,255,0.1); border-radius: 10px;">
                            🎨 <strong>Creative Studio</strong> - Build your own custom lexer rules
                        </div>
                        <div style="margin: 1rem 0; padding: 1rem; background: rgba(255,255,255,0.1); border-radius: 10px;">
                            📚 <strong>Knowledge Vault</strong> - Browse examples for inspiration
                        </div>
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )
    
    # Enhanced footer
    st.markdown(
        '''
        <div style="
            height: 3px; 
            background: linear-gradient(90deg, #ff7675, #fd79a8, #fdcb6e, #6c5ce7, #74b9ff); 
            border-radius: 10px; 
            margin: 3rem 0 2rem 0;
        "></div>
        ''',
        unsafe_allow_html=True
    )
    
    st.markdown(
        f'''
        <div style="
            text-align: center; 
            background: linear-gradient(135deg, #2d3436, #636e72);
            color: white;
            padding: 2rem;
            border-radius: 20px;
            margin: 2rem 0;
        ">
            <p style="margin: 0; font-size: 1.1rem;">
                Made with ❤️ and ✨ using Streamlit | 
                <strong>{APP_CONFIG["title"]}</strong> v{APP_CONFIG["version"]}
            </p>
            <p style="margin: 0.5rem 0 0 0; opacity: 0.8;">
                Crafted for developers who love beautiful code analysis
            </p>
        </div>
        ''',
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()