"""dashboard.settings_page

Settings page component for Warden dashboard
"""

import streamlit as st
from database import get_database
import hashlib


def render_settings():
    """Render the settings page"""
    
    db = get_database()
    user = st.session_state.get('user', {})
    user_id = user.get('id')
    
    st.markdown("<h1 style='color: #90caf9; margin-bottom: 30px;'>⚙️ Settings</h1>", unsafe_allow_html=True)
    
    # Create tabs for different settings sections
    tab1, tab2, tab3 = st.tabs(["🌐 General Preferences", "🔔 Notifications", "🔒 Account Security"])
    
    # TAB 1: GENERAL PREFERENCES
    with tab1:
        st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>General Preferences</h3>", unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # Language
            current_language = db.get_user_setting(user_id, 'language') or 'English'
            language = st.selectbox(
                "Language",
                ["English", "Italian", "Spanish", "French", "German"],
                index=["English", "Italian", "Spanish", "French", "German"].index(current_language)
            )
            
            # Timezone
            current_timezone = db.get_user_setting(user_id, 'timezone') or 'UTC'
            timezone = st.selectbox(
                "Timezone",
                ["UTC", "Europe/Rome", "Europe/London", "America/New_York", "America/Los_Angeles", "Asia/Tokyo"],
                index=["UTC", "Europe/Rome", "Europe/London", "America/New_York", "America/Los_Angeles", "Asia/Tokyo"].index(current_timezone)
            )
        
        with col2:
            # Date format
            current_date_format = db.get_user_setting(user_id, 'date_format') or 'DD/MM/YYYY'
            date_format = st.selectbox(
                "Date Format",
                ["DD/MM/YYYY", "MM/DD/YYYY", "YYYY-MM-DD"],
                index=["DD/MM/YYYY", "MM/DD/YYYY", "YYYY-MM-DD"].index(current_date_format)
            )
            
            # Time format
            current_time_format = db.get_user_setting(user_id, 'time_format') or '24h'
            time_format = st.selectbox(
                "Time Format",
                ["24h", "12h (AM/PM)"],
                index=["24h", "12h (AM/PM)"].index(current_time_format)
            )
        
        # Theme
        current_theme = db.get_user_setting(user_id, 'theme') or 'Dark Blue'
        theme = st.selectbox(
            "Theme",
            ["Dark Blue", "Dark Blue Light", "Dark Blue Intense"],
            index=["Dark Blue", "Dark Blue Light", "Dark Blue Intense"].index(current_theme)
        )
        
        if st.button("💾 Save General Preferences", type="primary"):
            db.set_user_setting(user_id, 'language', language)
            db.set_user_setting(user_id, 'timezone', timezone)
            db.set_user_setting(user_id, 'date_format', date_format)
            db.set_user_setting(user_id, 'time_format', time_format)
            db.set_user_setting(user_id, 'theme', theme)
            st.success("✅ General preferences saved successfully!")
            st.rerun()
    
    # TAB 2: NOTIFICATIONS
    with tab2:
        st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Notification Settings</h3>", unsafe_allow_html=True)
        
        # Enable notifications
        notifications_enabled = db.get_user_setting(user_id, 'notifications_enabled')
        notifications_enabled = st.checkbox(
            "Enable Notifications",
            value=notifications_enabled if notifications_enabled is not None else True
        )
        
        if notifications_enabled:
            st.markdown("<h4 style='color: #90caf9; margin-top: 20px;'>Notification Types</h4>", unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                notify_success = db.get_user_setting(user_id, 'notify_success')
                notify_success = st.checkbox(
                    "Success Messages",
                    value=notify_success if notify_success is not None else True
                )
                
                notify_warnings = db.get_user_setting(user_id, 'notify_warnings')
                notify_warnings = st.checkbox(
                    "Warning Messages",
                    value=notify_warnings if notify_warnings is not None else True
                )
            
            with col2:
                notify_errors = db.get_user_setting(user_id, 'notify_errors')
                notify_errors = st.checkbox(
                    "Error Messages",
                    value=notify_errors if notify_errors is not None else True
                )
                
                notify_info = db.get_user_setting(user_id, 'notify_info')
                notify_info = st.checkbox(
                    "Info Messages",
                    value=notify_info if notify_info is not None else True
                )
            
            st.markdown("<h4 style='color: #90caf9; margin-top: 20px;'>Additional Options</h4>", unsafe_allow_html=True)
            
            notification_sound = db.get_user_setting(user_id, 'notification_sound')
            notification_sound = st.checkbox(
                "Play Sound on Notifications",
                value=notification_sound if notification_sound is not None else False
            )
            
            desktop_notifications = db.get_user_setting(user_id, 'desktop_notifications')
            desktop_notifications = st.checkbox(
                "Desktop Notifications",
                value=desktop_notifications if desktop_notifications is not None else False
            )
        
        if st.button("💾 Save Notification Settings", type="primary"):
            db.set_user_setting(user_id, 'notifications_enabled', notifications_enabled)
            if notifications_enabled:
                db.set_user_setting(user_id, 'notify_success', notify_success)
                db.set_user_setting(user_id, 'notify_warnings', notify_warnings)
                db.set_user_setting(user_id, 'notify_errors', notify_errors)
                db.set_user_setting(user_id, 'notify_info', notify_info)
                db.set_user_setting(user_id, 'notification_sound', notification_sound)
                db.set_user_setting(user_id, 'desktop_notifications', desktop_notifications)
            st.success("✅ Notification settings saved successfully!")
            st.rerun()
    
    # TAB 3: ACCOUNT SECURITY
    with tab3:
        st.markdown("<h3 style='color: #64b5f6; margin-top: 20px;'>Account Security</h3>", unsafe_allow_html=True)
        
        # Change Password Section
        st.markdown("<h4 style='color: #90caf9; margin-top: 20px;'>Change Password</h4>", unsafe_allow_html=True)
        
        with st.form(key="change_password_form"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            submit_password = st.form_submit_button("🔑 Change Password", type="primary")
            
            if submit_password:
                if not current_password or not new_password or not confirm_password:
                    st.error("❌ Please fill all password fields")
                elif new_password != confirm_password:
                    st.error("❌ New passwords do not match")
                elif len(new_password) < 6:
                    st.error("❌ New password must be at least 6 characters")
                else:
                    # Verify current password
                    user_data = db.authenticate_user(user['username'], current_password)
                    if user_data:
                        # Update password
                        password_hash = hashlib.sha256(new_password.encode()).hexdigest()
                        db.update_user_password(user_id, password_hash)
                        st.success("✅ Password changed successfully!")
                    else:
                        st.error("❌ Current password is incorrect")
        
        st.markdown("<hr style='border-color: #2e5a8a; margin: 30px 0;'>", unsafe_allow_html=True)
        
        # Two-Factor Authentication Section
        st.markdown("<h4 style='color: #90caf9; margin-top: 20px;'>Two-Factor Authentication (2FA)</h4>", unsafe_allow_html=True)
        
        two_fa_enabled = db.get_user_setting(user_id, 'two_fa_enabled')
        two_fa_enabled = two_fa_enabled if two_fa_enabled is not None else False
        
        col1, col2 = st.columns([3, 1])
        with col1:
            st.markdown(f"""
                <p style='color: #b0c4de;'>
                    Two-factor authentication adds an extra layer of security to your account.
                    <br>Status: <strong style='color: {"#4caf50" if two_fa_enabled else "#f44336"};'>
                    {"Enabled ✓" if two_fa_enabled else "Disabled ✗"}</strong>
                </p>
            """, unsafe_allow_html=True)
        
        with col2:
            if two_fa_enabled:
                if st.button("🔓 Disable 2FA", use_container_width=True):
                    db.set_user_setting(user_id, 'two_fa_enabled', False)
                    st.success("✅ 2FA disabled")
                    st.rerun()
            else:
                if st.button("🔐 Enable 2FA", use_container_width=True, type="primary"):
                    db.set_user_setting(user_id, 'two_fa_enabled', True)
                    st.success("✅ 2FA enabled")
                    st.rerun()
        
        st.markdown("<hr style='border-color: #2e5a8a; margin: 30px 0;'>", unsafe_allow_html=True)
        
        # Session Timeout Section
        st.markdown("<h4 style='color: #90caf9; margin-top: 20px;'>Session Settings</h4>", unsafe_allow_html=True)
        
        current_timeout = db.get_user_setting(user_id, 'session_timeout') or 30
        session_timeout = st.slider(
            "Auto Logout After Inactivity (minutes)",
            min_value=5,
            max_value=120,
            value=int(current_timeout),
            step=5
        )
        
        require_password_critical = db.get_user_setting(user_id, 'require_password_critical')
        require_password_critical = st.checkbox(
            "Require password for critical actions",
            value=require_password_critical if require_password_critical is not None else True
        )
        
        if st.button("💾 Save Security Settings", type="primary"):
            db.set_user_setting(user_id, 'session_timeout', session_timeout)
            db.set_user_setting(user_id, 'require_password_critical', require_password_critical)
            st.success("✅ Security settings saved successfully!")
            st.rerun()
        
        st.markdown("<hr style='border-color: #2e5a8a; margin: 30px 0;'>", unsafe_allow_html=True)
        
        # Activity Log
        st.markdown("<h4 style='color: #90caf9; margin-top: 20px;'>Recent Activity</h4>", unsafe_allow_html=True)
        
        recent_sessions = db.get_user_sessions(user_id, limit=5)
        
        if recent_sessions:
            for session in recent_sessions:
                login_time = session['login_time']
                logout_time = session.get('logout_time', 'Active')
                
                st.markdown(f"""
                    <div style='background-color: #132f4c; padding: 10px; margin: 5px 0; border-radius: 5px; border-left: 3px solid #64b5f6;'>
                        <p style='color: #90caf9; margin: 0;'>
                            <strong>Login:</strong> {login_time} &nbsp;|&nbsp; 
                            <strong>Logout:</strong> {logout_time}
                        </p>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No recent activity found")
