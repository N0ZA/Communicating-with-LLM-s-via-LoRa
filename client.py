from flask import Flask, render_template, request, jsonify
import serial

app = Flask(__name__)
# Adjust 'COM4' to your client-side LilyGo port
ser = serial.Serial('COM4', 115200, timeout=1)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/send', methods=['POST'])
def send():
    user_text = request.json.get("message")
    ser.write((user_text + "\n").encode('utf-8'))
    
    # Wait for response from LoRa
    response = ser.read_until().decode('utf-8').strip()
    return jsonify({"reply": response})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)