import requests
import os
import sys
from functions.online_ops import find_my_ip, get_latest_news, get_random_advice, get_random_joke, get_trending_movies, get_weather_report, play_on_youtube, search_on_google, search_on_wikipedia, send_email, make_sound_fx, get_toc, read_book
from functions.os_ops import write_command
from prompts import prompt_variations
from functions.other_functions import take_user_input, greet_user, speak
import pyttsx3
import warnings
from pprint import pprint
from datetime import datetime
from decouple import config
import re
import tkinter as tk
from word2number import w2n

# Suppress ALL warnings
warnings.simplefilter("ignore")

#Converts list to set form to make it easier for computer, converts strings to lowercase and removes '?'
prompt_set = [i.lower() for i in prompt_variations]
prompt_set = [i.replace('?', '') for i in prompt_set]

if __name__ == '__main__':

    type = input(f"Would you like to speak or type your query? (speak/type/stop): ")
    greet_user()
    while True:

        print("\n")

        #Sets query to either speech or text
        query = take_user_input(type)

        # if type.lower() == 'type':
        #     def speak(string):
        #         print(string)

        #lowercase
        query = query.lower()
        #print(query)


        #Finds key word (like google or wikipedia) in string
        def wordfind(w):
            return re.compile(r'\b({0})\b'.format(w), flags=re.IGNORECASE).search

        def mute():
            #Stops process until 'unmute' is typed in
            while True:
                muted = True
                speak("Ok, sir. I will be quiet. To turn me back on, input 'unmute'")
                unmute = input("")
                break

        if wordfind('mute')(query) != None:
            mute()

        if wordfind('terminal')(query) != None:
            satisfied = True
            satisfied = False
            while satisfied == False:
                speak('What would you like me to put in the terminal?')
                command = take_user_input(type).lower()
                command = command.lower() #ensures command is in lowercase
                speak('Writing ' + command)
                write_command(command)
                #Gives user potential to end loop or do it again
                speak("Will that do?")
                response = take_user_input(type).lower()
                if response == "yes":
                    satisfied == True

        elif wordfind('sound')(query) != None:
            speak('What sound effect do you want, sir?')
            sound_query = take_user_input(type).lower()
            result = make_sound_fx(sound_query)
            speak(f"Here are {sound_query} sounds:")
            print(result)
        
        elif wordfind('ip')(query) != None:
            ip_address = find_my_ip()
            speak(f'Your IP Address is {ip_address}.')

        elif wordfind('wikipedia')(query) != None:
            speak('What do you want to search on Wikipedia, sir?')
            search_query = take_user_input(type).lower()
            results = search_on_wikipedia(search_query)
            if results != None:
                speak(f"According to Wikipedia, {results}")
            
        elif wordfind('youtube')(query) != None:
            speak('What do you want to play on Youtube, sir?')
            video = take_user_input(type).lower()
            play_on_youtube(video)

        elif wordfind('google')(query) != None:
            speak('What do you want to search on Google, sir?')
            query = take_user_input(type).lower()
            search_on_google(query)

        elif wordfind('email')(query) != None:
            speak("On what email address do I send sir? Please enter in the console: ")
            receiver = take_user_input(type).lower()
            speak("What should be the subject sir? ")
            subject = take_user_input(type).capitalize()
            speak("What is the message sir?")
            message = take_user_input(type).capitalize()
            if send_email(receiver, subject, message):
                speak("I've sent the email sir.")
            else:
                speak("Something went wrong while I was sending the mail. Please check the error logs sir.")

        elif wordfind('joke')(query) != None:
            speak(f"Hope you like this one sir")
            joke = get_random_joke()
            speak(joke)
            
        elif wordfind('advice')(query) != None:
            speak(f"Here's some advice for you, sir")
            advice = get_random_advice()
            speak(advice)
           
        elif wordfind('movies')(query) != None:
            movies = get_trending_movies()
            speak(f"Some of the trending movies are: {movies}")
            
        elif wordfind('news')(query) != None:
            #Asks for a certain country
            which_country = speak("What country would you like the news for? (type abbreviation lowercase) ")
            country = input("")
            
            #returns news from that country
            speak(get_latest_news(country))
            
        elif wordfind('weather')(query) != None:
            ip_address = find_my_ip()
            #print(ip_address)
            #To get the city
            city_url = f"http://ip-api.com/json/{ip_address}?fields=city"
            #print(city_url)
            r = requests.get(city_url) # make the request to the we address
            #The data in json form
            data = r.json()
            #PUlling out just the city
            city = data['city']
            speak(f"Getting weather report for {city}")
            weather, temperature, feels_like = get_weather_report(city)
            speak(f"The current temperature is {temperature}, but it feels like {feels_like}")
            speak(f"Also, the weather report talks about {weather}")

        elif wordfind('book')(query) != None:
            speak("What is the title of the book you would like to read (just the title): ")
            book = take_user_input(type).lower()
            speak("Who is the author? ")
            author = take_user_input(type).lower()

            i = 1
            for chapter_name in get_toc(book, author):
                print("{}. {}".format(i, chapter_name))
                i += 1
            # speak("What chapter would you like to read (just the number)? ")
            # book_section = take_user_input(type).lower()
            # book_section = w2n.word_to_num(book_section)
            # read_book(book, author)
        
        elif wordfind('goodbye')(query) != None:
            speak("Have a good day master")
            exit()
            window.mainloop()

        else:
            speak("I'm afraid I can't process your query, sir. Try saying something else.")

        speak("\n\nPress 'ENTER' to continue")
        wait = input("")
        os.system('clear')

