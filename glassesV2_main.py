# import Section
from transformers import VisionEncoderDecoderModel, ViTImageProcessor, AutoTokenizer
from googletrans import Translator
from datetime import datetime
import face_recognition
from PIL import Image
import numpy as np
import threading
import playsound
import encodeGen
import docReader
import pyttsx3
import pickle
import socket
import struct
import cvzone
import torch
import time
import gtts
import cv2
import os
from threading import Lock


# Declarations.
imbg = cv2.imread('Resources/st4-mini.png')
st1 = cv2.imread('Resources/st1.png')
st2 = cv2.imread('Resources/st2.png')
st3 = cv2.imread('Resources/st3.png')
st4 = cv2.imread('Resources/st4.png')
newFaceTimer = 0
timr = 0
visResult = ""
modes = ['Visual Description', 'Face Detection', 'Document Reader']
last_face_time = 0
last_face_name = time.time()
INTURUPT = True
curMode = ''
################################################
DEBUG = 0
GLASSES = True
TELEMETRY = False
CAM = 1
LANG = "en"
# LANG = "te"
pic_count = 0
RPI_HOST = '10.207.214.197'
################################################

latest_frame = None
frame_lock = Lock()
ai_running = False

# Define the IP address and port to receive video
if GLASSES:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((RPI_HOST, 9999))
    payload_size = struct.calcsize("!I")
    data = b''

# Configuration for data communication
if TELEMETRY:
    DATA_PORT = 5001
    data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    data_socket.connect((RPI_HOST, DATA_PORT))

translator = Translator()

def transmitData(command):
    data_socket.send(command.encode())

def txtToSpeech(text, language='en', filename='output.mp3', slow=True):
    try:
        if language != 'en':
            translated_text = translator.translate(text, dest=LANG).text
            text = translated_text
        tts = gtts.gTTS(text=text, lang=language, slow=slow)
        tts.save(filename)
        playsound.playsound(filename)
        os.remove(filename)
    except:
        speak(text)
        print("Error in TTS processing.")

def tts(text: str, lang=LANG, slow=False):
    if TELEMETRY:
        dataStr = 'p' + '@!' + lang + '@!' + str(slow) + '@!' + text
        transmitData(dataStr)
    else:
        txtToSpeech(text, lang, slow=slow)

def speak(text: str):
    engine.say(text)
    engine.runAndWait()

def modString(nm: str):
    name_list = nm.split()
    for i in range(len(name_list)):
        if name_list[i] in ('man', 'woman'):
            name_list[i] = 'person'
    return ' '.join(name_list)

def visualDesc(imageSrc):
    global visResult
    image_path = 'image_auto.jpg'
    cv2.imwrite(image_path, imageSrc)
    image = Image.open(image_path).convert("RGB")
    pixel_values = feature_extractor(images=[image], return_tensors="pt").pixel_values
    pixel_values = pixel_values.to(device)
    with torch.no_grad():
        output_ids = model.generate(pixel_values, **gen_kwargs)
    preds = tokenizer.batch_decode(output_ids, skip_special_tokens=True)
    visResult = modString(preds[0].strip())
    print(visResult)

def get_greeting():
    current_hour = datetime.now().hour
    if 5 <= current_hour < 12:
        return "Good morning"
    elif 12 <= current_hour < 18:
        return "Good afternoon"
    else:
        return "Good evening"

def receive_frame_from_pi():
    global data, s, payload_size
    s.setblocking(False)
    try:
        while True:
            packet = s.recv(4096)
            if not packet:
                break
            data += packet
    except BlockingIOError:
        pass
    finally:
        s.setblocking(True)

    while len(data) >= payload_size:
        packed_msg_size = data[:payload_size]
        if len(packed_msg_size) < payload_size:
            return None
        msg_size = struct.unpack("!I", packed_msg_size)[0]
        if len(data) < payload_size + msg_size:
            return None
        data = data[payload_size:]
        frame_data = data[:msg_size]
        data = data[msg_size:]
        frame = cv2.imdecode(np.frombuffer(frame_data, np.uint8), cv2.IMREAD_COLOR)
        return frame
    return None

def background_ai_loop():
    global ai_running, latest_frame
    while True:
        if not ai_running:
            continue
        with frame_lock:
            frame_copy = latest_frame.copy() if latest_frame is not None else None
        if frame_copy is not None:
            print("[AI] Processing new frame...")
            visualDesc(frame_copy)
            tts(visResult)
            print("[AI] Done.")
            ai_running = False
        time.sleep(0.1)

def exitRituals():
    try:
        if TELEMETRY:
            data_socket.close()
        cv2.destroyAllWindows()
    except:
        print("Exiting application with Errors!")
    exit()

cv2.imshow("NetraDarshak", st1)
cv2.waitKey(800)
cv2.imshow("NetraDarshak", st2)
cv2.waitKey(1)
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.speed = 140

if LANG == 'en':
    tts(get_greeting())
    tts(", Please wait as we are getting things ready for you!")
else:
    tts(get_greeting())
    tts("Please wait.., System is Starting...")

cv2.imshow("NetraDarshak", st3)
cv2.waitKey(1)

model = VisionEncoderDecoderModel.from_pretrained("nlpconnect/vit-gpt2-image-captioning")
feature_extractor = ViTImageProcessor.from_pretrained("nlpconnect/vit-gpt2-image-captioning")
tokenizer = AutoTokenizer.from_pretrained("nlpconnect/vit-gpt2-image-captioning")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

max_length = 16
num_beams = 4
gen_kwargs = {"max_length": max_length, "num_beams": num_beams}

if LANG == 'en':
    tts("we are almost there...")
else:
    tts("almost done!, just a little bit remaining")

cv2.imshow("NetraDarshak", st4)
cv2.waitKey(100)

print("Loading Data...")
print("Loading Face Data...")
file = open('EncodeFile.p', 'rb')
encodeListKnownWithIds = pickle.load(file)
print(encodeListKnownWithIds)
file.close()
encodeListKnown, names = encodeListKnownWithIds
print("Face Data Loaded Succesfully!")

ai_thread = threading.Thread(target=background_ai_loop, daemon=True)
ai_thread.start()

while True:
    frame = receive_frame_from_pi()
    if frame is not None:
        with frame_lock:
            latest_frame = frame.copy()
        imgBackground = imbg.copy()
        imgBackground[232:232 + 320, 67:67 + 320] = frame
        cv2.putText(imgBackground, "Visual Description", (710, 365),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
        cv2.putText(imgBackground, 'Connected', (760, 195),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
        cv2.putText(imgBackground, 'Receiving...', (790, 275),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
        cv2.imshow("NetraDarshak", imgBackground)
        if not ai_running:
            ai_running = True
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

exitRituals()
