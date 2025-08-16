import firebase_admin
from firebase_admin import credentials
from firebase_admin import db

cred = credentials.Certificate("serviceAccountKey.json")
firebase_admin.initialize_app(cred,{
    'databaseURL': "https://faceattendencesystem-1fb0b-default-rtdb.firebaseio.com/"
})

ref = db.reference('Students')

data = {
    '070':{
        'name':' P Pavan ',
        'major':'ISE',
        'starting year':2022,
        'total_attendence':6,
        'standing':'Good',
        'year':3,
        'last_attendence_time':'2025-3-10 00:54:34'
    },
    '154':{
        'name':' Vismaya Jagadeesh ',
        'major':'AI&ML',
        'starting year':2022,
        'total_attendence':8,
        'standing':'Great',
        'year':3,
        'last_attendence_time':'2025-3-10 00:54:34'
    }
}

for key,value in data.items():
    ref.child(key).set(value)
