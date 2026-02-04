import serial
import time
from openai import OpenAI

client = OpenAI(api_key="YOUR_OPENAI_API_KEY")
# Adjust 'COM3' to your actual port (e.g., /dev/ttyUSB0 on Linux)
ser = serial.Serial('COM3', 115200, timeout=1)

def get_gpt_response(prompt):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=100 # Keep this small for LoRa speed
    )
    return response.choices[0].message.content

print("Server is listening on LoRa...")
while True:
    if ser.in_waiting > 0:
        incoming_msg = ser.read_until().decode('utf-8').strip()
        print(f"Received from Client: {incoming_msg}")
        
        reply = get_gpt_response(incoming_msg)
        print(f"GPT Reply: {reply}")
        
        ser.write((reply + "\n").encode('utf-8'))
    time.sleep(0.1)