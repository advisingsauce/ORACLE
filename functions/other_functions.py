###############
#SPEECH ENGINE#
###############

import pyttsx3
from decouple import config
from elevenlabs.client import ElevenLabs
from elevenlabs import play
import tkinter
from tkinter import *
from tkinter import messagebox
from tkinter import ttk
import datetime


#Establishes name of bot and user from env variables
USERNAME = config('USER')
BOTNAME = config('BOTNAME')

#Gets me a list of voices in espeak
engine = pyttsx3.init('espeak')
voices = engine.getProperty('voices')

#Set voice Not working for some reason
engine.setProperty('voics', voices[10].id)

# Set Rate
engine.setProperty('rate', 160)

# Set Volume
engine.setProperty('volume', 1.0)

##PRETTY TTS ElevenLabs##
def speak(string):
    client = ElevenLabs(
        api_key='sk_5b12004d622e26cba39faa8b76a6109408e4ef6f2bc36cde',
    )
    
    audio = client.text_to_speech.convert(
    text=string,
    voice_id="onwK4e9ZLuTAKqWW03F9",
    model_id="eleven_multilingual_v2",
    output_format="mp3_44100_128",
    )
    
    """Used to speak whactever text is passed to it"""
    print(string)
    play(audio)
    # #Forces speak to wait for command queue to clear
    engine.runAndWait()

################
####GREETING####
################

from datetime import datetime
def greet_user():
    """Greets the user according to the time"""
    hour = datetime.now().hour
    if (hour >= 6) and (hour < 12):
        speak(f"Good Morning {USERNAME}")
    elif (hour >= 12) and (hour < 16):
        speak(f"Good afternoon {USERNAME}")
    elif (hour >= 16) and (hour < 19):
        speak(f"Good Evening {USERNAME}")
    speak(f"I am {BOTNAME}. How can I assist you?")
    
################
##USER INPUT####
################

#Using speech_recognition module, the ai can take commands from the user

import speech_recognition as sr
from random import choice
from yesmaster import opening_text

def take_user_input(mode):
    #Takes input and recognizes using sr

    #Recognizes audio
    r = sr.Recognizer()
    
    #Gives user option to speak/type query
    # user_choice = input(f"Would you like to speak or type your query? (speak/type/stop): ")

    if mode == "speak":
        #Accesses mic
        with sr.Microphone() as source:
            print('Listening...')
            #Bot allows second-long pauses in our speech
            r.pause_threshold = 1
            #Listens to audio
            audio = r.listen(source)

        ###AN ATTEMPT TO RECOGNIZE###
        try:
            query = r.recognize_google(audio, language='en-in')
            #Shows your query in bold text
            print(f"\033[1m{query}\033[0m")

            print('Recognizing...')
            #Uses google speech recog. api to understand audio
            #Stores transcript of audio in variable query (string form)
            #If the command doesn't sound like a goodbye#
            if not 'exit' in query or 'stop' in query:
                #First picks from a random placeholder statement in utils.py
                opening = choice(opening_text)
                speak(opening)
            
            #If it does sound like a goodbye#
            else:
                hour = datetime.now().hour
                if hour >= 21 and hour < 6:
                    speak("Good night sir, take care!")
                else:
                    speak('Have a good day sir!')
                exit()

        ###IF IT FAILS###
        except Exception:
            print("???")
            speak('Sorry, I could not understand. Could you please say that again?')
            query = 'None'
        return query

    elif mode == "type":
        query = input("")
        print(query)

        #If it doesn't sound like a goodbye
        if not 'exit' in query or 'stop' in query:
            #First picks from a random placeholder statement in utils.py
            opening = choice(opening_text)
            speak(opening)
        
        #If it does sound like a goodbye#
        else:
            hour = datetime.now().hour
            if hour >= 21 and hour < 6:
                speak("Good night sir, take care!")
            else:
                speak('Have a good day sir!')
            window.destroy()
            exit()

    else:
        print("Please insert 'speak' or 'type'")
        return take_user_input()

    #Gives query
    return query 

######################
#OFFLINE FUNCTIONS####
######################
#NEITHER OF THESE WILL WORK, SEE OS_OPS.PY
# def open_notepad():
#   os.startfile(paths['notepad'])


# def open_discord():
#   os.startfile(paths['discord'])

def open_cmd():
    os.system('start cmd')


def open_calculator():
    sp.Popen(paths['calculator'])
