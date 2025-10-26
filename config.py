"""
Configuration and settings for the Streamlit Lexer Debugger.
"""

import streamlit as st
from typing import Dict, Any, List, Tuple

# App configuration
APP_CONFIG = {
    "title": "🔍 Lexer Debugger Pro",
    "subtitle": "Visualize longest-match behavior and token conflicts with beautiful, interactive displays",
    "version": "2.0.0",
    "author": "GitHub Copilot",
    "github_url": "https://github.com/your-repo",
    "docs_url": "https://docs.your-site.com"
}

# Theme configuration
THEMES = {
    "default": {
        "primary_color": "#1f77b4",
        "secondary_color": "#ff7f0e",
        "success_color": "#2ecc71",
        "warning_color": "#f39c12",
        "error_color": "#e74c3c",
        "background_color": "#ffffff",
        "text_color": "#2c3e50"
    },
    "dark": {
        "primary_color": "#3498db",
        "secondary_color": "#e67e22",
        "success_color": "#27ae60",
        "warning_color": "#f1c40f",
        "error_color": "#c0392b",
        "background_color": "#2c3e50",
        "text_color": "#ecf0f1"
    },
    "high_contrast": {
        "primary_color": "#000000",
        "secondary_color": "#ffffff",
        "success_color": "#00ff00",
        "warning_color": "#ffff00",
        "error_color": "#ff0000",
        "background_color": "#ffffff",
        "text_color": "#000000"
    }
}

# Token color mappings for different themes
TOKEN_COLORS = {
    "default": {
        'KEYWORD': '#3498db', 'IF': '#3498db', 'ELSE': '#3498db', 'WHILE': '#3498db',
        'FOR': '#3498db', 'RETURN': '#3498db', 'DEF': '#3498db', 'CLASS': '#3498db',
        'IDENTIFIER': '#2ecc71', 'ID': '#2ecc71',
        'NUMBER': '#f39c12', 'INTEGER': '#f39c12', 'FLOAT': '#f39c12',
        'FLOAT_LITERAL': '#f39c12', 'SCIENTIFIC': '#f39c12',
        'STRING': '#e74c3c', 'CHAR': '#e74c3c', 'TRIPLE_STRING': '#e74c3c',
        'OPERATOR': '#9b59b6', 'PLUS': '#9b59b6', 'MINUS': '#9b59b6',
        'MULTIPLY': '#9b59b6', 'DIVIDE': '#9b59b6', 'ASSIGN': '#9b59b6',
        'EQUALS': '#9b59b6', 'INCREMENT': '#9b59b6', 'LONG_OPERATOR': '#9b59b6',
        'PUNCTUATION': '#34495e', 'SEMICOLON': '#34495e', 'COMMA': '#34495e',
        'DOT': '#34495e', 'LPAREN': '#34495e', 'RPAREN': '#34495e',
        'LBRACE': '#34495e', 'RBRACE': '#34495e', 'LBRACKET': '#34495e',
        'RBRACKET': '#34495e', 'COMMENT': '#95a5a6', 'WHITESPACE': '#bdc3c7'
    }
}

# UI Messages and help texts
UI_MESSAGES = {
    "welcome": {
        "title": "👋 Welcome to Lexer Debugger Pro!",
        "content": """
        Configure your rules and enter text to see beautiful lexer analysis
        
        **Getting Started:**
        - 🚀 Choose Quick Start for predefined examples
        - 🎨 Use Custom Rules to build your own lexer  
        - 📚 Browse Examples Gallery for inspiration
        - 📊 Enable Analytics for detailed insights
        """
    },
    "no_rules": "⚠️ Please configure some lexer rules first!",
    "no_text": "⚠️ Please enter some text to analyze!",
    "analysis_complete": "✅ Analysis complete!",
    "analysis_failed": "❌ Analysis failed: {}",
    "rules_loaded": "✅ Loaded {} rules from '{}'",
    "text_loaded": "✅ Text loaded!",
    "rule_added": "✅ Added rule: {}",
    "invalid_regex": "❌ Invalid regex pattern: {}",
    "no_conflicts": "✅ No conflicts detected! All token boundaries are unambiguous.",
    "conflicts_found": "⚠️ {} conflicts detected at {} positions: {}"
}

# Feature flags
FEATURES = {
    "enable_animations": True,
    "enable_advanced_charts": True,
    "enable_export": True,
    "enable_performance_metrics": True,
    "enable_rule_validation": True,
    "enable_syntax_highlighting": True,
    "enable_auto_save": False,
    "enable_dark_mode": True,
    "max_input_length": 10000,
    "max_rules": 100,
    "animation_speed_range": (0.1, 3.0),
    "default_animation_speed": 1.0
}

# Chart configurations
CHART_CONFIG = {
    "default_height": 400,
    "timeline_height": 500,
    "heatmap_height": 300,
    "performance_chart_height": 350,
    "color_scales": {
        "conflict": ["#ecf0f1", "#3498db", "#e74c3c"],
        "intensity": "Viridis",
        "performance": "Blues"
    },
    "fonts": {
        "title": {"size": 16, "family": "Arial, sans-serif"},
        "axis": {"size": 12, "family": "Arial, sans-serif"},
        "code": {"size": 11, "family": "Courier New, monospace"}
    }
}

# Export configuration
EXPORT_CONFIG = {
    "formats": ["txt", "json", "csv", "html", "pdf"],
    "default_format": "txt",
    "include_metadata": True,
    "include_statistics": True,
    "include_visualizations": False
}

# Performance thresholds
PERFORMANCE_THRESHOLDS = {
    "coverage": {
        "excellent": 95,
        "good": 80,
        "fair": 60,
        "poor": 0
    },
    "rule_efficiency": {
        "excellent": 80,
        "good": 60,
        "fair": 40,
        "poor": 0
    },
    "conflict_density": {
        "excellent": 5,
        "good": 15,
        "fair": 30,
        "poor": 100
    }
}

def get_theme(theme_name: str = "default") -> Dict[str, str]:
    """Get theme configuration."""
    return THEMES.get(theme_name, THEMES["default"])

def get_token_colors(theme_name: str = "default") -> Dict[str, str]:
    """Get token color mapping for theme."""
    return TOKEN_COLORS.get(theme_name, TOKEN_COLORS["default"])

def get_performance_rating(metric: str, value: float) -> Tuple[str, str]:
    """Get performance rating and color for a metric."""
    thresholds = PERFORMANCE_THRESHOLDS.get(metric, {})
    
    if metric == "conflict_density":
        # Lower is better for conflict density
        if value <= thresholds.get("excellent", 5):
            return "Excellent", "#27ae60"
        elif value <= thresholds.get("good", 15):
            return "Good", "#f39c12"
        elif value <= thresholds.get("fair", 30):
            return "Fair", "#e67e22"
        else:
            return "Poor", "#e74c3c"
    else:
        # Higher is better for other metrics
        if value >= thresholds.get("excellent", 95):
            return "Excellent", "#27ae60"
        elif value >= thresholds.get("good", 80):
            return "Good", "#f39c12"
        elif value >= thresholds.get("fair", 60):
            return "Fair", "#e67e22"
        else:
            return "Poor", "#e74c3c"

def validate_input_length(text: str) -> bool:
    """Validate input text length."""
    max_length = FEATURES.get("max_input_length", 10000)
    return len(text) <= max_length

def validate_rules_count(rules: List[Any]) -> bool:
    """Validate number of rules."""
    max_rules = FEATURES.get("max_rules", 100)
    return len(rules) <= max_rules

def get_ui_message(key: str, *args) -> str:
    """Get UI message with formatting."""
    message = UI_MESSAGES.get(key, key)
    if isinstance(message, dict):
        return message
    return message.format(*args) if args else message

# CSS for custom styling
CUSTOM_CSS = """
<style>
    /* Main styling */
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .sub-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin: 1rem 0;
        padding: 0.5rem;
        border-left: 4px solid #3498db;
        background: linear-gradient(90deg, #ecf0f1 0%, transparent 100%);
        border-radius: 0 8px 8px 0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin: 0.5rem;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.15);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 24px rgba(0, 0, 0, 0.2);
    }
    
    .rule-card {
        background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #dee2e6;
        margin: 0.5rem 0;
        box-shadow: 0 4px 8px rgba(0,0,0,0.08);
        transition: transform 0.2s ease;
    }
    
    .rule-card:hover {
        transform: translateX(5px);
        border-color: #3498db;
    }
    
    .conflict-alert {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 6px 12px rgba(238, 90, 82, 0.3);
        animation: pulse 2s infinite;
    }
    
    .success-alert {
        background: linear-gradient(135deg, #51cf66 0%, #40c057 100%);
        color: white;
        padding: 1.5rem;
        border-radius: 10px;
        margin: 1rem 0;
        box-shadow: 0 6px 12px rgba(64, 192, 87, 0.3);
    }
    
    .token-display {
        font-family: 'Courier New', monospace;
        font-size: 1.1rem;
        padding: 1.5rem;
        background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
        color: #ecf0f1;
        border-radius: 10px;
        overflow-x: auto;
        white-space: pre;
        box-shadow: inset 0 2px 8px rgba(0,0,0,0.3);
    }
    
    .trace-step {
        background: linear-gradient(135deg, #fff3cd 0%, #ffeaa7 100%);
        border: 1px solid #f1c40f;
        border-radius: 8px;
        padding: 1rem;
        margin: 0.75rem 0;
        box-shadow: 0 2px 4px rgba(241, 196, 15, 0.2);
    }
    
    .feature-card {
        background: white;
        border-radius: 12px;
        padding: 1.5rem;
        box-shadow: 0 6px 20px rgba(0,0,0,0.1);
        border: 1px solid #e0e6ed;
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 30px rgba(0,0,0,0.15);
    }
    
    @keyframes pulse {
        0% { opacity: 1; transform: scale(1); }
        50% { opacity: 0.8; transform: scale(1.02); }
        100% { opacity: 1; transform: scale(1); }
    }
    
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background: linear-gradient(180deg, #f8f9fa 0%, #e9ecef 100%);
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #2980b9 0%, #21618c 100%);
        transform: translateY(-1px);
        box-shadow: 0 4px 8px rgba(52, 152, 219, 0.3);
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #3498db 0%, #2ecc71 100%);
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white;
        border-radius: 8px;
    }
    
    /* Table styling */
    .dataframe {
        border-radius: 8px;
        overflow: hidden;
        box-shadow: 0 4px 8px rgba(0,0,0,0.1);
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .main-header {
            font-size: 2rem;
        }
        
        .metric-card {
            margin: 0.25rem;
            padding: 1rem;
        }
        
        .token-display {
            font-size: 0.9rem;
            padding: 1rem;
        }
    }
</style>
"""

def apply_custom_styling():
    """Apply custom CSS styling to the Streamlit app."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)