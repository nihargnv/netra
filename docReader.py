import cv2
from PIL import Image
import time
import easyocr


reader  = easyocr.Reader(['en'])

def imageProcess(imgS):
    frame_cvt = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)
    frame_blur = cv2.GaussianBlur(frame_cvt, (15, 15), 0)
    frame_edge = cv2.Canny(frame_blur, 30, 50)
    contours, h = cv2.findContours(frame_edge, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    if contours:
        max_contour = max(contours, key=cv2.contourArea)
        x, y, w, h = cv2.boundingRect(max_contour)
        if cv2.contourArea(max_contour) > 8000:
            # cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 255), 2)
            object_only = imgS[y:y+h, x:x+w]
            img_cont = Image.fromarray(object_only)
            img_cont.save("ScannedPic.jpg")
            return True
    return False

def extractText(imgSrc):
    global reader
    results = reader.readtext(image=imgSrc)
    finalStr = ''
    for (bbox, text, prob) in results:
        finalStr += text
        finalStr += ' '
    return finalStr
 
 
###########################
webCamFeed = True
pathImage = "1.jpg"
cap = cv2.VideoCapture(0)
###########################


if __name__ == "__main__":

    while True:
        _, frame = cap.read()
        res = imageProcess(frame)
        if res:
            print(extractText('ScannedPic.jpg'))
        cv2.imshow("Test", frame)
        if cv2.waitKey(1) == ord('q'):
            break

    cv2.destroyAllWindows()