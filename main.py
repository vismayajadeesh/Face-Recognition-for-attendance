import os
import pickle
import cv2
import face_recognition
import numpy as np
import cvzone
import firebase_admin
from firebase_admin import credentials
from firebase_admin import db
from datetime import datetime

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred,{
    'databaseURL': "https://faceattendencesystem-1fb0b-default-rtdb.firebaseio.com/"
})

from encodeGenenrator import encodeListKnownWithId

cap = cv2.VideoCapture(0) # 0 is for local device camera
cap.set(3, 640) #width
cap.set(4, 480) #height

imgBackground = cv2.imread('Resources/background.png')


#importing the mode images into a list
folderModePath = 'Resources/Modes'
modePathList = os.listdir(folderModePath)
imgModeList = []
for path in modePathList:
    imgModeList.append(cv2.imread(os.path.join(folderModePath,path)))

# print(len(imgModeList))

#load the encodings
file = open('EncodeFile.p','rb')
encodeListKnownWithId = pickle.load(file)
file.close()
encodeListKnow, studentsIds = encodeListKnownWithId
# print(studentsIds)

modeType = 0
counter = 0
id = -1

while True:
    success, img = cap.read()

    imgS = cv2.resize(img,(0,0),None,0.25, 0.25)
    imgS = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    faceCurFrame = face_recognition.face_locations(imgS) #we need to only find the encodings for the face not the whole thing
    encodeCurFrame = face_recognition.face_encodings(imgS,faceCurFrame)


    imgBackground[162:162 + 480, 55:55 + 640] = img #align webcame and background img
    imgBackground[44:44+633, 808:808+414] = imgModeList[modeType]


    if faceCurFrame:

        for encodeFace , faceLoc in zip(encodeCurFrame, faceCurFrame): #using zip to run 2 functions together in one for loop
            matches = face_recognition.compare_faces(encodeListKnow,encodeFace)
            faceDis = face_recognition.face_distance(encodeListKnow,encodeFace) # lower the value of faceDis better the match
            # print("matches", matches)
            # print("faceDis", faceDis)

            matchIndex = np.argmin(faceDis)
            # print("matchIndex",matchIndex)

            if matches[matchIndex]:
                # print(studentsIds[matchIndex])
                y1, x2, y2, x1 = faceLoc
                y1, x2, y2, x1 = y1, x2, y2, x1
                bbox = 55+x1, 162+y1, x2-x1, y2-y1
                imgBackground = cvzone.cornerRect(imgBackground,bbox,rt=0)
                id = studentsIds[matchIndex]
                if counter == 0:
                    cvzone.putTextRect(imgBackground,"Loading",(275,400))
                    cv2.imshow("Face Attendence",imgBackground)
                    cv2.waitKey(1)
                    counter = 1
                    modeType = 1

        if counter !=0:

            if counter == 1:
                #get the data
                studentInfo = db.reference(f'Students/{id}').get()
                # print(studentInfo)
                # update data of attendence

                datetimeObject = datetime.strptime(studentInfo['last_attendence_time'],
                                                  "%Y-%m-%d %H:%M:%S")
                secondsElapsed = (datetime.now()-datetimeObject).total_seconds()
                if secondsElapsed > 30:
                    ref = db.reference(f'Students/{id}')
                    studentInfo['total_attendence'] += 1
                    ref.child('total_attendence').set(studentInfo['total_attendence'] )
                    ref.child('last_attendence_time').set(datetime.now().strftime("%Y-%m-%d %H:%M:%S") )
                else:
                    modeType =3
                    counter =0
                    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]

            if modeType != 3:

                if  10 < counter < 20:
                    modeType = 2

                imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]


                if counter <= 10:
                    cv2.putText(imgBackground,str(studentInfo['total_attendence']),(861,125),cv2.FONT_HERSHEY_COMPLEX,1,(255,255,255),1)
                    cv2.putText(imgBackground, str(studentInfo['major']), (1006, 550), cv2.FONT_HERSHEY_COMPLEX, 0.5,
                                (255, 255, 255), 1)
                    cv2.putText(imgBackground, str(id), (1006, 493), cv2.FONT_HERSHEY_COMPLEX, 0.5,
                                (255, 255, 255), 1)
                    cv2.putText(imgBackground, str(studentInfo['standing']), (910, 625), cv2.FONT_HERSHEY_COMPLEX, 0.6,
                                (100, 100, 100), 1)
                    cv2.putText(imgBackground, str(studentInfo['year']), (1025, 625), cv2.FONT_HERSHEY_COMPLEX, 0.6,
                                (100, 100, 100), 1)
                    cv2.putText(imgBackground, str(studentInfo['starting year']), (1125, 625), cv2.FONT_HERSHEY_COMPLEX, 0.6,
                                (100, 100, 100), 1)


                    (w, h), _ = cv2.getTextSize(studentInfo['name'],cv2.FONT_HERSHEY_COMPLEX,1,1)
                    offset = (414 - w) //2
                    cv2.putText(imgBackground, str(studentInfo['name']), (808 + offset, 445), cv2.FONT_HERSHEY_COMPLEX, 1,
                                (50, 50, 50), 1)

                counter +=1

                if counter >= 20:
                    counter = 0
                    modeType = 0
                    studentInfo = []
                    imgBackground[44:44 + 633, 808:808 + 414] = imgModeList[modeType]
    else:
        modeType = 0
        counter = 0

    # cv2.imshow("Webcam",img)
    cv2.imshow("Face Attendence",imgBackground)
    cv2.waitKey(1)