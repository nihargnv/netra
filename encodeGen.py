import cv2
import face_recognition
import pickle
import os


def encodeFaceWithLoc(imgSrc, faceLoc, name):
    filename = "EncodeFile.p"
    faceEncodings = []
    names = []

    if os.path.exists(filename):
        with open(filename, 'rb+') as file:
            try:
                data = pickle.load(file)
                faceEncodings, names = data

                print("File exists. Data loaded!")
                print(faceEncodings)
                print(names)
                file.close()
            except EOFError:
                # Handle empty file scenario
                faceEncodings = []
                names = []
                print("File was empty. Starting with an empty list.")

    img = cv2.cvtColor(imgSrc, cv2.COLOR_BGR2RGB)
    encode = face_recognition.face_encodings(img, faceLoc)
    faceEncodings.append(encode)
    names.append(name)
    encodeListKnownWithNames = [faceEncodings, names]
    file = open(filename, 'wb')
    pickle.dump(encodeListKnownWithNames, file)
    file.close()
    print("File Saved")


def encodeFace(imgSrc, name):
    img = cv2.cvtColor(imgSrc, cv2.COLOR_BGR2RGB)
    encode = face_recognition.face_encodings(img)[0]
    faceEncodings.append(encode)
    names.append(name)


def findEncodings(imagesList, names_list):
    encodeList = []
    for i, img in enumerate(imagesList):
        encodeFace(img, names_list[i])

    return encodeList


if __name__ == "__main__":
    folderPath = 'Images'
    destPath = "imgData"
    pathList = os.listdir(folderPath)
    filename = "EncodeFile.p"
    print(pathList)

    faceEncodings = []
    names = []

    if os.path.exists(filename):
        with open(filename, 'rb+') as file:
            try:
                data = pickle.load(file)
                faceEncodings, names = data

                print("File exists. Data loaded!")
                print(faceEncodings)
                print(names)
            except EOFError:
                # Handle empty file scenario
                faceEncodings = []
                names = []
                print("File was empty. Starting with an empty list.")
    else:
        # If file does not exist, create a new file with an empty list
        file = open(filename, 'wb')
        faceEncodings = []
        names = []

    imgList = []
    new_name_list = []

    for path in pathList:
        imgList.append(cv2.imread(os.path.join(folderPath, path)))

        print(path)
        print(os.path.splitext(path)[0])
        new_name_list.append(os.path.splitext(path)[0])

    print("Encoding Started ...")
    encodeListKnown = findEncodings(imgList, new_name_list)
    encodeListKnownWithIds = [faceEncodings, names]
    print("Encoding Complete")

    file = open(filename, 'wb')
    pickle.dump(encodeListKnownWithIds, file)
    file.close()
    print("File Saved")
    print(encodeListKnownWithIds)
