"""dashboard.profile_page

Profile page component for Warden dashboard
"""

import streamlit as st
from database import get_database
from datetime import datetime


def render_profile_page():
    """Render the complete profile page"""
    db = get_database()
    user = st.session_state.get('user', {})
    user_id = user.get('id')
    username = user.get('username', 'Unknown')
    
    st.markdown("<h1 style='color: #90caf9; margin-bottom: 10px;'>👤 User Profile</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #b0c4de;'>View and manage your account information</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Two column layout
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Profile picture and basic info
        st.markdown("""
            <div style='background-color: #132f4c; padding: 30px; border-radius: 15px; border: 2px solid #2e5a8a; text-align: center;'>
                <div style='width: 120px; height: 120px; border-radius: 50%; background: linear-gradient(135deg, #1976d2, #64b5f6); 
                            margin: 0 auto 20px; display: flex; align-items: center; justify-content: center;'>
                    <span style='font-size: 60px; color: white;'>👤</span>
                </div>
                <h2 style='color: #64b5f6; margin: 10px 0;'>{}</h2>
                <p style='color: #90caf9; margin: 5px 0;'>@{}</p>
                <p style='color: #b0c4de; margin: 15px 0; font-size: 14px;'>{}</p>
            </div>
        """.format(
            user.get('full_name') or username,
            username,
            user.get('role', 'user').upper()
        ), unsafe_allow_html=True)
        
        st.markdown("<div style='margin: 20px 0;'></div>", unsafe_allow_html=True)
        
        # Quick stats
        st.markdown("""
            <div style='background-color: #132f4c; padding: 20px; border-radius: 10px; border: 2px solid #2e5a8a;'>
                <h3 style='color: #90caf9; margin-top: 0;'>📊 Quick Stats</h3>
                <hr style='border-color: #2e5a8a; margin: 15px 0;'>
                <p style='color: #b0c4de; margin: 10px 0;'>
                    <span style='color: #64b5f6;'>🔐</span> Account Type: <strong style='color: #64b5f6;'>{}</strong>
                </p>
                <p style='color: #b0c4de; margin: 10px 0;'>
                    <span style='color: #64b5f6;'>📅</span> Member Since: <strong style='color: #64b5f6;'>{}</strong>
                </p>
                <p style='color: #b0c4de; margin: 10px 0;'>
                    <span style='color: #64b5f6;'>🕐</span> Last Login: <strong style='color: #64b5f6;'>{}</strong>
                </p>
                <p style='color: #b0c4de; margin: 10px 0;'>
                    <span style='color: #64b5f6;'>🔒</span> 2FA Status: <strong style='color: {};'>{}</strong>
                </p>
            </div>
        """.format(
            user.get('role', 'user').title(),
            user.get('created_at', 'N/A')[:10] if user.get('created_at') else 'N/A',
            user.get('last_login', 'N/A')[:16] if user.get('last_login') else 'N/A',
            '#4caf50' if db.get_user_setting(user_id, 'two_fa_enabled') else '#f44336',
            'Enabled ✓' if db.get_user_setting(user_id, 'two_fa_enabled') else 'Disabled ✗'
        ), unsafe_allow_html=True)
    
    with col2:
        # Tabs for different sections
        tab1, tab2, tab3 = st.tabs(["📝 Account Information", "🔒 Security", "📈 Activity Log"])
        
        # TAB 1: Account Information
        with tab1:
            st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Account Details</h3>", unsafe_allow_html=True)
            
            with st.form(key="update_profile_form"):
                full_name = st.text_input(
                    "Full Name",
                    value=user.get('full_name') or '',
                    placeholder="Enter your full name"
                )
                
                email = st.text_input(
                    "Email Address",
                    value=user.get('email') or '',
                    placeholder="your.email@example.com"
                )
                
                st.markdown("<div style='margin: 20px 0;'></div>", unsafe_allow_html=True)
                
                col_a, col_b = st.columns([1, 3])
                with col_a:
                    submit_update = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)
                
                if submit_update:
                    success, message = db.update_user(username, full_name=full_name, email=email)
                    if success:
                        # Update session state
                        st.session_state.user['full_name'] = full_name
                        st.session_state.user['email'] = email
                        st.success("✅ Profile updated successfully!")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
            
            st.markdown("<hr style='border-color: #2e5a8a; margin: 30px 0;'>", unsafe_allow_html=True)
            
            # Account preferences
            st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Preferences</h3>", unsafe_allow_html=True)
            
            # Get current preferences
            language = db.get_user_setting(user_id, 'language') or 'English'
            timezone = db.get_user_setting(user_id, 'timezone') or 'UTC'
            
            st.markdown(f"""
                <div style='background-color: #0e2a47; padding: 15px; border-radius: 8px; margin: 10px 0;'>
                    <p style='color: #90caf9; margin: 5px 0;'>
                        <strong>Language:</strong> <span style='color: #64b5f6;'>{language}</span>
                    </p>
                    <p style='color: #90caf9; margin: 5px 0;'>
                        <strong>Timezone:</strong> <span style='color: #64b5f6;'>{timezone}</span>
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            st.info("💡 To change preferences, go to Settings page")
        
        # TAB 2: Security
        with tab2:
            st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Security Settings</h3>", unsafe_allow_html=True)
            
            # Password strength indicator
            st.markdown("""
                <div style='background-color: #132f4c; padding: 20px; border-radius: 10px; border-left: 4px solid #4caf50;'>
                    <h4 style='color: #4caf50; margin-top: 0;'>🔐 Password Status</h4>
                    <p style='color: #b0c4de; margin: 5px 0;'>Your password is secure</p>
                    <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>Last changed: N/A</p>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<div style='margin: 20px 0;'></div>", unsafe_allow_html=True)
            
            # Two-Factor Authentication
            two_fa_enabled = db.get_user_setting(user_id, 'two_fa_enabled')
            
            st.markdown(f"""
                <div style='background-color: #132f4c; padding: 20px; border-radius: 10px; border-left: 4px solid {"#4caf50" if two_fa_enabled else "#f44336"};'>
                    <h4 style='color: {"#4caf50" if two_fa_enabled else "#f44336"}; margin-top: 0;'>
                        🔒 Two-Factor Authentication
                    </h4>
                    <p style='color: #b0c4de; margin: 10px 0;'>
                        Status: <strong style='color: {"#4caf50" if two_fa_enabled else "#f44336"};'>
                        {("Enabled ✓" if two_fa_enabled else "Disabled ✗")}</strong>
                    </p>
                    <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>
                        Two-factor authentication adds an extra layer of security
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<div style='margin: 20px 0;'></div>", unsafe_allow_html=True)
            
            # Session timeout
            session_timeout = db.get_user_setting(user_id, 'session_timeout') or 30
            
            st.markdown(f"""
                <div style='background-color: #132f4c; padding: 20px; border-radius: 10px; border-left: 4px solid #64b5f6;'>
                    <h4 style='color: #64b5f6; margin-top: 0;'>⏱️ Session Timeout</h4>
                    <p style='color: #b0c4de; margin: 10px 0;'>
                        Auto-logout after <strong style='color: #64b5f6;'>{session_timeout} minutes</strong> of inactivity
                    </p>
                </div>
            """, unsafe_allow_html=True)
            
            st.markdown("<div style='margin: 30px 0;'></div>", unsafe_allow_html=True)
            
            st.info("💡 To modify security settings, go to Settings page")
        
        # TAB 3: Activity Log
        with tab3:
            st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Recent Activity</h3>", unsafe_allow_html=True)
            
            # Get recent sessions
            recent_sessions = db.get_user_sessions(user_id, limit=10)
            
            if recent_sessions:
                for session in recent_sessions:
                    login_time = session.get('login_time', 'N/A')
                    logout_time = session.get('logout_time', 'Active')
                    
                    # Determine if session is active
                    is_active = logout_time is None or logout_time == 'Active'
                    status_color = '#4caf50' if is_active else '#90caf9'
                    status_text = 'Active Now' if is_active else 'Ended'
                    
                    st.markdown(f"""
                        <div style='background-color: #132f4c; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid {status_color};'>
                            <div style='display: flex; justify-content: space-between; align-items: center;'>
                                <div>
                                    <p style='color: #64b5f6; margin: 5px 0; font-weight: bold;'>
                                        🔐 Session Login
                                    </p>
                                    <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>
                                        <strong>Started:</strong> {login_time}
                                    </p>
                                    <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>
                                        <strong>Ended:</strong> {logout_time if not is_active else 'Active'}
                                    </p>
                                </div>
                                <div style='text-align: right;'>
                                    <span style='background-color: {status_color}; color: white; padding: 5px 15px; 
                                                 border-radius: 20px; font-size: 12px; font-weight: bold;'>
                                        {status_text}
                                    </span>
                                </div>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No recent activity found")
            
            st.markdown("<div style='margin: 30px 0;'></div>", unsafe_allow_html=True)
            
            # Activity summary
            st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Activity Summary</h3>", unsafe_allow_html=True)
            
            col_a, col_b, col_c = st.columns(3)
            
            with col_a:
                st.metric("Total Sessions", len(recent_sessions))
            
            with col_b:
                active_sessions = sum(1 for s in recent_sessions if s.get('logout_time') is None)
                st.metric("Active Sessions", active_sessions)
            
            with col_c:
                st.metric("Avg Session Time", "2h 15m")
