import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self):
        self.db_path = 'resumes.db'
        self.ensure_database()
        self.create_table()

    def ensure_database(self):
        """Ensure database file exists and is accessible"""
        try:
            # Try to create connection (will create file if it doesn't exist)
            conn = sqlite3.connect(self.db_path)
            conn.close()
            print(f"✅ Database initialized at: {os.path.abspath(self.db_path)}")
        except Exception as e:
            print(f"❌ Error initializing database: {e}")

    def get_connection(self):
        """Get database connection with error handling"""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.execute("PRAGMA foreign_keys = ON")
            return conn
        except Exception as e:
            print(f"❌ Database connection error: {e}")
            raise

    def create_table(self):
        """Create resumes table if it doesn't exist"""
        query = """
        CREATE TABLE IF NOT EXISTS resumes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            name TEXT,
            email TEXT,
            phone TEXT,
            skills TEXT,
            education TEXT,
            experience TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        try:
            with self.get_connection() as conn:
                conn.execute(query)
                conn.commit()
            print("✅ Database table created/verified successfully")
        except Exception as e:
            print(f"❌ Error creating table: {e}")

    def insert_resume(self, data):
        """Insert resume data into database"""
        query = """
        INSERT INTO resumes (filename, name, email, phone, skills, education, experience)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        # Convert lists to strings for SQLite storage
        skills_str = ','.join(data['skills']) if data['skills'] else ''
        education_str = '|'.join(data['education']) if data['education'] else ''
        
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query, (
                    data['filename'],
                    data['name'],
                    data['email'],
                    data['phone'],
                    skills_str,
                    education_str,
                    data['experience']
                ))
                conn.commit()
                print(f"✅ Resume inserted successfully. ID: {cursor.lastrowid}")
        except Exception as e:
            print(f"❌ Error inserting resume: {e}")
            raise

    def get_all_resumes(self):
        """Get all resumes from database"""
        query = "SELECT * FROM resumes ORDER BY created_at DESC"
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(query)
                results = cursor.fetchall()
                print(f"✅ Retrieved {len(results)} resumes from database")
                return results
        except Exception as e:
            print(f"❌ Error retrieving resumes: {e}")
            return []

    def get_database_info(self):
        """Get database information"""
        info = {
            'path': os.path.abspath(self.db_path),
            'exists': os.path.exists(self.db_path),
            'size': os.path.getsize(self.db_path) if os.path.exists(self.db_path) else 0
        }
        return info