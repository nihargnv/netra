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
#################
DEBUG = 0
GLASSES = True
TELEMETRY = False
CAM = 1
LANG = "en"
pic_count = 0
RPI_HOST = '192.168.187.197'
#################

########################## In-STREAM #########################
# Define the IP address and port to receive video
if GLASSES:
    
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((RPI_HOST, 9999))
    payload_size = struct.calcsize("!I")
    data = b''
    # PORT = 5000
    # client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # client_socket.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    # client_socket.connect((RPI_HOST, PORT))
    # payload_size = struct.calcsize("L")
    # data = b""
    
###############################################################


##################### OUT - Stream ############################
if TELEMETRY:
    # Configuration for data communication
    DATA_PORT = 5001
    data_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    data_socket.connect((RPI_HOST, DATA_PORT))

###############################################################

translator = Translator()


##################### Function Declarations #####################

# Transmit the data over comms
def transmitData(command):
    data_socket.send(command.encode())

# Text-to-Speech Function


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

    # ttsThread = threading.Thread(target=txtToSpeech, args=(text, lang))
    # ttsThread.start()
    if TELEMETRY:
        dataStr = 'p' + '@!' + lang + '@!' + str(slow) + '@!' + text
        transmitData(dataStr)
    else:
        txtToSpeech(text, lang, slow=slow)
# Alternative TTS using pyttsx3


def speak(text: str):
    engine.say(text)
    engine.runAndWait()

# Modify output text


def modString(nm: str):
    name_list = nm.split()
    for i in range(len(name_list)):
        if name_list[i] in ('man', 'woman'):
            name_list[i] = 'person'
    return ' '.join(name_list)

# Prediction Algorithm


def visualDesc(imageSrc):
    global visResult
    image_path = 'image_auto.jpg'
    # cv2.imwrite(image_path, imageSrc)
    cv2.imwrite(image_path, imageSrc)
    image = Image.open(image_path).convert("RGB")
    pixel_values = feature_extractor(
        images=[image], return_tensors="pt").pixel_values
    pixel_values = pixel_values.to(device)

    with torch.no_grad():
        output_ids = model.generate(pixel_values, **gen_kwargs)

    preds = tokenizer.batch_decode(output_ids, skip_special_tokens=True)
    # os.remove(image_path)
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
    
# Video frame receiving from Raspberry Pi
def receive_frame_from_pi():
    global data, s, payload_size
    # Receive message size
    while len(data) < payload_size:
        packet = s.recv(4096)
        if not packet: break
        data += packet
    packed_msg_size = data[:payload_size]
    data = data[payload_size:]
    msg_size = struct.unpack("!I", packed_msg_size)[0]

    # Receive frame data
    while len(data) < msg_size:
        data += s.recv(4096)
    frame_data = data[:msg_size]
    data = data[msg_size:]

    # Decode and show frame
    frame = cv2.imdecode(np.frombuffer(frame_data, np.uint8), cv2.IMREAD_COLOR)
    return frame
# def receive_frame_from_pi():
#     global data
#     while len(data) < payload_size:
#         packet = client_socket.recv(4096)
#         if not packet:
#             print("No data received while reading message size. Possibly lost connection.")
#             return None
#         data += packet

#     packed_msg_size = data[:payload_size]
#     if len(packed_msg_size) < payload_size:
#         print("Incomplete message size received.")
#         return None

#     data = data[payload_size:]
#     msg_size = struct.unpack("L", packed_msg_size)[0]

#     while len(data) < msg_size:
#         packet = client_socket.recv(4096)
#         if not packet:
#             print("No data received while reading frame data.")
#             return None
#         data += packet

#     frame_data = data[:msg_size]
#     data = data[msg_size:]

#     frame = cv2.imdecode(np.frombuffer(frame_data, dtype=np.uint8), cv2.IMREAD_COLOR)
#     return frame



def exitRituals():
    try:
        data_socket.close()
        # client_socket.close()
        cv2.destroyAllWindows()
    except:
        print("Exiting application with Errors!")
    exit()

###################################################################


################## Starting the Application Sequence #################

cv2.imshow("NetraDarshak", st1)
cv2.waitKey(800)

# ***Initialization
# tts("Hai.....")
cv2.imshow("NetraDarshak", st2)
cv2.waitKey(1)
engine = pyttsx3.init('sapi5')
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)
engine.speed = 140


# ***Loading Models
if LANG == 'en':
    tts(get_greeting())
    tts(", Please wait as we are getting things ready for you!")
else:
    tts(get_greeting())
    tts("Please wait.., System is Starting...")

cv2.imshow("NetraDarshak", st3)
cv2.waitKey(1)

model = VisionEncoderDecoderModel.from_pretrained(
    "nlpconnect/vit-gpt2-image-captioning")
feature_extractor = ViTImageProcessor.from_pretrained(
    "nlpconnect/vit-gpt2-image-captioning")
tokenizer = AutoTokenizer.from_pretrained(
    "nlpconnect/vit-gpt2-image-captioning")

device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

# Fine-Tuning Parameters
max_length = 16
num_beams = 4
gen_kwargs = {"max_length": max_length, "num_beams": num_beams}

# ***Loading Data
if LANG == 'en':
    tts("we are almost there...")
else:
    tts("almost done!, just a little bit remaining")
cv2.imshow("NetraDarshak", st4)
cv2.waitKey(100)
# Loading the Data from DataBase

# Load the encoding file
print("Loading Data...")
print("Loading Face Data...")
file = open('EncodeFile.p', 'rb')
encodeListKnownWithIds = pickle.load(file)
print(encodeListKnownWithIds)
file.close()
encodeListKnown, names = encodeListKnownWithIds
# print(names)
print("Face Data Loaded Succesfully!")


# Take the Video Feed
cap = cv2.VideoCapture(CAM)
cap.set(3, 320)
cap.set(4, 240)
# 230, 70

# ... (previous code remains the same)

# Logic Starts
while True:
    img = None
    if GLASSES:
        img = receive_frame_from_pi()
        if img is None:
            print("No frame received from Raspberry Pi.")
            continue
    else:
        success, img = cap.read()
        if not success:
            print("Failed to read frame from webcam.")
            continue

    imgBackground = imbg.copy()
    # imgBackground[232:232 + 360, 67:67 + 640] = img
    imgBackground[232:232 + 320, 67:67 + 320] = img

    timr += 2

    # Checking for any Face
    imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)
    faceCurFrame = face_recognition.face_locations(imgS)
    encodeCurFrame = face_recognition.face_encodings(imgS, faceCurFrame)

    if (len(faceCurFrame) > 0 and  (time.time() - last_face_time) > 5):
        face_detection_start_time = time.time()
        curMode = modes[1]
        for encodeFace, faceLoc in zip(encodeCurFrame, faceCurFrame):
            matches = face_recognition.compare_faces(
                encodeListKnown, encodeFace)
            faceDis = face_recognition.face_distance(
                encodeListKnown, encodeFace)
            matchIndex = np.argmin(faceDis)

            if matches[matchIndex] and (names[matchIndex] != last_face_name or (time.time() - last_face_time) > 3):
                cv2.putText(imgBackground, f'Name: {names[matchIndex]}', (865, 290),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 355), 3)
                if(names[matchIndex] == 'ncbn'):
                    tts(f"Our Honurable Cheif Minister is here, Thank you sir for your contributions in AI", slow=True)
                else:
                    tts(f"{names[matchIndex]} is present in front of you", slow=True)
                last_face_time = time.time()
                last_face_name = names[matchIndex]
                for faceLoc in faceCurFrame:
                    y1, x2, y2, x1 = faceLoc
                    y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4
                    bbox = 48 + x1, 120 + y1, x2 - x1, y2 - y1
                    imgBackground = cvzone.cornerRect(
                        imgBackground, bbox, rt=0)
            else:
                pass
    else:
        face_detection_start_time = None

    if face_detection_start_time and (time.time() - face_detection_start_time) > 2:
        curMode = modes[0]

    if cv2.waitKey(1) & 0xFF == ord('d'):
        # User has Selected Document Scan Mode
        curMode = modes[2]
        cv2.putText(imgBackground, curMode, (865, 160),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
        cv2.imshow("NetraDarshak", imgBackground)
        cv2.waitKey(1)
        cv2.imwrite("ScannedPic.jpg", img.copy())
        text = docReader.extractText("ScannedPic.jpg")
        try:
            tts(text[:200])
        except:
            tts(text)
    elif curMode != modes[1]:
        curMode = modes[0]
        if timr == 180:
            print("Started!")
            visualDesc(img)
            tts(visResult)
            timr = 0
        cv2.putText(imgBackground, curMode, (710, 365),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
        cv2.imshow("NetraDarshak", imgBackground)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cv2.putText(imgBackground, curMode, (710, 365),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)

    cv2.putText(imgBackground, 'Connected', (760, 195),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)

    cv2.putText(imgBackground, 'Receiving...', (790, 275),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
    cv2.imshow("NetraDarshak", imgBackground)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

exitRituals()