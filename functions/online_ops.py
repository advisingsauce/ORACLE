import requests
import wikipedia
import pywhatkit as kit
from email.message import EmailMessage
from functions.other_functions import take_user_input, greet_user, speak
import smtplib
from decouple import config
import webbrowser
import sys
import pyttsx3
import re
from slugify import slugify
from bs4 import BeautifulSoup
import time
import os
import datetime
######################

################
##SOUND EFFECTS#
################

def make_sound_fx(query):
    #Won't work in .env file for some reason
    key = "H4TKRdM3cBga7s8VWePJ9eyroogX3Ne4s5LkIjYA"
    #url for searching stuff
    url = 'https://freesound.org/apiv2/search/text/'
    parameters = {
        'query': {query}, #Searches according to query
        'token': {key}, #Uses id
        'format':'json', #gives response in json format
        'page_size': 1 #1 result
    }

    #Uses above parameters to search
    response = requests.get(url, params=parameters)

    if response.status_code == 200: #If everything worked
        #Print results in json format for each result
        data = response.json()
        for sound in data['results']:
            #Effect name
            print(f"Sound name: {sound['name']}")
            #Opens Url
            url = (f"https://freesound.org/search/?q={sound['id']}")
            webbrowser.open(url)
    else:
        print(f"Error: {response.status_code},{response.text}")
    # return {sound['previews']['preview-lq-mp3']}

#############
#FIND MY IP##
#############

def find_my_ip():
    #Gets my ip address from this website
    ip_address = requests.get('https://api64.ipify.org?format=json').json()
    return ip_address["ip"]

############
#WIKIPEDIA##
############

def search_on_wikipedia(query):
    #Gives a two sentence wikipedia summary on my query
    results = wikipedia.summary(query, sentences=2)
    if results == None:
        speak("I'm afraid there is no page for " + query)
    #print(results)
    return results

################
#YOUTUBE VIDEOS#
################

def play_on_youtube(video):
    #Uses pywhatkit as kit and searches for most appropriate video based on my query
    #kit.playonyt() directly opens YouTube in the browser
    kit.playonyt(video)
    speak(f"Playing {video} on YouTube")

###############
##GOOGLING#####
###############

def search_on_google(query):
    #Gives us url for google
    search_url = f"https://www.google.com/search?q={query}"

    #Linux path to firefox
    firefox_path = "/usr/bin/firefox"

    #This will try to open the url in firefox
    try:
        webbrowser.get(f"{firefox_path} %s").open(search_url)
        speak(f"Searching for {query} on Google")
    except webbrowser.Error as e:
        print(f"Error opening Firefox: {e}")
        #Fallback to default browser
        webbrowser.open(search_url)
        speak(f"Searching for {query} on Google")

##############
##EMAILS######
##############

EMAIL = config("EMAIL")
PASSWORD = config("PASSWORD")

# We give the function the recipient's email address, the name of the email and the email itself
def send_email(receiver_address, subject, message):
    try:
        # Make sure EMAIL and PASSWORD are defined
        if not EMAIL or not PASSWORD:
            print("Email credentials not found. Check your .env file.")
            return False
            
        # Tries to use EmailMessage() function to do this
        email = EmailMessage()
        email['To'] = receiver_address
        email["Subject"] = subject
        email['From'] = EMAIL
        email.set_content(message)
        s = smtplib.SMTP("smtp.gmail.com", 587)
        s.starttls()
        # It will demand a login (EMAIL and PASSWORD can be found in .env file)
        s.login(EMAIL, PASSWORD)
        s.send_message(email)
        s.close()
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False

############
####NEWS####
############

def get_latest_news(country):
    NEWS_API_KEY = config("NEWS_API_KEY")
    #Creates empty list
    news_headlines = []
    
    #Makes a request to news website
    news_url= f"https://newsapi.org/v2/top-headlines?country={country}&apiKey={NEWS_API_KEY}&category=general"
    res = requests.get(news_url).json()
    
    #Creates a list of articles from website
    articles = res["articles"]
    for article in articles:
        #For every article in that list, add it to news_headlines list
        news_headlines.append(article["title"])
    
    #Return first 5 headlines
    first_headlines = news_headlines[:5]
    #Formats headlines
    spaced_text = "\n- ".join(first_headlines)
    bulleted_text = "- " + spaced_text
    
    return bulleted_text

##############
###WEATHER####
##############

OPENWEATHER_APP_ID = config("OPENWEATHER_APP_ID")


def get_weather_report(city):
    res = requests.get(
        f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_APP_ID}&units=metric").json()
    #The above will get us a JSON response
    #We'll only be pulling out the following 3
    weather = res["weather"][0]["main"]
    temperature_c = res["main"]["temp"]
    feels_like_c = res["main"]["feels_like"]
    #gets fahrenheit
    temperature_f = (temperature_c * 1.8) + 32
    feels_like_f = (feels_like_c * 1.8) + 32
    #speak(weather, f"{temperature_f} degrees Fahrenheit", f"{feels_like_f} degrees Fahrenheit")
    return weather, f"{temperature_f} degrees Fahrenheit", f"{feels_like_f} degrees Fahrenheit"

###########
##MOVIES###
###########

TMDB_API_KEY = config("TMDB_API_KEY")


def get_trending_movies():
    #Empty list
    trending_movies = []
    #Gets list of trending movies
    res = requests.get(
        f"https://api.themoviedb.org/3/trending/movie/day?api_key={TMDB_API_KEY}").json()
    #Puts response into results list
    results = res["results"]
    for r in results:
        #Add each movie into trending movies list
        trending_movies.append(r["original_title"])
    #Return first 5 movies
    first_five = trending_movies[:5]
    #Formats list, just like we did the movies
    spaced_five = "\n- ".join(first_five)
    bulleted_five = "- " + spaced_five
    return bulleted_five

##############
#RANDOM JOKES#
##############

def get_random_joke():
    headers = {
        'Accept': 'application/json'
    }
    res = requests.get("https://icanhazdadjoke.com/", headers=headers).json()
    return res["joke"]

###############
#RANDOM ADVICE#
###############


def get_random_advice():
    res = requests.get("https://api.adviceslip.com/advice").json()
    return res['slip']['advice']


###############
#BOOK READING##
###############

#Polishes up text and toc, returns toc
def get_toc(book, author):
    #Turns input into url format
    author = slugify(author)
    book = slugify(book)

    ###DOWNLOADED LIST OF ALL EBOOKS ON WEBPAGE
    with open("urls.txt", "r") as urls:
        lines = [line.strip() for line in urls]
        for url in lines:
            found_author = url.find(author)
            found_book = url.find(book)
            #If the given book name and author are in one of the urls, pull down that url
            if found_author != -1 and found_book != -1:
                #Gets Ugly HTML Text
                r = requests.get(url, timeout=1) 
                soup = (BeautifulSoup(r.content, 'html.parser'))
                ########################
                #Gets Table of Contents#
                ########################
                def table_of_contents(book):
                    nav_list = []
                    for nav in book.find_all('nav'):
                        nav_list.append(nav)
                    nav_list.pop(0)
                    toc = nav_list[0]
                    chapter_list = str(toc).split('li')
                    chapter_list[:4] = []
                    chapter_list[-6:] = []
                    return chapter_list
                raw_toc = table_of_contents(soup)
                
                #Polishes TOC
                FINAL_TOC = []
                for chapter_name in raw_toc:
                    chapter_name = re.sub('"#((.)+)"','',chapter_name)
                    chapter_name = chapter_name.replace('</a>', '')
                    chapter_name = re.sub('(\/(ol))|(\/)','',chapter_name)
                    chapter_name = re.sub("(<(|\/)([a-zA-Z0-9]|:|=|\"|\.|-| ){2,}(>|))","",chapter_name)
                    chapter_name = chapter_name.replace(">\n<a href=", "")
                    chapter_name = chapter_name.replace("a epubtype='z3998roman' href=","")
                    chapter_name = chapter_name.replace("</a>\n</", "")
                    chapter_name = chapter_name.replace('span epub:type="z3998:roman"', "")
                    chapter_name = chapter_name.replace('</span>', '')
                    chapter_name = chapter_name.replace('>', '')
                    chapter_name = chapter_name.replace('<', '')
                    chapter_name = re.sub(':','',chapter_name) #Removes :
                    chapter_name = re.sub('Book |Chapter |Part ','',chapter_name)
                    if chapter_name == "" or chapter_name == "\n":
                        raw_toc.remove(chapter_name)
                for chapter_name in raw_toc:
                    print("Chapter Name: {}".format(chapter_name))

                    chapter_name = list(chapter_name)
                    chapter_name.remove(chapter_name[-1]) #Removes last character (extra "a")
                    text_name = ''
                    for letter in chapter_name:
                        text_name += letter

                    FINAL_TOC.append(text_name)

                return FINAL_TOC


def read_book(book, author):

    try:

        ###########################################
        #Splits book by chapters and polishes text#
        ###########################################
        
        chapters = []
        text_chapters = []
        for chapter in str(soup).split('id='):
            chapters.append(chapter)

        #Cleans up text
        def clean_up(chapter_list, text_chapters):
            chapter_list[-2:] = []
            chapter_list[0:4] = []
            
            for chapter in chapter_list:
                chapter = chapter.replace('<p epub:type="title">',' ')
                chapter = re.sub("(<(|\/)([a-zA-Z0-9]|:|=|\"|\.|-| ){2,}(>|))","",chapter)              #Deletes epub:type and <>s (not <p> or <(/)section>)
                chapter = re.sub("(<(/)([a-zA-z]{1,})>)","",chapter)                                    #Deletes ALL </> s
                chapter = re.sub("(\\n)|(\\u2060—)","",chapter)                                         #Deletes \n and \u2060 
                chapter = re.sub("/>","",chapter)                                                       #Deletes />
                chapter = re.sub('"(book|chapter|part)((-([0-9]{1,}))+)"', '', chapter)                 #Deletes "book/chapter/part-#"
                chapter = re.sub('(#note-[0-9]")|("noteref-[0-9]">[0-9])', '', chapter)                 #Deletes note references
                chapter = re.sub('"(.*)">','',chapter)                                                  #Deletes ""htmls

                
                #GRAMMAR#
                chapter = re.sub(',( *)',', ',chapter)                                                  #Puts proper spaces at ,
                chapter = re.sub('(\.)( *)','. ',chapter)                                               #Puts proper spaces at .
                chapter = re.sub(':( *)',': ',chapter)                                                  #Puts proper spaces at :
                chapter = re.sub(';( *)','; ',chapter)
                chapter = re.sub('([a-z])([A-Z])', r'\1 \2',chapter)                                    #Puts spaces between normal words
                text_chapters.append(chapter)

            chapter_list.pop(0)
        clean_up(chapters, text_chapters)

        #Removes Chapters that don't show up in TOC (TOC of actual chapters)
        FINAL_CHAPTERS = []
        for chapter in text_chapters:
            for chapter_name in FINAL_TOC:
                found = re.search(chapter_name, chapter)
                if found != None:
                    FINAL_CHAPTERS.append(chapter)
        
        #Detects identical chapters and removes all later occurences
        for chapter in FINAL_CHAPTERS:
            identical_chapters = []
            for same_chapter in FINAL_CHAPTERS[(FINAL_CHAPTERS.index(chapter) + 1):]:
                if same_chapter == chapter:
                    FINAL_CHAPTERS.remove(same_chapter)

        #Clear screen function
        def clear():
            os.system('cls' if os.name == 'nt' else 'clear')

        #################################
        #KEYBOARD COMMANDS FUNCTION!!!###
        #################################

        def take_command():
            from inputimeout import inputimeout, TimeoutOccurred
            try:
                prompt = inputimeout(prompt=" ",timeout=3)
                command = prompt
                return command
            except TimeoutOccurred:
                print("")
        

        #################################
        #Read Book Function (finally!!!)#
        #################################
                    
        def speak_book(FINAL_CHAPTERS):
            chapters_skipped = 0
            sentences_read = []
            keep_reading = True
            while keep_reading == True:
                for chapter in FINAL_CHAPTERS[(int(int(book_section) - 1)):]:
                    #Skips short chapters like part names
                    if len(chapter) <= 50:
                        FINAL_CHAPTERS.remove(chapter)
                        #chapters_skipped += 1
                        continue
                    else:
                        paragraphs = chapter.split('<p>')
                        for paragraph in paragraphs:
                            sentences = paragraph.split('. ')
                            
                            #Speaks sentence, giving 1 second for COMMAND
                            for sentence in sentences:
                                speak(sentence)
                                sentences_read.append(sentence)
                                
                                cmd = take_command()
                                if cmd == 'rewind' and len(sentences_read) > 1:
                                    prev_sentences = [i for i in reversed(sentences_read)]
                                    prev_sentence = prev_sentences[1]  # Get previous sentence
                                    clear()
                                    speak(prev_sentence)
                                    time.sleep(1)  # Give time to read the previous sentence
                                    speak(sentence)  # Print current sentence again
                                if cmd == 'pause':
                                    decision = input("Do you want to ('stop') or ('proceed')? ")
                                    if decision.lower() == 'stop':
                                        keep_reading = False
                                        break
                                        return
                                    else:
                                        keep_going = input("Input when ready to proceed")
                               # if cmd == 'skip': #Skip a chapter
                                else:
                                    clear()
                            
                        
                        #Recites Chapter #
                        proceed = input("End of Chapter {}. Would you like to keep reading? ".format(str(FINAL_CHAPTERS.index(chapter) - chapters_skipped + 1)))

                        if proceed == 'no':
                            return proceed
                            break

        speak_book(FINAL_CHAPTERS)
                
    except requests.exceptions.HTTPError as errh: 
        print("Error")


######################
##CALENDAR/REMINDERS##
######################

def calendar():
    #Gets list of present + future dates
    month_list = ['January','February','March','April','May','June','July','August','September','October','November','December']
    month_lengths = [31,28,31,30,31,30,31,31,30,31,30,31]
    
    this_minute = datetime.now().minute
    this_hour = datetime.now().hour
    this_day = datetime.now().day
    
    this_month = datetime.now().month
    this_month = month_list[int(month) - 1]

    this_year = datetime.now().year
    
    if (int(year) - 2000) % 4 == 0:
        if year % 100 != 0 or (year % 100 == 0 and year % 400 == 0):
            month_lengths[1] = 29


    