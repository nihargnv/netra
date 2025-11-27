import os
import socket
import threading
from gtts import gTTS
from googletrans import Translator

# Text to speak

translator = Translator()
filename = 'output.mp3'

# Create TTS object
def txtToSpch(text, lang, slow=False):
    try:
        if lang != 'en':
            translated_text = translator.translate(text, dest=lang).text
            text = translated_text
        tts = gTTS(text=text, lang=lang, slow=slow)
        tts.save(filename)
        os.system("mpg321 output.mp3")
    except:
        tts = gTTS(text=text, lang='en', slow=False)
        tts.save("output.mp3")
        os.system("mpg321 output.mp3")

    os.remove("output.mp3")

# Configuration for data communication
DATA_HOST = '0.0.0.0'
DATA_PORT = 5001

# Set up the data socket
data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
data_socket.bind((DATA_HOST, DATA_PORT))
data_socket.listen(1)
print("Waiting for data connection...")

# Accept the connection for data communication
data_conn, addr = data_socket.accept()
print("Data connection established with:", addr)

dataInfo = []

def handle_data():
    while True:
        try:
            data = data_conn.recv(1024).decode()
            if data:
                print("Received command from client:", data)
                dataInfo = data.split('@!')
                print(dataInfo)
                txtToSpch(dataInfo[3], dataInfo[1], dataInfo[2])
            else:
                break
        except Exception as e:
            print("Data connection error:", e)
            break
    data_conn.close()
    print("Data connection closed.")

# Start the data handling in a thread
data_thread = threading.Thread(target=handle_data)
data_thread.start()
data_thread.join()
data_socket.close()