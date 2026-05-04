from flask import Flask, request, jsonify, send_from_directory
import pandas as pd
import os

# Get paths
DESKTOP_PATH = os.path.join(os.path.expanduser('~'), 'Desktop')
PROJECT_PATH = os.path.join(DESKTOP_PATH, 'society-fund-manager')
FRONTEND_PATH = os.path.join(PROJECT_PATH, 'frontend')
DOWNLOADS_PATH = os.path.join(os.path.expanduser('~'), 'Downloads')

# Create Flask app
app = Flask(__name__, 
           static_folder=FRONTEND_PATH,
           template_folder=FRONTEND_PATH)

# Import after app creation
from backend.database import get_db, init_db, add_sample_data, DB_PATH
from backend.models import House, Payment

@app.route('/')
def index():
    return send_from_directory(FRONTEND_PATH, 'index.html')

@app.route('/<path:path>')
def static_files(path):
    return send_from_directory(FRONTEND_PATH, path)

@app.route('/api/init')
def init():
    try:
        init_db()
        add_sample_data()
        return jsonify({'status': 'success', 'message': 'Database initialized'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/houses')
def get_houses():
    try:
        month = request.args.get('month', 'April 2026')
        show_inactive = request.args.get('show_inactive', 'false').lower() == 'true'
        houses = House.get_all_with_payments(month, show_inactive)
        return jsonify(houses)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/houses', methods=['POST'])
def add_house():
    try:
        data = request.json
        result = House.add(
            data['house_number'],
            data['owner_name'],
            data['phone'],
            data['monthly_fund']
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/houses/<int:house_id>', methods=['PUT'])
def update_house(house_id):
    try:
        data = request.json
        result = House.update(
            house_id,
            data['house_number'],
            data['owner_name'],
            data['phone'],
            data['monthly_fund']
        )
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/houses/<int:house_id>', methods=['DELETE'])
def delete_house(house_id):
    try:
        result = House.delete(house_id)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/houses/<int:house_id>/toggle', methods=['POST'])
def toggle_active(house_id):
    try:
        data = request.json
        result = House.toggle_active(house_id, data['is_active'])
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/pay', methods=['POST'])
def toggle_payment():
    try:
        data = request.json
        success = Payment.toggle(
            house_id=data['house_id'],
            month=data['month'],
            year=data['year'],
            amount=data['amount'],
            status=data['status']
        )
        if success:
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Failed to update payment'}), 500
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export')
def export_excel():
    try:
        month = request.args.get('month', 'April 2026')
        year = request.args.get('year', '2026')
        
        print(f"Export requested for: {month}, year: {year}")  # Debug
        
        # Get all houses including inactive for complete record
        houses = House.get_all_with_payments(month, show_inactive=True)
        
        print(f"Found {len(houses)} houses for export")  # Debug
        
        if len(houses) == 0:
            return jsonify({'success': False, 'error': 'No data found for this month'}), 404
        
        # Prepare data
        data = []
        for h in houses:
            data.append({
                'House Number': h['house_number'],
                'Owner Name': h['owner_name'],
                'Phone Number': h['phone'],
                'Monthly Fund (PKR)': h['monthly_fund'],
                'Member Status': 'Active' if h['is_active'] else 'Inactive',
                'Payment Status': h['status'].upper(),
                'Paid Date': h['paid_date'] if h['paid_date'] else '-',
                'Amount Paid (PKR)': h['monthly_fund'] if h['status'] == 'paid' else 0
            })
        
        df = pd.DataFrame(data)
        
        # Create exports folder in Downloads
        export_dir = os.path.join(DOWNLOADS_PATH, 'SocietyFundReports')
        os.makedirs(export_dir, exist_ok=True)
        
        # Clean filename
        safe_month = month.replace(" ", "_")
        filename = f'Society_Fund_{safe_month}_{year}.xlsx'
        filepath = os.path.join(export_dir, filename)
        
        df.to_excel(filepath, index=False, engine='openpyxl')
        
        print(f"Excel saved to: {filepath}")  # Debug
        
        return jsonify({
            'success': True,
            'filename': filename,
            'path': filepath
        })
    except Exception as e:
        print(f"Export error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/ping')
def ping():
    return jsonify({'status': 'alive'})