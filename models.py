import sqlite3
from backend.database import get_db

class House:
    @staticmethod
    def get_all_with_payments(month, show_inactive=False):
        """Get all houses with payment status for specific month"""
        try:
            db = get_db()
            
            # Parse month string: "April 2026" -> month="April", year=2026
            month_parts = month.strip().split()
            if len(month_parts) >= 2:
                month_name = month_parts[0]
                year = int(month_parts[1])
            else:
                # Fallback if format is different
                month_name = month
                year = 2026
            
            print(f"Querying for month: {month_name}, year: {year}")  # Debug
            
            # Build query based on whether to show inactive
            if show_inactive:
                query = '''
                    SELECT h.*, p.status, p.paid_date, p.id as payment_id
                    FROM houses h
                    LEFT JOIN payments p ON h.id = p.house_id AND p.month = ? AND p.year = ?
                    ORDER BY h.house_number
                '''
                cursor = db.execute(query, (month_name, year))
            else:
                query = '''
                    SELECT h.*, p.status, p.paid_date, p.id as payment_id
                    FROM houses h
                    LEFT JOIN payments p ON h.id = p.house_id AND p.month = ? AND p.year = ?
                    WHERE h.is_active = 1
                    ORDER BY h.house_number
                '''
                cursor = db.execute(query, (month_name, year))
            
            houses = []
            for row in cursor.fetchall():
                houses.append({
                    'id': row[0],
                    'house_number': row[1],
                    'owner_name': row[2],
                    'phone': row[3],
                    'monthly_fund': row[4],
                    'is_active': row[5],
                    'created_at': row[6],
                    'status': row[7] or 'unpaid',
                    'paid_date': row[8],
                    'payment_id': row[9]
                })
            db.close()
            return houses
        except Exception as e:
            print(f"Error getting houses: {e}")
            import traceback
            traceback.print_exc()
            return []
    
    @staticmethod
    def add(house_number, owner_name, phone, monthly_fund):
        """Add new house"""
        try:
            db = get_db()
            c = db.cursor()
            c.execute('''
                INSERT INTO houses (house_number, owner_name, phone, monthly_fund, is_active)
                VALUES (?, ?, ?, ?, 1)
            ''', (house_number, owner_name, phone, monthly_fund))
            db.commit()
            house_id = c.lastrowid
            db.close()
            return {'success': True, 'id': house_id}
        except sqlite3.IntegrityError:
            return {'success': False, 'error': 'House number already exists'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def update(house_id, house_number, owner_name, phone, monthly_fund):
        """Update house details"""
        try:
            db = get_db()
            c = db.cursor()
            c.execute('''
                UPDATE houses 
                SET house_number = ?, owner_name = ?, phone = ?, monthly_fund = ?
                WHERE id = ?
            ''', (house_number, owner_name, phone, monthly_fund, house_id))
            db.commit()
            db.close()
            return {'success': True}
        except sqlite3.IntegrityError:
            return {'success': False, 'error': 'House number already exists'}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def delete(house_id):
        """Delete house and its payments"""
        try:
            db = get_db()
            c = db.cursor()
            c.execute('DELETE FROM payments WHERE house_id = ?', (house_id,))
            c.execute('DELETE FROM houses WHERE id = ?', (house_id,))
            db.commit()
            db.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    @staticmethod
    def toggle_active(house_id, is_active):
        """Toggle active/inactive status"""
        try:
            db = get_db()
            c = db.cursor()
            c.execute('UPDATE houses SET is_active = ? WHERE id = ?', (1 if is_active else 0, house_id))
            db.commit()
            db.close()
            return {'success': True}
        except Exception as e:
            return {'success': False, 'error': str(e)}

class Payment:
    @staticmethod
    def toggle(house_id, month, year, amount, status):
        """Toggle payment status"""
        try:
            db = get_db()
            
            # Ensure month is just the month name, not full string
            if isinstance(month, str) and len(month.split()) > 1:
                month = month.split()[0]
            
            print(f"Toggling payment: house={house_id}, month={month}, year={year}, status={status}")  # Debug
            
            existing = db.execute(
                'SELECT id FROM payments WHERE house_id = ? AND month = ? AND year = ?',
                (house_id, month, year)
            ).fetchone()
            
            if existing:
                paid_date = 'now' if status == 'paid' else None
                db.execute('''
                    UPDATE payments 
                    SET status = ?, paid_date = ?, amount = ?
                    WHERE house_id = ? AND month = ? AND year = ?
                ''', (status, paid_date, amount, house_id, month, year))
            else:
                paid_date = 'now' if status == 'paid' else None
                db.execute('''
                    INSERT INTO payments (house_id, month, year, amount, status, paid_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (house_id, month, year, amount, status, paid_date))
            
            db.commit()
            db.close()
            print("Payment toggle successful")
            return True
        except Exception as e:
            print(f"Error toggling payment: {e}")
            import traceback
            traceback.print_exc()
            return False

