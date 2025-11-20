"""dashboard.app

Warden - Network Security Monitoring Dashboard
Main application entry point
"""

import streamlit as st
from styles import apply_custom_styles
from sidebar import render_sidebar
from home_page import render_home
from login_page import render_login, check_authentication, logout

# Page configuration
st.set_page_config(
    page_title="Warden - Security Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom styles
apply_custom_styles()


def main():
    """Main application entry point"""
    
    # Check authentication
    if not check_authentication():
        # Hide sidebar for login page
        st.markdown("""
            <style>
            [data-testid="stSidebar"] {
                display: none;
            }
            </style>
        """, unsafe_allow_html=True)
        render_login()
        return
    
    # Render sidebar and get selected page
    page = render_sidebar()
    
    # Render selected page
    if page == "Home":
        render_home()
    elif page == "Alert":
        st.title("🚨 Alert Management")
        st.info("Alert management page - Coming soon")
    elif page == "Honeynet":
        st.title("🕸️ Honeynet")
        st.info("Honeynet monitoring page - Coming soon")
    elif page == "Profile":
        st.title("👤 Profile")
        if 'username' in st.session_state:
            st.write(f"**Logged in as:** {st.session_state.username}")
        st.info("User profile page - Coming soon")
    elif page == "Settings":
        st.title("⚙️ Settings")
        st.info("Settings page - Coming soon")
    elif page == "Logout":
        logout()
        st.rerun()


if __name__ == "__main__":
    main()

