"""
Database Setup Script
Automatically creates database and loads schema
"""
import psycopg2
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
import sys

def create_database():
    """Create the fitness_club database"""
    try:
        # Connect to PostgreSQL server (to postgres database)
        conn = psycopg2.connect(
            host='localhost',
            port='5432',
            user='postgres',
            password='1234'
        )
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute("SELECT 1 FROM pg_database WHERE datname='fitness_club'")
        exists = cursor.fetchone()
        
        if exists:
            print("✓ Database 'fitness_club' already exists")
        else:
            # Create database
            cursor.execute("CREATE DATABASE fitness_club")
            print("✓ Database 'fitness_club' created successfully")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Error creating database: {str(e)}")
        return False

def load_schema():
    """Load schema.sql into the database"""
    try:
        # Connect to fitness_club database
        conn = psycopg2.connect(
            host='localhost',
            port='5432',
            database='fitness_club',
            user='postgres',
            password='1234'  # Your password from config.py
        )
        cursor = conn.cursor()
        
        # Read and execute schema.sql
        print("\nLoading schema...")
        with open('schema.sql', 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        cursor.execute(schema_sql)
        conn.commit()
        
        print("✓ Schema loaded successfully")
        print("✓ All tables, views, triggers, and indexes created")
        print("✓ Sample data inserted")
        
        # Verify tables
        cursor.execute("""
            SELECT tablename FROM pg_tables 
            WHERE schemaname='public' 
            ORDER BY tablename
        """)
        tables = cursor.fetchall()
        
        print(f"\n✓ Created {len(tables)} tables:")
        for table in tables:
            print(f"   - {table[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"✗ Error loading schema: {str(e)}")
        return False

def main():
    """Main setup function"""
    print("="*60)
    print("  Database Setup - Health & Fitness Club Management System")
    print("="*60)
    
    print("\nStep 1: Creating database...")
    if not create_database():
        print("\n✗ Setup failed at database creation")
        sys.exit(1)
    
    print("\nStep 2: Loading schema and sample data...")
    if not load_schema():
        print("\n✗ Setup failed at schema loading")
        sys.exit(1)
    
    print("\n" + "="*60)
    print("  ✓ SETUP COMPLETE!")
    print("="*60)
    print("\nYou can now run:")
    print("  - python main.py        (Interactive CLI)")
    print("  - python demo_script.py (Automated demo)")
    print("\nSample login IDs:")
    print("  Members: 1, 2, 3")
    print("  Trainers: 1, 2")
    print("  Admin: 1")
    print()

if __name__ == "__main__":
    main()

