"""dashboard.database

Database management for user accounts and system information using SQLite
"""

import sqlite3
import hashlib
import os
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, List, Tuple


class WardenDatabase:
    """Database manager for Warden dashboard using SQLite"""
    
    def __init__(self, db_path: Optional[str] = None):
        """
        Initialize SQLite database connection
        
        Args:
            db_path: Path to SQLite database file. If None, uses default location
        """
        if db_path is None:
            base_dir = Path(__file__).parent.parent
            db_path = base_dir / 'data' / 'warden.db'
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Initialize database
        self._init_database()
    
    def _get_connection(self):
        """Create database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Create database tables if they don't exist"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                full_name TEXT,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # User settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                setting_key TEXT NOT NULL,
                setting_value TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                UNIQUE(user_id, setting_key)
            )
        ''')
        
        # Session logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS session_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                logout_time TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # System settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                setting_key TEXT UNIQUE NOT NULL,
                setting_value TEXT,
                description TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create indexes
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_username ON users(username)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_session_user ON session_logs(user_id)')
        
        conn.commit()
        
        # Create default admin user if no users exist
        cursor.execute('SELECT COUNT(*) FROM users')
        if cursor.fetchone()[0] == 0:
            self._create_default_admin(cursor)
            conn.commit()
        
        cursor.close()
        conn.close()
    
    def _create_default_admin(self, cursor):
        """Create default admin user"""
        password_hash = self._hash_password('admin')
        cursor.execute('''
            INSERT INTO users (username, password_hash, email, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', password_hash, 'admin@warden.local', 'Administrator', 'admin'))
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """
        Authenticate user with username and password
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User dictionary if authentication successful, None otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            password_hash = self._hash_password(password)
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, is_active
                FROM users
                WHERE username = ? AND password_hash = ? AND is_active = 1
            ''', (username, password_hash))
            
            row = cursor.fetchone()
            
            if row:
                # Update last login
                cursor.execute('''
                    UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
                ''', (row['id'],))
                conn.commit()
                user = dict(row)
            else:
                user = None
            
            cursor.close()
            conn.close()
            return user
            
        except Exception as e:
            print(f"Error authenticating user: {e}")
            return None
    
    def create_user(self, username: str, password: str, email: str = None, 
                   full_name: str = None, role: str = 'user') -> Tuple[bool, str]:
        """
        Create new user
        
        Args:
            username: Username
            password: Plain text password
            email: Email address
            full_name: Full name
            role: User role (admin/user)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            password_hash = self._hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, email, full_name, role)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, password_hash, email, full_name, role))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True, "User created successfully"
            
        except sqlite3.IntegrityError:
            return False, "Username already exists"
        except Exception as e:
            return False, f"Error creating user: {str(e)}"
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user information by username"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login, is_active
                FROM users WHERE username = ?
            ''', (username,))
            
            row = cursor.fetchone()
            user = dict(row) if row else None
            
            cursor.close()
            conn.close()
            return user
            
        except Exception as e:
            print(f"Error getting user: {e}")
            return None
    
    def update_user(self, username: str, **kwargs) -> Tuple[bool, str]:
        """
        Update user information
        
        Args:
            username: Username
            **kwargs: Fields to update (email, full_name, role, is_active)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            allowed_fields = ['email', 'full_name', 'role', 'is_active']
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    updates.append(f"{key} = ?")
                    values.append(value)
            
            if not updates:
                return False, "No valid fields to update"
            
            values.append(username)
            query = f"UPDATE users SET {', '.join(updates)} WHERE username = ?"
            
            cursor.execute(query, values)
            conn.commit()
            cursor.close()
            conn.close()
            return True, "User updated successfully"
            
        except Exception as e:
            return False, f"Error updating user: {str(e)}"
    
    def change_password(self, username: str, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Change user password"""
        # Verify old password
        if not self.authenticate_user(username, old_password):
            return False, "Invalid current password"
        
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            new_hash = self._hash_password(new_password)
            cursor.execute('''
                UPDATE users SET password_hash = ? WHERE username = ?
            ''', (new_hash, username))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True, "Password changed successfully"
            
        except Exception as e:
            return False, f"Error changing password: {str(e)}"
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login, is_active
                FROM users ORDER BY created_at DESC
            ''')
            
            rows = cursor.fetchall()
            users = [dict(row) for row in rows]
            
            cursor.close()
            conn.close()
            return users
            
        except Exception as e:
            print(f"Error getting all users: {e}")
            return []
    
    def delete_user(self, username: str) -> Tuple[bool, str]:
        """Delete user (soft delete - set is_active to 0)"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE users SET is_active = 0 WHERE username = ?', (username,))
            conn.commit()
            cursor.close()
            conn.close()
            return True, "User deactivated successfully"
            
        except Exception as e:
            return False, f"Error deactivating user: {str(e)}"
    
    def get_user_setting(self, user_id: int, setting_key: str) -> Optional[str]:
        """Get user setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT setting_value FROM user_settings 
                WHERE user_id = ? AND setting_key = ?
            ''', (user_id, setting_key))
            
            row = cursor.fetchone()
            value = row[0] if row else None
            
            cursor.close()
            conn.close()
            return value
            
        except Exception as e:
            print(f"Error getting user setting: {e}")
            return None
    
    def set_user_setting(self, user_id: int, setting_key: str, setting_value: str) -> bool:
        """Set user setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO user_settings (user_id, setting_key, setting_value)
                VALUES (?, ?, ?)
            ''', (user_id, setting_key, setting_value))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error setting user setting: {e}")
            return False
    
    def log_session(self, user_id: int, ip_address: str = None, user_agent: str = None) -> int:
        """Log user session"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO session_logs (user_id, ip_address, user_agent)
                VALUES (?, ?, ?)
            ''', (user_id, ip_address, user_agent))
            
            session_id = cursor.lastrowid
            conn.commit()
            cursor.close()
            conn.close()
            
            return session_id
            
        except Exception as e:
            print(f"Error logging session: {e}")
            return 0
    
    def close_session(self, session_id: int):
        """Close user session"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE session_logs SET logout_time = CURRENT_TIMESTAMP WHERE id = ?
            ''', (session_id,))
            
            conn.commit()
            cursor.close()
            conn.close()
            
        except Exception as e:
            print(f"Error closing session: {e}")
    
    def get_system_setting(self, setting_key: str) -> Optional[str]:
        """Get system setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT setting_value FROM system_settings WHERE setting_key = ?
            ''', (setting_key,))
            
            row = cursor.fetchone()
            value = row[0] if row else None
            
            cursor.close()
            conn.close()
            return value
            
        except Exception as e:
            print(f"Error getting system setting: {e}")
            return None
    
    def set_system_setting(self, setting_key: str, setting_value: str, description: str = None) -> bool:
        """Set system setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT OR REPLACE INTO system_settings (setting_key, setting_value, description, updated_at)
                VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ''', (setting_key, setting_value, description))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error setting system setting: {e}")
            return False
    
    def update_user_password(self, user_id: int, password_hash: str) -> bool:
        """Update user password by user ID"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE users SET password_hash = ? WHERE id = ?
            ''', (password_hash, user_id))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
            
        except Exception as e:
            print(f"Error updating password: {e}")
            return False
    
    def get_user_sessions(self, user_id: int, limit: int = 10) -> List[Dict]:
        """Get user session history"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, login_time, logout_time, ip_address, user_agent
                FROM session_logs 
                WHERE user_id = ?
                ORDER BY login_time DESC
                LIMIT ?
            ''', (user_id, limit))
            
            rows = cursor.fetchall()
            sessions = [dict(row) for row in rows]
            
            cursor.close()
            conn.close()
            return sessions
            
        except Exception as e:
            print(f"Error getting user sessions: {e}")
            return []


# Singleton instance
_db_instance = None

def get_database() -> WardenDatabase:
    """Get database singleton instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = WardenDatabase()
    return _db_instance

    
    def _get_connection(self):
        """Create database connection"""
        try:
            conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                port=self.port
            )
            return conn
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            raise
    
    def _init_database(self):
        """Create database and tables if they don't exist"""
        try:
            # Connect without database to create it
            conn = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                port=self.port
            )
            cursor = conn.cursor()
            
            # Create database if not exists
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database}")
            cursor.execute(f"USE {self.database}")
            
            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    password_hash VARCHAR(64) NOT NULL,
                    email VARCHAR(100),
                    full_name VARCHAR(100),
                    role VARCHAR(20) DEFAULT 'user',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP NULL,
                    is_active BOOLEAN DEFAULT TRUE,
                    INDEX idx_username (username),
                    INDEX idx_email (email)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            # User settings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS user_settings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    setting_key VARCHAR(100) NOT NULL,
                    setting_value TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    UNIQUE KEY unique_user_setting (user_id, setting_key)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            # Session logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS session_logs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    logout_time TIMESTAMP NULL,
                    ip_address VARCHAR(45),
                    user_agent TEXT,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    INDEX idx_user_id (user_id),
                    INDEX idx_login_time (login_time)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            # System settings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_settings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    setting_key VARCHAR(100) UNIQUE NOT NULL,
                    setting_value TEXT,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    INDEX idx_setting_key (setting_key)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''')
            
            conn.commit()
            
            # Create default admin user if no users exist
            cursor.execute('SELECT COUNT(*) FROM users')
            if cursor.fetchone()[0] == 0:
                self._create_default_admin(cursor)
                conn.commit()
            
            cursor.close()
            conn.close()
            
        except Error as e:
            print(f"Error initializing database: {e}")
            raise
    
    def _create_default_admin(self, cursor):
        """Create default admin user"""
        password_hash = self._hash_password('admin')
        cursor.execute('''
            INSERT INTO users (username, password_hash, email, full_name, role)
            VALUES (%s, %s, %s, %s, %s)
        ''', ('admin', password_hash, 'admin@warden.local', 'Administrator', 'admin'))
    
    def _hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """
        Authenticate user with username and password
        
        Args:
            username: Username
            password: Plain text password
            
        Returns:
            User dictionary if authentication successful, None otherwise
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor(dictionary=True)
            
            password_hash = self._hash_password(password)
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, is_active
                FROM users
                WHERE username = %s AND password_hash = %s AND is_active = TRUE
            ''', (username, password_hash))
            
            user = cursor.fetchone()
            
            if user:
                # Update last login
                cursor.execute('''
                    UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = %s
                ''', (user['id'],))
                conn.commit()
            
            cursor.close()
            conn.close()
            return user
            
        except Error as e:
            print(f"Error authenticating user: {e}")
            return None
    
    def create_user(self, username: str, password: str, email: str = None, 
                   full_name: str = None, role: str = 'user') -> Tuple[bool, str]:
        """
        Create new user
        
        Args:
            username: Username
            password: Plain text password
            email: Email address
            full_name: Full name
            role: User role (admin/user)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            password_hash = self._hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, email, full_name, role)
                VALUES (%s, %s, %s, %s, %s)
            ''', (username, password_hash, email, full_name, role))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True, "User created successfully"
            
        except mysql.connector.IntegrityError:
            return False, "Username already exists"
        except Error as e:
            return False, f"Error creating user: {str(e)}"
    
    def get_user(self, username: str) -> Optional[Dict]:
        """Get user information by username"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login, is_active
                FROM users WHERE username = %s
            ''', (username,))
            
            user = cursor.fetchone()
            cursor.close()
            conn.close()
            
            return user
            
        except Error as e:
            print(f"Error getting user: {e}")
            return None
    
    def update_user(self, username: str, **kwargs) -> Tuple[bool, str]:
        """
        Update user information
        
        Args:
            username: Username
            **kwargs: Fields to update (email, full_name, role, is_active)
            
        Returns:
            Tuple of (success, message)
        """
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            allowed_fields = ['email', 'full_name', 'role', 'is_active']
            updates = []
            values = []
            
            for key, value in kwargs.items():
                if key in allowed_fields:
                    updates.append(f"{key} = %s")
                    values.append(value)
            
            if not updates:
                return False, "No valid fields to update"
            
            values.append(username)
            query = f"UPDATE users SET {', '.join(updates)} WHERE username = %s"
            
            cursor.execute(query, values)
            conn.commit()
            cursor.close()
            conn.close()
            return True, "User updated successfully"
            
        except Error as e:
            return False, f"Error updating user: {str(e)}"
    
    def change_password(self, username: str, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Change user password"""
        # Verify old password
        if not self.authenticate_user(username, old_password):
            return False, "Invalid current password"
        
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            new_hash = self._hash_password(new_password)
            cursor.execute('''
                UPDATE users SET password_hash = %s WHERE username = %s
            ''', (new_hash, username))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True, "Password changed successfully"
            
        except Error as e:
            return False, f"Error changing password: {str(e)}"
    
    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor(dictionary=True)
            
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login, is_active
                FROM users ORDER BY created_at DESC
            ''')
            
            users = cursor.fetchall()
            cursor.close()
            conn.close()
            
            return users
            
        except Error as e:
            print(f"Error getting all users: {e}")
            return []
    
    def delete_user(self, username: str) -> Tuple[bool, str]:
        """Delete user (soft delete - set is_active to FALSE)"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('UPDATE users SET is_active = FALSE WHERE username = %s', (username,))
            conn.commit()
            cursor.close()
            conn.close()
            return True, "User deactivated successfully"
            
        except Error as e:
            return False, f"Error deactivating user: {str(e)}"
    
    def get_user_setting(self, user_id: int, setting_key: str) -> Optional[str]:
        """Get user setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT setting_value FROM user_settings 
                WHERE user_id = %s AND setting_key = %s
            ''', (user_id, setting_key))
            
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            
            return row[0] if row else None
            
        except Error as e:
            print(f"Error getting user setting: {e}")
            return None
    
    def set_user_setting(self, user_id: int, setting_key: str, setting_value: str) -> bool:
        """Set user setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO user_settings (user_id, setting_key, setting_value)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE setting_value = %s
            ''', (user_id, setting_key, setting_value, setting_value))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
            
        except Error as e:
            print(f"Error setting user setting: {e}")
            return False
    
    def log_session(self, user_id: int, ip_address: str = None, user_agent: str = None) -> int:
        """Log user session"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO session_logs (user_id, ip_address, user_agent)
                VALUES (%s, %s, %s)
            ''', (user_id, ip_address, user_agent))
            
            session_id = cursor.lastrowid
            conn.commit()
            cursor.close()
            conn.close()
            
            return session_id
            
        except Error as e:
            print(f"Error logging session: {e}")
            return 0
    
    def close_session(self, session_id: int):
        """Close user session"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE session_logs SET logout_time = CURRENT_TIMESTAMP WHERE id = %s
            ''', (session_id,))
            
            conn.commit()
            cursor.close()
            conn.close()
            
        except Error as e:
            print(f"Error closing session: {e}")
    
    def get_system_setting(self, setting_key: str) -> Optional[str]:
        """Get system setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT setting_value FROM system_settings WHERE setting_key = %s
            ''', (setting_key,))
            
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            
            return row[0] if row else None
            
        except Error as e:
            print(f"Error getting system setting: {e}")
            return None
    
    def set_system_setting(self, setting_key: str, setting_value: str, description: str = None) -> bool:
        """Set system setting"""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO system_settings (setting_key, setting_value, description)
                VALUES (%s, %s, %s)
                ON DUPLICATE KEY UPDATE setting_value = %s, description = %s, updated_at = CURRENT_TIMESTAMP
            ''', (setting_key, setting_value, description, setting_value, description))
            
            conn.commit()
            cursor.close()
            conn.close()
            return True
            
        except Error as e:
            print(f"Error setting system setting: {e}")
            return False


# Singleton instance
_db_instance = None

def get_database() -> WardenDatabase:
    """Get database singleton instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = WardenDatabase()
    return _db_instance
