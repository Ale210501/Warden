"""dashboard.login_page

Login page component for Warden dashboard
"""

import streamlit as st
from pathlib import Path
from database import get_database


def render_login():
    """Render the login page"""
    
    # Get database instance
    db = get_database()

    # Custom CSS to style the form container and input fields
    st.markdown("""
        <style>
        /* Target the st.form container specifically */
        [data-testid="stForm"] {
            background-color: #0e2a47;
            padding: 40px;
            border-radius: 15px;
            border: 1px solid #2e5a8a;
            box-shadow: 0 4px 8px rgba(0, 0, 0, 0.3);
        }

        /* Hide ALL anchor link icons that Streamlit adds to headers */
        h1 > a, h2 > a, h3 > a, h4 > a, h5 > a, h6 > a {
            display: none !important;
            visibility: hidden !important;
            pointer-events: none !important;
        }
        
        /* Additional rule to hide the anchor icon */
        .stMarkdown a[href^="#"] {
            display: none !important;
        }
        
        /* Style for the text input fields */
        div[data-testid="stTextInput"] input {
            background-color: #ffffff !important;
            color: #000000 !important;
            border-radius: 5px;
        }

        /* Style for the placeholder text */
        div[data-testid="stTextInput"] input::placeholder {
            color: #6c757d !important;
            opacity: 1 !important;
        }
        
        /* Style for the input field when it's focused (clicked on) */
        div[data-testid="stTextInput"] input:focus {
            border-color: #64b5f6 !important;
            box-shadow: 0 0 0 0.2rem rgba(100, 181, 246, 0.5) !important;
            outline: none !important;
        }
        
        /* Align checkbox and "Forgot?" link vertically */
        div[data-testid="stHorizontalBlock"] {
            align-items: center;
        }
        </style>
    """, unsafe_allow_html=True)
    
    # Center the login form
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Logo and title
        st.markdown("""
            <div style='text-align: center; padding-top: 50px;'>
                <h1 style='color: #64b5f6; font-size: 48px; margin-bottom: 10px;'>
                    🛡️ WARDEN
                </h1>
                <p style='color: #90caf9; font-size: 18px; margin-bottom: 40px;'>
                    Network Security Monitoring System
                </p>
            </div>
        """, unsafe_allow_html=True)
        
        # Use st.form for a clean, contained login module
        with st.form(key="login_form"):
            st.markdown("<h2 id='signin-header' style='text-align: center; color: #90caf9; margin-bottom: 30px;'>Sign In</h2>", 
                       unsafe_allow_html=True)
            
            # Custom label for Username
            st.markdown("<p style='font-size: 18px; font-weight: 600; color: #90caf9; margin-bottom: 5px;'>Username</p>", unsafe_allow_html=True)
            username = st.text_input(
                "Username_input",
                placeholder="Enter your username",
                key="login_username",
                label_visibility="collapsed"
            )
            
            st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)

            # Custom label for Password
            st.markdown("<p style='font-size: 18px; font-weight: 600; color: #90caf9; margin-bottom: 5px;'>Password</p>", unsafe_allow_html=True)
            password = st.text_input(
                "Password_input",
                type="password",
                placeholder="Enter your password",
                key="login_password",
                label_visibility="collapsed"
            )
            
            # Remember me checkbox and Forgot link
            st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
            col_a, col_b = st.columns([3, 1])
            with col_a:
                remember_me = st.checkbox("Remember me", key="remember_me")
            with col_b:
                st.markdown("<p style='text-align: right;'><a href='#' style='color: #64b5f6; text-decoration: none;'>Forgot?</a></p>", 
                           unsafe_allow_html=True)
            
            st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)

            submitted = st.form_submit_button("🔐 Sign In", use_container_width=True, type="primary")
            
            if submitted:
                if username and password:
                    # Authenticate with database
                    user = db.authenticate_user(username, password)
                    if user:
                        st.session_state.authenticated = True
                        st.session_state.user = user
                        st.session_state.username = user['username']
                        st.session_state.user_role = user['role']
                        st.session_state.page = "Home"
                        
                        session_id = db.log_session(user['id'])
                        st.session_state.session_id = session_id
                        
                        st.success(f"✅ Welcome back, {user['full_name'] or user['username']}!")
                        st.rerun()
                    else:
                        st.error("❌ Invalid username or password")
                else:
                    st.warning("⚠️ Please enter username and password")
        
        # Footer
        st.markdown("""
            <div style='text-align: center; margin-top: 30px; padding-top: 20px; 
                        border-top: 1px solid #2e5a8a;'>
                <p style='color: #90caf9; font-size: 14px;'>
                    Don't have an account? 
                    <a href='#' style='color: #64b5f6; text-decoration: none; font-weight: bold;'>
                        Contact Administrator
                    </a>
                </p>
                <p style='color: #5a7a9a; font-size: 12px; margin-top: 20px;'>
                    Warden v1.0 - AI-Powered Network Security © 2025
                </p>
            </div>
        """, unsafe_allow_html=True)

# ... (il resto del file, check_authentication e logout, rimane invariato) ...

def check_authentication():
    """Check if user is authenticated"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    
    return st.session_state.authenticated


def logout():
    """Logout user"""
    db = get_database()
    
    # Close session in database
    if 'session_id' in st.session_state:
        db.close_session(st.session_state.session_id)
    
    # Clear session state
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.username = None
    st.session_state.user_role = None
    st.session_state.session_id = None
    st.session_state.page = "Login"