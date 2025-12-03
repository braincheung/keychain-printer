"""
Customer Upload Web App
Flask server for customers to upload photos and create orders.
"""

from flask import Flask, request, render_template
import json
import uuid
from datetime import datetime
from pathlib import Path

app = Flask(__name__)

# Configuration
ORDERS_INCOMING_DIR = Path("orders/incoming")
ORDERS_INCOMING_DIR.mkdir(parents=True, exist_ok=True)

# Allowed image extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}


def allowed_file(filename):
    """Check if file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_order_id():
    """Generate a unique order ID using timestamp and random suffix."""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_suffix = uuid.uuid4().hex[:8]
    return f"{timestamp}_{random_suffix}"


@app.route('/upload', methods=['GET'])
def upload_page():
    """
    Show upload page with layout selection and photo upload.
    """
    source = request.args.get('source', 'online')  # newbury, harvard, or online
    
    # Validate source
    if source not in ['newbury', 'harvard', 'online']:
        source = 'online'
    
    return render_template('upload.html', source=source)


@app.route('/upload', methods=['POST'])
def handle_upload():
    """
    Handle photo upload and save order files.
    """
    # Get form data
    layout = request.form.get('layout', '').strip()
    name = request.form.get('name', '').strip()
    note = request.form.get('note', '').strip()
    source = request.form.get('source', 'online').strip()
    uploaded_file = request.files.get('photo')
    
    # Validate layout
    if layout not in ['fullcut', 'strips']:
        return "Error: Invalid layout. Please choose 'fullcut' or 'strips'.", 400
    
    # Validate source
    if source not in ['newbury', 'harvard', 'online']:
        source = 'online'
    
    # Validate image file
    if not uploaded_file or uploaded_file.filename == '':
        return "Error: No image file provided. Please upload a photo.", 400
    
    if not allowed_file(uploaded_file.filename):
        return "Error: Invalid file type. Please upload a JPEG or PNG image.", 400
    
    # Generate order ID
    order_id = generate_order_id()
    
    # Save image file
    image_filename = f"{order_id}.jpg"
    image_path = ORDERS_INCOMING_DIR / image_filename
    
    try:
        # Save the uploaded file
        uploaded_file.save(str(image_path))
    except Exception as e:
        return f"Error saving image: {str(e)}", 500
    
    # Create order JSON
    order_data = {
        "order_id": order_id,
        "source": source,
        "layout": layout,
        "name": name,
        "note": note,
        "order_created_at": datetime.now().isoformat()
    }
    
    # Save JSON file
    json_filename = f"{order_id}.json"
    json_path = ORDERS_INCOMING_DIR / json_filename
    
    try:
        with open(json_path, 'w') as f:
            json.dump(order_data, f, indent=2)
    except Exception as e:
        # If JSON save fails, try to clean up the image
        if image_path.exists():
            image_path.unlink()
        return f"Error saving order data: {str(e)}", 500
    
    # Return success message
    return """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Order Submitted - Memory Shop</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
                display: flex;
                justify-content: center;
                align-items: center;
                min-height: 100vh;
                margin: 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                padding: 20px;
            }
            .success-box {
                background: white;
                border-radius: 20px;
                padding: 40px;
                text-align: center;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                max-width: 400px;
            }
            h1 {
                color: #667eea;
                margin-bottom: 20px;
            }
            p {
                color: #666;
                font-size: 18px;
                line-height: 1.6;
            }
        </style>
    </head>
    <body>
        <div class="success-box">
            <h1>✓ Order Submitted!</h1>
            <p>Your photo has been sent! Please wait while we prepare your keychain.</p>
        </div>
    </body>
    </html>
    """


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)

