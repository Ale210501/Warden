"""dashboard.styles

CSS styles for Warden dashboard
"""

import streamlit as st


def apply_custom_styles():
    """Apply custom CSS for dark blue theme"""
    st.markdown("""
        <style>
        /* Main background */
        .stApp {
            background-color: #0a1929;
        }
        
        /* Sidebar styling */
        [data-testid="stSidebar"] {
            background-color: #132f4c;
            height: 100vh;
            overflow: hidden;
        }
        
        [data-testid="stSidebar"] > div:first-child {
            height: 100vh;
            overflow-y: hidden;
            display: flex;
            flex-direction: column;
        }
        
        [data-testid="stSidebar"] .css-1d391kg {
            background-color: #132f4c;
        }
        
        /* Text colors */
        .stApp, .stMarkdown, p, span, label {
            color: #e3f2fd !important;
        }
        
        /* Headers */
        h1, h2, h3, h4, h5, h6 {
            color: #90caf9 !important;
        }
        
        /* Sidebar text */
        [data-testid="stSidebar"] * {
            color: #e3f2fd !important;
        }
        
        /* Cards/Containers */
        .stMetric {
            background-color: #1e3a5f;
            padding: 15px;
            border-radius: 10px;
            border: 1px solid #2e5a8a;
        }
        
        /* Metric values */
        [data-testid="stMetricValue"] {
            color: #64b5f6 !important;
            font-size: 2rem !important;
        }
        
        /* Metric labels */
        [data-testid="stMetricLabel"] {
            color: #90caf9 !important;
        }
        
        /* Buttons */
        .stButton button {
            background-color: transparent;
            color: #e3f2fd;
            border: none;
            border-radius: 8px;
            padding: 10px 16px;
            text-align: left;
            font-size: 15px;
            transition: all 0.3s ease;
            margin: 3px 0;
        }
        
        .stButton button:hover {
            background-color: #1e3a5f;
            color: #90caf9;
        }
        
        .stButton button:active {
            background-color: #2196f3;
        }
        
        /* Primary button for login */
        .stButton button[kind="primary"] {
            background-color: #1976d2;
            color: white;
            font-weight: bold;
            padding: 12px 20px;
        }
        
        .stButton button[kind="primary"]:hover {
            background-color: #2196f3;
        }
        
        /* Login container styling */
        .login-container {
            background-color: #132f4c;
            padding: 40px;
            border-radius: 15px;
            border: 2px solid #2e5a8a;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        }
        
        /* Input fields inside login container */
        .stTextInput input {
            background-color: #1e3a5f !important;
            color: #e3f2fd !important;
            border: 1px solid #2e5a8a !important;
            border-radius: 8px !important;
            padding: 10px !important;
        }
        
        .stTextInput input:focus {
            border-color: #64b5f6 !important;
            box-shadow: 0 0 0 2px rgba(100, 181, 246, 0.2) !important;
        }
        
        .stTextInput label {
            color: #90caf9 !important;
            font-weight: 500 !important;
        }
        
        /* Checkbox inside login container */
        .stCheckbox label {
            color: #90caf9 !important;
        }
        
        .stCheckbox input:checked {
            background-color: #1976d2 !important;
        }
        
        /* Select boxes and inputs */
        .stSelectbox, .stTextInput, .stNumberInput {
            background-color: #1e3a5f;
        }
        
        /* Dataframe */
        .dataframe {
            background-color: #1e3a5f !important;
            color: #e3f2fd !important;
        }
        
        /* Info boxes */
        .stAlert {
            background-color: #1e3a5f;
            border: 1px solid #2e5a8a;
            color: #e3f2fd;
        }
        
        /* Sidebar logo/title */
        .sidebar-title {
            font-size: 22px;
            font-weight: bold;
            color: #64b5f6;
            text-align: center;
            padding: 15px 0;
            margin-bottom: 15px;
        }
        
        /* Menu items */
        .sidebar-menu-item {
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            cursor: pointer;
            transition: background-color 0.3s;
        }
        
        .sidebar-menu-item:hover {
            background-color: #1e3a5f;
        }
        
        /* Custom divider */
        hr {
            border-color: #2e5a8a;
        }
        </style>
    """, unsafe_allow_html=True)
