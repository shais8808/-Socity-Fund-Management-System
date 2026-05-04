
import sqlite3
import os

# Get Desktop path for easy access
DESKTOP_PATH = os.path.join(os.path.expanduser('~'), 'Desktop')
PROJECT_PATH = os.path.join(DESKTOP_PATH, 'society-fund-manager')

# Ensure project folder exists
os.makedirs(PROJECT_PATH, exist_ok=True)

# Database in project folder
DB_PATH = os.path.join(PROJECT_PATH, 'database.db')
BASE_DIR = PROJECT_PATH

def init_db():
    """Initialize database with tables"""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        
        # Check if houses table exists
        c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='houses'")
        houses_exists = c.fetchone()
        
        if houses_exists:
            # Check if is_active column exists
            c.execute("PRAGMA table_info(houses)")
            columns = [column[1] for column in c.fetchall()]
            
            if 'is_active' not in columns:
                print("Adding is_active column to existing houses table...")
                c.execute("ALTER TABLE houses ADD COLUMN is_active INTEGER DEFAULT 1")
                conn.commit()
                print("✅ Column added successfully!")
        else:
            # Houses table - added is_active field
            c.execute('''
                CREATE TABLE IF NOT EXISTS houses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    house_number TEXT UNIQUE NOT NULL,
                    owner_name TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    monthly_fund REAL NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
        
        # Payments table
        c.execute('''
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                house_id INTEGER,
                month TEXT NOT NULL,
                year INTEGER NOT NULL,
                amount REAL NOT NULL,
                status TEXT DEFAULT 'unpaid',
                paid_date TIMESTAMP,
                FOREIGN KEY (house_id) REFERENCES houses (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"✅ Database ready at: {DB_PATH}")
        return True
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        return False

def get_db():
    """Get database connection"""
    return sqlite3.connect(DB_PATH)

def add_sample_data():
    """Add sample houses for testing"""
    try:
        conn = get_db()
        c = conn.cursor()
        
        # sample_houses = [
        #     ('A-101', 'Rajesh Kumar', '+923001234567', 5000),
        #     ('A-102', 'Priya Sharma', '+923001234568', 5000),
        #     ('A-103', 'Amit Patel', '+923001234569', 6000),
        #     ('B-201', 'Sunita Devi', '+923001234570', 5000),
        #     ('B-202', 'Rahul Singh', '+923001234571', 5000),
        # ]
        
        added = 0
        for house in sample_houses:
            try:
                c.execute('''
                    INSERT INTO houses (house_number, owner_name, phone, monthly_fund)
                    VALUES (?, ?, ?, ?)
                ''', house)
                added += 1
            except sqlite3.IntegrityError:
                pass
        
        conn.commit()
        conn.close()
        print(f"✅ Added {added} sample houses!")
        return True
        
    except Exception as e:
        print(f"❌ Error adding sample data: {e}")
        return False