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
import cvzone
import torch
import time
import gtts
import cv2
import os


# Declarations.
imbg = cv2.imread('Resources/bg1.png')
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
INTURUPT  = True


curMode = ''
#################
DEBUG = 0
# CAM = 1
CAM = 0
LANG = "en"
# LANG = "te"
# LANG = "hi"

pic_count = 0
#################


# *****Function Declarations*****

# Text-to-Speech Function
def txtToSpeech(text, language='en', filename='output.mp3', slow=True):
    try:
        if language != 'en':
            translator = Translator()
            translated_text = translator.translate(text, dest=LANG).text
            text = translated_text
        tts = gtts.gTTS(text=text, lang=language, slow=slow)
        tts.save(filename)
        playsound.playsound(filename)
        os.remove(filename)
    except:
        speak(text)
        print("Error in TTS processing.")

def tts(text:str, lang = LANG, slow=False):
  
    # ttsThread = threading.Thread(target=txtToSpeech, args=(text, lang))
    # ttsThread.start()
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


# ******Starting the Application Sequence******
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
    tts(get_greeting() + ", Please wait as we are getting things ready for you!")
else:
    tts(get_greeting() + "Please wait.., System is Starting...")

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
cap.set(3, 640)
cap.set(4, 480)


# Logic Starts
while True:
    # curMode = modes[0]
    success, img = cap.read()
    imgBackground = imbg.copy()
    imgBackground[120:120 + 480, 48:48 + 640] = img
    
    timr += 2
    # Start a Thread for Desc
    # vDescTh = threading.Thread(target=visualDesc, args=(img.copy(),))
    # vDescTh.start()

    # Checking for any Face
    imgS = cv2.resize(img, (0, 0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    faceCurFrame = face_recognition.face_locations(imgS)
    encodeCurFrame = face_recognition.face_encodings(imgS, faceCurFrame)
    # if there is a Face Then Go for detection else ask if user wants to register the face as a new one(after some time)
    if len(faceCurFrame) > 0:
        curMode = modes[1]
        for encodeFace, faceLoc in zip(encodeCurFrame, faceCurFrame):
            matches = face_recognition.compare_faces(
                encodeListKnown, encodeFace)
            faceDis = face_recognition.face_distance(
                encodeListKnown, encodeFace)
            # print("matches", matches)q
            # print("faceDis", faceDis)

            matchIndex = np.argmin(faceDis)
            # print("Match Index", matchIndex)

            if (matches[matchIndex] and (names[matchIndex] != last_face_name or (last_face_time - time.time()) > 1000)):
                cv2.putText(imgBackground, f'Name: {names[matchIndex]}', (865, 290),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 355), 3)
                if names[matchIndex] == 'mpsir':
                    tts("Our Beloved Minister, Chandra Sekhar Pemmasani garu is infront of you")
                elif names[matchIndex] == 'vitc':
                    tts("Beloved Chancellor, Vishwanathan garu is infront of you")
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
                # print("Known Face Detected")
                # print(names[matchIndex])

            elif cv2.waitKey(1) & 0xFF == ord('r'):
                # Yet to be Done!!
                # User has Selected Face Register Mode
                # name = input("Name of Person: ")
                # encodeGen.encodeFaceWithLoc(
                #     imgSrc=imgS, faceLoc=faceLoc, name=name)
                print("Face Added Sucessfully!")

            else:
                # cv2.putText(imgBackground, 'No Match', (865, 220),
                            # cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 355), 3)
                visualDesc(img)
                tts(visResult)
                pass

    elif cv2.waitKey(1) & 0xFF == ord('d'):
        # # User has Selected Document Scan Mode
        # res = False
        # res = docReader.imageProcess(imgS=img)
        # INTURUPT = False
        # if not res:
        #     res = docReader.imageProcess(imgS=img)
        # else:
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
            # INTURUPT = True
    else:
        curMode = modes[0]
        if (timr == 180):
            print("Started!")
            visualDesc(img)
            tts(visResult)
            timr = 0
            # vDescTh = threading.Thread(target=visualDesc, args=(img,))
            # vDescTh.start()
        '''
        elif timr == 200:
            print("Lap!")
            try:
                # vDescTh.join()
            except:
                pass
            print(visResult)
            tts(visResult)

            timr = 0
            '''

        cv2.putText(imgBackground, curMode, (865, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
        cv2.imshow("NetraDarshak", imgBackground)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        # timr += 1



    cv2.putText(imgBackground, curMode, (865, 160),
                cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 3)
    cv2.imshow("NetraDarshak", imgBackground)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    # cv2.imshow("NetraDarshak", imgBackground)

    # if cv2.waitKey(1) & 0xFF == ord('q'):
    #     break

cv2.destroyAllWindows()
