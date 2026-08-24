import serial
import time
import os
import math
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("Error: OPENAI_API_KEY not found. Please create a .env file based on .env.example.")
    exit(1)

client = OpenAI(api_key=api_key)
# Adjust 'COM10' to your actual port (e.g., /dev/ttyUSB0 on Linux)
ser = serial.Serial('COM10', 115200, timeout=1)

CHUNK_SIZE = 150  # LoRa safe character limit per packet

def get_gpt_response(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200 # Roughly 150-200 words max for LoRa patience
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

def send_chunked_response(text):
    # Split text into chunks
    chunks = [text[i:i + CHUNK_SIZE] for i in range(0, len(text), CHUNK_SIZE)]
    total = len(chunks)
    
    print(f"Sending {total} chunks...")
    for i, chunk in enumerate(chunks):
        # Format: [i+1/total] content
        header = f"[{i+1}/{total}]"
        packet = f"{header}{chunk}\n"
        ser.write(packet.encode('utf-8'))
        print(f"Sent: {header}")
        time.sleep(2)  # Delay between chunks for LoRa stability
    
    # Send end of message marker
    ser.write("###END###\n".encode('utf-8'))
    print("Sent EOF marker.")

print("Server is listening on LoRa (COM10)...")
while True:
    if ser.in_waiting > 0:
        try:
            # Read line and ignore non-utf8 characters (noise)
            incoming_line = ser.read_until().decode('utf-8', errors='ignore').strip()
            
            # Simple noise filter - ignore very short or garbage strings
            if not incoming_line or len(incoming_line) < 2:
                continue
                
            print(f"Received from Client: {incoming_line}")
            
            reply = get_gpt_response(incoming_line)
            print(f"GPT Reply (Length: {len(reply)}): {reply[:50]}...")
            
            send_chunked_response(reply)
            
        except Exception as e:
            print(f"Loop Error: {e}")
            
    time.sleep(0.1)
