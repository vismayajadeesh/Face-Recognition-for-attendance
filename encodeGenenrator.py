import cv2
import os
import face_recognition_models
import face_recognition
import pickle

print(face_recognition_models.__file__)
#importing the students images into a list
folderPath = 'Images'
PathList = os.listdir(folderPath)
# print(PathList)
imgList = []
studentsIds = []
for path in PathList:
    imgList.append(cv2.imread(os.path.join(folderPath,path)))
    # os.path.splitext(path[0]) to get value of id like 070
    studentsIds.append(os.path.splitext(path)[0])
# print(studentsIds)

def findEncodings(imagesList):
    encodeList = []
    for img in imagesList:
        img = cv2.cvtColor(img,cv2.COLOR_BGR2RGB) # for converting colour to black n white
        encode = face_recognition.face_encodings(img)[0]
        encodeList.append(encode)

    return encodeList

print("encodings started")
encodeListKnow = findEncodings(imgList)
encodeListKnownWithId = [encodeListKnow, studentsIds]
print("encodings completed")
# print(encodeListKnow)

file = open('EncodeFile.p','wb')
pickle.dump(encodeListKnownWithId, file)
file.close()
# print("file saved")
