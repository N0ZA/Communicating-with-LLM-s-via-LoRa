from flask import Flask, render_template, request, jsonify
import serial
import time
import re

app = Flask(__name__)
# Adjust 'COM4' to your client-side LilyGo port
ser = serial.Serial('COM9', 115200, timeout=1)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send', methods=['POST'])
def send():
    user_text = request.json.get("message")
    if not user_text:
        return jsonify({"reply": "No message provided"}), 400

    print(f"Sending to LoRa: {user_text}")
    ser.write((user_text + "\n").encode('utf-8'))
    
    # Wait for response from LoRa
    full_response = ""
    start_time = time.time()
    timeout = 120  # 2 minutes timeout for long responses
    
    print("Waiting for response chunks...")
    while time.time() - start_time < timeout:
        if ser.in_waiting > 0:
            # Read line and ignore non-utf8 characters (noise)
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            print(f"Raw Chunk: {line}")
            
            if line == "###END###":
                print("Received EOF.")
                break
            
            # Remove header [1/3], [2/3] etc if present
            clean_line = re.sub(r'^\[\d+/\d+\]', '', line)
            full_response += clean_line
            
        time.sleep(0.1)
    
    if not full_response:
        full_response = "Error: Timeout or no response from LoRa server."
        
    return jsonify({"reply": full_response})

if __name__ == '__main__':
    if ser:
        print("Starting Client Flask app on http://localhost:5000")
        app.run(host='0.0.0.0', port=5000, debug=False, use_reloader=False)
    else:
        print("Cannot start Flask app - Serial connection failed!")
