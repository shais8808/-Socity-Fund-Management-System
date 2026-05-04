import sys
import os
import webview
from threading import Thread
from threading import Event

# Get the folder where this script is located
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Add to Python path
sys.path.insert(0, BASE_DIR)

def start_flask(ready_event):
    """Run Flask server in background thread"""
    try:
        # Import here to avoid issues
        from backend.routes import app
        from backend.database import init_db
        
        # Initialize database
        print("Initializing database...")
        init_db()
        
        # Signal ready
        ready_event.set()
        
        # Start Flask
        print("Starting Flask server...")
        app.run(host='127.0.0.1', port=5000, threaded=True, debug=False, use_reloader=False)
        
    except Exception as e:
        print(f"Error starting Flask: {e}")
        import traceback
        traceback.print_exc()

def main():
    print("=" * 50)
    print("🏘️  Society Fund Manager")
    print("=" * 50)
    
    # Event to signal when Flask is ready
    backend_ready = Event()
    
    # Start Flask in background
    flask_thread = Thread(target=start_flask, args=(backend_ready,), daemon=True)
    flask_thread.start()
    
    # Wait for Flask to start (max 15 seconds)
    print("Waiting for server to start...")
    if not backend_ready.wait(timeout=15):
        print("❌ Server failed to start!")
        input("Press Enter to exit...")
        return
    
    print("✅ Server ready! Opening window...")
    
    # Create desktop window
    window = webview.create_window(
        title='Society Fund Manager',
        url='http://127.0.0.1:5000',
        width=1400,
        height=900,
        min_size=(1200, 700),
        resizable=True,
        text_select=True,
        confirm_close=True
    )
    
    # Start GUI
    webview.start(debug=False)

if __name__ == '__main__':
    main()