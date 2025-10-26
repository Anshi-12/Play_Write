"""
Enhanced visual components for the Streamlit Lexer Debugger.
Additional charts, animations, and interactive elements.
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from typing import List, Dict, Any
import time

from lexer_debugger import Token, PositionTrace, RuleMatch

def create_advanced_token_timeline(tokens: List[Token], input_text: str) -> go.Figure:
    """Create an advanced timeline visualization of tokens."""
    if not tokens:
        return go.Figure().add_annotation(text="No tokens to display", x=0.5, y=0.5, showarrow=False)
    
    # Color mapping
    color_map = {
        'KEYWORD': '#3498db', 'IF': '#3498db', 'ELSE': '#3498db', 'WHILE': '#3498db',
        'IDENTIFIER': '#2ecc71', 'ID': '#2ecc71',
        'NUMBER': '#f39c12', 'INTEGER': '#f39c12', 'FLOAT': '#f39c12',
        'STRING': '#e74c3c', 'OPERATOR': '#9b59b6', 'PUNCTUATION': '#34495e',
        'COMMENT': '#95a5a6', 'WHITESPACE': '#bdc3c7'
    }
    
    fig = go.Figure()
    
    # Add background text
    fig.add_trace(go.Scatter(
        x=list(range(len(input_text))),
        y=[0] * len(input_text),
        mode='text',
        text=list(input_text),
        textposition='middle center',
        textfont=dict(size=12, family='Courier New'),
        showlegend=False,
        name='Input Text',
        hoverinfo='skip'
    ))
    
    # Add token spans
    for i, token in enumerate(tokens):
        color = color_map.get(token.type.upper(), '#34495e')
        
        # Token span
        fig.add_shape(
            type="rect",
            x0=token.start, x1=token.end,
            y0=-0.3, y1=0.3,
            fillcolor=color,
            opacity=0.3,
            line=dict(color=color, width=2)
        )
        
        # Token label
        fig.add_annotation(
            x=(token.start + token.end) / 2,
            y=0.5 + (i % 3) * 0.3,
            text=f"{token.type}<br>{token.value}",
            showarrow=True,
            arrowhead=2,
            arrowsize=1,
            arrowwidth=2,
            arrowcolor=color,
            bgcolor=color,
            bordercolor="white",
            borderwidth=1,
            font=dict(color="white", size=10)
        )
    
    fig.update_layout(
        title="🎯 Interactive Token Timeline",
        xaxis_title="Character Position",
        yaxis_title="",
        height=400,
        showlegend=False,
        plot_bgcolor='rgba(248,249,250,0.8)',
        xaxis=dict(showgrid=True, gridwidth=1, gridcolor='lightgray'),
        yaxis=dict(showgrid=False, showticklabels=False, range=[-1, 2])
    )
    
    return fig

def create_rule_priority_matrix(debugger, tokens: List[Token]) -> go.Figure:
    """Create a matrix showing rule priorities and usage."""
    if not debugger or not debugger.rules:
        return go.Figure().add_annotation(text="No rules to display", x=0.5, y=0.5, showarrow=False)
    
    # Count rule usage
    rule_usage = {rule.name: 0 for rule in debugger.rules}
    for token in tokens:
        if token.rule_index < len(debugger.rules):
            rule_name = debugger.rules[token.rule_index].name
            rule_usage[rule_name] += 1
    
    # Prepare data
    rule_names = [rule.name for rule in debugger.rules]
    priorities = [rule.priority for rule in debugger.rules]
    usage_counts = [rule_usage[name] for name in rule_names]
    patterns = [rule.pattern for rule in debugger.rules]
    
    # Create bubble chart
    fig = go.Figure(data=go.Scatter(
        x=priorities,
        y=rule_names,
        mode='markers',
        marker=dict(
            size=[max(10, count * 10) for count in usage_counts],
            color=usage_counts,
            colorscale='Viridis',
            showscale=True,
            colorbar=dict(title="Usage Count"),
            sizemode='diameter',
            sizeref=2.*max(usage_counts)/(40.**2) if usage_counts else 1,
            sizemin=10
        ),
        text=[f"Rule: {name}<br>Pattern: {pattern}<br>Priority: {priority}<br>Usage: {usage}" 
              for name, pattern, priority, usage in zip(rule_names, patterns, priorities, usage_counts)],
        hovertemplate="%{text}<extra></extra>"
    ))
    
    fig.update_layout(
        title="🎯 Rule Priority vs Usage Matrix",
        xaxis_title="Priority (Lower = Higher Precedence)",
        yaxis_title="Rules",
        height=max(400, len(rule_names) * 30),
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig

def create_conflict_heatmap(trace: List[PositionTrace], input_text: str) -> go.Figure:
    """Create a heatmap showing conflict density across the text."""
    if not trace:
        return go.Figure().add_annotation(text="No trace data", x=0.5, y=0.5, showarrow=False)
    
    # Create conflict matrix
    conflict_intensity = []
    rule_names = set()
    
    for entry in trace:
        for match in entry.all_matches:
            rule_names.add(match.rule_name)
    
    rule_names = sorted(list(rule_names))
    
    # Initialize matrix
    matrix = np.zeros((len(rule_names), len(input_text)))
    
    for entry in trace:
        for match in entry.all_matches:
            rule_idx = rule_names.index(match.rule_name)
            for pos in range(entry.position, min(entry.position + match.match_length, len(input_text))):
                matrix[rule_idx][pos] = 1
                # Add conflict intensity
                if entry.conflicts:
                    matrix[rule_idx][pos] = 2
    
    fig = go.Figure(data=go.Heatmap(
        z=matrix,
        x=list(range(len(input_text))),
        y=rule_names,
        colorscale=[[0, '#ecf0f1'], [0.5, '#3498db'], [1, '#e74c3c']],
        hovertemplate="Position: %{x}<br>Rule: %{y}<br>Intensity: %{z}<extra></extra>"
    ))
    
    fig.update_layout(
        title="🔥 Conflict Intensity Heatmap",
        xaxis_title="Character Position",
        yaxis_title="Rules",
        height=max(300, len(rule_names) * 25)
    )
    
    return fig

def create_animated_tokenization(tokens: List[Token], trace: List[PositionTrace], input_text: str):
    """Create an animated view of the tokenization process."""
    if not tokens or not trace:
        st.warning("No data available for animation")
        return
    
    st.markdown("### 🎬 Animated Tokenization Process")
    
    # Animation controls
    col1, col2, col3 = st.columns(3)
    with col1:
        play_animation = st.button("▶️ Play Animation")
    with col2:
        animation_speed = st.slider("Speed", 0.1, 2.0, 0.5, 0.1)
    with col3:
        step_by_step = st.checkbox("Step by step")
    
    if play_animation or step_by_step:
        animate_tokenization_process(tokens, trace, input_text, animation_speed, step_by_step)

def animate_tokenization_process(tokens: List[Token], trace: List[PositionTrace], 
                                input_text: str, speed: float, step_by_step: bool):
    """Animate the tokenization process step by step."""
    progress_bar = st.progress(0)
    status_text = st.empty()
    visualization_area = st.empty()
    
    current_tokens = []
    
    for i, token in enumerate(tokens):
        # Update progress
        progress = (i + 1) / len(tokens)
        progress_bar.progress(progress)
        
        # Add current token
        current_tokens.append(token)
        
        # Update status
        status_text.markdown(
            f"**Step {i+1}/{len(tokens)}**: Found token `{token.type}` = `{token.value}` "
            f"at position {token.start}-{token.end}"
        )
        
        # Create current visualization
        with visualization_area.container():
            # Show current state
            highlighted_text = create_highlighted_text(input_text, current_tokens, token.start, token.end)
            st.markdown(highlighted_text, unsafe_allow_html=True)
            
            # Show token info
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Current Token", token.type)
            with col2:
                st.metric("Position", f"{token.start}-{token.end}")
            with col3:
                st.metric("Length", len(token.value))
        
        if step_by_step:
            if st.button(f"Next Step →", key=f"step_{i}"):
                continue
        else:
            time.sleep(speed)
    
    status_text.markdown("✅ **Tokenization Complete!**")
    progress_bar.progress(1.0)

def create_highlighted_text(text: str, tokens: List[Token], current_start: int, current_end: int) -> str:
    """Create HTML with highlighted tokens."""
    result = '<div style="font-family: monospace; font-size: 1.2rem; line-height: 2; background: #2c3e50; color: #ecf0f1; padding: 1rem; border-radius: 8px;">'
    
    position = 0
    
    for token in tokens:
        # Add unhighlighted text before token
        if position < token.start:
            result += text[position:token.start]
        
        # Add highlighted token
        if token.start == current_start and token.end == current_end:
            # Current token - special highlight
            result += f'<span style="background: #e74c3c; color: white; padding: 2px 4px; border-radius: 3px; animation: pulse 1s infinite;">{text[token.start:token.end]}</span>'
        else:
            # Previous tokens
            result += f'<span style="background: #27ae60; color: white; padding: 2px 4px; border-radius: 3px;">{text[token.start:token.end]}</span>'
        
        position = token.end
    
    # Add remaining text
    if position < len(text):
        result += text[position:]
    
    result += '</div>'
    return result

def create_performance_metrics(tokens: List[Token], trace: List[PositionTrace], 
                             debugger, input_text: str) -> Dict[str, Any]:
    """Calculate and display performance metrics."""
    if not tokens or not trace or not debugger:
        return {}
    
    metrics = {}
    
    # Basic metrics
    metrics['total_tokens'] = len(tokens)
    metrics['total_rules'] = len(debugger.rules)
    metrics['input_length'] = len(input_text)
    metrics['total_conflicts'] = sum(len(entry.conflicts) for entry in trace)
    
    # Coverage metrics
    tokenized_chars = sum(len(token.value) for token in tokens)
    metrics['coverage_percentage'] = (tokenized_chars / len(input_text) * 100) if input_text else 0
    
    # Rule efficiency
    rule_usage = {}
    for token in tokens:
        if token.rule_index < len(debugger.rules):
            rule_name = debugger.rules[token.rule_index].name
            rule_usage[rule_name] = rule_usage.get(rule_name, 0) + 1
    
    metrics['rules_used'] = len(rule_usage)
    metrics['rule_efficiency'] = (len(rule_usage) / len(debugger.rules) * 100) if debugger.rules else 0
    
    # Conflict density
    positions_with_conflicts = len([entry for entry in trace if entry.conflicts])
    metrics['conflict_density'] = (positions_with_conflicts / len(trace) * 100) if trace else 0
    
    # Average token length
    if tokens:
        metrics['avg_token_length'] = sum(len(token.value) for token in tokens) / len(tokens)
    else:
        metrics['avg_token_length'] = 0
    
    return metrics

def render_performance_dashboard(metrics: Dict[str, Any]):
    """Render a performance dashboard."""
    st.markdown("### 📊 Performance Dashboard")
    
    # Main metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Coverage",
            f"{metrics.get('coverage_percentage', 0):.1f}%",
            help="Percentage of input text successfully tokenized"
        )
    
    with col2:
        st.metric(
            "Rule Efficiency",
            f"{metrics.get('rule_efficiency', 0):.1f}%",
            help="Percentage of rules actually used"
        )
    
    with col3:
        st.metric(
            "Conflict Density",
            f"{metrics.get('conflict_density', 0):.1f}%",
            help="Percentage of positions with conflicts"
        )
    
    with col4:
        st.metric(
            "Avg Token Length",
            f"{metrics.get('avg_token_length', 0):.1f}",
            help="Average length of tokens found"
        )
    
    # Detailed charts
    col1, col2 = st.columns(2)
    
    with col1:
        # Coverage pie chart
        covered = metrics.get('coverage_percentage', 0)
        uncovered = 100 - covered
        
        fig_coverage = go.Figure(data=[go.Pie(
            labels=['Tokenized', 'Not Tokenized'],
            values=[covered, uncovered],
            hole=0.3,
            marker_colors=['#27ae60', '#e74c3c']
        )])
        fig_coverage.update_layout(title="Text Coverage")
        st.plotly_chart(fig_coverage, use_container_width=True)
    
    with col2:
        # Rule usage efficiency
        used_rules = metrics.get('rules_used', 0)
        unused_rules = metrics.get('total_rules', 0) - used_rules
        
        fig_rules = go.Figure(data=[go.Pie(
            labels=['Used Rules', 'Unused Rules'],
            values=[used_rules, unused_rules],
            hole=0.3,
            marker_colors=['#3498db', '#95a5a6']
        )])
        fig_rules.update_layout(title="Rule Efficiency")
        st.plotly_chart(fig_rules, use_container_width=True)

def create_interactive_text_highlighter(input_text: str, tokens: List[Token]) -> str:
    """Create an interactive text highlighter."""
    if not tokens:
        return f'<div class="token-display">{input_text}</div>'
    
    # Color mapping
    color_map = {
        'KEYWORD': '#3498db', 'IF': '#3498db', 'ELSE': '#3498db',
        'IDENTIFIER': '#2ecc71', 'ID': '#2ecc71',
        'NUMBER': '#f39c12', 'INTEGER': '#f39c12', 'FLOAT': '#f39c12',
        'STRING': '#e74c3c', 'OPERATOR': '#9b59b6', 'PUNCTUATION': '#34495e'
    }
    
    result = '<div style="font-family: monospace; font-size: 1.1rem; line-height: 1.8; background: #2c3e50; color: #ecf0f1; padding: 1.5rem; border-radius: 8px; overflow-x: auto;">'
    
    position = 0
    
    for token in tokens:
        # Add unhighlighted text before token
        if position < token.start:
            result += input_text[position:token.start]
        
        # Add highlighted token
        color = color_map.get(token.type.upper(), '#34495e')
        result += f'<span style="background: {color}; color: white; padding: 2px 4px; border-radius: 3px; margin: 1px; cursor: pointer;" title="{token.type}: {token.value} (pos {token.start}-{token.end})">{input_text[token.start:token.end]}</span>'
        
        position = token.end
    
    # Add remaining unhighlighted text
    if position < len(input_text):
        result += input_text[position:]
    
    result += '</div>'
    return result