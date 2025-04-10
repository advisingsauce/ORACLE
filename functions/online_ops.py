import requests
import wikipedia
import pywhatkit as kit
from email.message import EmailMessage
import smtplib
from decouple import config
import webbrowser
import sys
import pyttsx3
import re
import slugify
######################
##Redefines speak#####
##See function in other_functions too##

#Gets me a list of voices in espeak
engine = pyttsx3.init('espeak')
voices = engine.getProperty('voices')

# Set Rate
engine.setProperty('rate', 160)

# Set Volume
engine.setProperty('volume', 1.0)

##text to speech conversion##

def speak(text):
    """Used to speak whactever text is passed to it"""
    print(text)
    engine.say(text)
    #Forces speak to wait for command queue to clear
    engine.runAndWait()

#######################
########################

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
    #The url it initially gives us is a little funky, so we have to trim it
    #Uses pywhatkit as kit and searches for most appropriate video based on my query
    result_url = kit.playonyt(video)
    #Looks for other valid urls (reg expressions)
    youtube_url = result_url.search(r'(https://www.youtube.com/watch\?v=[\w-]+)', result_url)
    # Check if a valid URL was found
    if youtube_url:
        trimmed_url = youtube_url.group(0)
        print("Trimmed URL:", trimmed_url)
    else:
        print("No valid YouTube URL found.")

###############
##GOOGLING#####
###############

def search_on_google(query):
    #Uses pywhatkit as kit to google my query in text form
    kit.search(query)
    
    #Gives us url for google
    search_url = f"https://www.google.com/search?q={query}"
    
    #Linux path to firefox
    firefox_path = "/usr/bin/firefox"

    #This will try to open the same url but on firefox
    try:
        webbrowser.get(f"{firefox_path} %s").open(search_url)
    except webbrowser.Error as e:
        print(f"Error opening Firefox: {e}")


##############
##EMAILS######
##############

EMAIL = config("EMAIL")
PASSWORD = config("PASSWORD")

# We give the function the recipient's email address, the name of the email and the email itself
def send_email(receiver_address, subject, message):
    try:
        #Tries to use EmailMessage() function to do this
        email = EmailMessage()
        email['To'] = receiver_address
        email["Subject"] = subject
        email['From'] = EMAIL
        email.set_content(message)
        s = smtplib.SMTP("smtp.gmail.com", 587)
        s.starttls()
        #It will demand a login (EMAIL and PASSWORD can be found in .env file)
        s.login(EMAIL, PASSWORD)
        s.send_message(email)
        s.close()
        return True
    except Exception as e:
        print(e)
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

#We don't even need an API, we can just pull jokes from this website with a GET request
def get_random_joke():
    headers = {
        'Accept': 'application/json'
    }
    res = requests.get("https://icanhazdadjoke.com/", headers=headers).json()
    return res["joke"]


###############
#RANDOM ADVICE#
###############

#We don't need an API, same as jokes
def get_random_advice():
    res = requests.get("https://api.adviceslip.com/advice").json()
    return res['slip']['advice']



###############
#BOOK READING##
###############

#This is riddled with error
def read_book(query):
    def download_file(url):
        response = requests.get(url)
        if "content-disposition" in response.headers:
            content_disposition = response.headers["content-disposition"]
            filename = content_disposition.split("filename=")[1]
        else:
            filename = url.split("/")[-1]
        with open(filename, mode="wb") as file:
            file.write(response.content)
        print(f"Downloaded File {filename}")

    download_file()


