import pyttsx3
import speech_recognition as sr
import datetime
import wikipedia
import webbrowser
import os
import pygame
import requests  # For weather API

# Initializing Assistant
MASTER = "Dayen"
engine = pyttsx3.init("sapi5")
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[0].id)

# Initialize pygame mixer
pygame.mixer.init()

# Speak function
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Wish function based on time of day
def wishMe():
    hour = int(datetime.datetime.now().hour)
    if hour >= 0 and hour < 12:
        speak(f"Selamat Pagi {MASTER}")
    elif hour >= 12 and hour < 18:
        speak(f"Selamat Siang {MASTER}")
    else:
        speak(f"Selamat Malam {MASTER}")

# Function to take microphone input and return command
def takeCommand():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        try:
            r.adjust_for_ambient_noise(source)
            audio = r.listen(source, timeout=5)
        except sr.WaitTimeoutError:
            print("Tidak ada suara, ulangi.")
            return None

    try:
        print("Recognizing...")
        query = r.recognize_google(audio, language="id-ID")
        print(f"User said: {query}")
    except sr.UnknownValueError:
        print("Tidak dapat mengenali suara.")
        speak("Maaf, saya tidak mengerti.")
        return None
    except sr.RequestError:
        print("Layanan pengenalan suara tidak tersedia.")
        speak("Maaf, ada masalah dengan layanan pengenalan suara.")
        return None
    return query

# Music functions
def setVolume(level):
    try:
        volume = min(max(level, 0), 1)  # Clamp volume between 0 and 1
        pygame.mixer.music.set_volume(volume)
        speak(f"Volume diatur ke {int(volume * 100)} persen.")
    except Exception as e:
        print(f"Error setting volume: {e}")
        speak("Terjadi kesalahan saat mengatur volume.")

def putarMusik(music_dir):
    try:
        songs = [song for song in os.listdir(music_dir) if song.endswith('.mp3')]
        if songs:
            speak("Memutar musik.")
            for song in songs:
                try:
                    song_path = os.path.join(music_dir, song)
                    pygame.mixer.music.load(song_path)
                    pygame.mixer.music.play()
                    pygame.mixer.music.set_volume(0.5)  # Default volume to 50%
                    print(f"Playing: {song}")
                    break
                except pygame.error as e:
                    print(f"Error loading {song}: {e}")
                    speak(f"Tidak dapat memutar {song}, melanjutkan ke lagu berikutnya.")
                    continue
        else:
            speak("Tidak ada musik yang ditemukan.")
    except FileNotFoundError:
        speak("Folder musik tidak ditemukan.")

def stopMusik():
    try:
        pygame.mixer.music.stop()
        speak("Musik dihentikan.")
    except Exception as e:
        print(f"Error stopping music: {e}")
        speak("Terjadi kesalahan saat menghentikan musik.")

# Wikipedia function
def searchWikipedia(query):
    try:
        # Set the language for Wikipedia (ID = Indonesian)
        wikipedia.set_lang("id")
        query = query.replace("wikipedia", "").strip()
        results = wikipedia.summary(query, sentences=2)
        speak("Menurut Wikipedia")
        print(results)
        speak(results)
    except Exception as e:
        print(f"Error searching Wikipedia: {e}")
        speak("Maaf, saya tidak dapat menemukan informasi di Wikipedia.")

# Website opening function
def openWebsite(url):
    try:
        webbrowser.open(url)
        speak("Membuka situs.")
    except Exception as e:
        print(f"Error opening website: {e}")
        speak("Terjadi kesalahan saat membuka situs.")

# Weather function
def getWeather(city):
    API_KEY = "810ea9bc03b0b9b1655859ae7b43377f"  # Replace with your API key
    BASE_URL = "http://api.openweathermap.org/data/2.5/weather"

    try:
        params = {
            "q": city,
            "appid": API_KEY,
            "units": "metric",  # Celsius
            "lang": "id"  # Bahasa Indonesia
        }
        response = requests.get(BASE_URL, params=params)
        weather_data = response.json()

        if weather_data["cod"] == 200:  # Respons berhasil
            city_name = weather_data["name"]
            temp = weather_data["main"]["temp"]
            weather_desc = weather_data["weather"][0]["description"]

            # Convert temperature to Indonesian words
            temp_in_words = number_to_indonesian(int(temp))

            speak(f"Cuaca di {city_name} saat ini {weather_desc} dengan suhu {temp_in_words} derajat Celcius.")
        else:
            speak("Maaf, saya tidak dapat menemukan informasi cuaca untuk kota tersebut.")
    except Exception as e:
        print(f"Error fetching weather: {e}")
        speak("Terjadi kesalahan saat mengambil informasi cuaca.")


# Function to convert numbers to words in Indonesian
def number_to_indonesian(num):
    # Dictionary for numbers
    ones = ["", "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan", "sembilan"]
    teens = ["sepuluh", "sebelas", "dua belas", "tiga belas", "empat belas", "lima belas", "enam belas", "tujuh belas", "delapan belas", "sembilan belas"]
    tens = ["", "", "dua puluh", "tiga puluh", "empat puluh", "lima puluh", "enam puluh", "tujuh puluh", "delapan puluh", "sembilan puluh"]
    
    if num == 0:
        return "nol"
    elif num < 10:
        return ones[num]
    elif 10 <= num < 20:
        return teens[num - 10]
    elif 20 <= num < 100:
        ten = num // 10
        one = num % 10
        return f"{tens[ten]} {ones[one]}" if one != 0 else tens[ten]
    else:
        return str(num)  # For simplicity, if the number is 100 or above, return as is (can be expanded further)

# Main function
def main():
    speak("Hello, nama saya Black. Apakah ada yang bisa saya bantu?")
    wishMe()

    music_dir = "C:/Users/hp PAVILION/Music/MEmu Music"  # Default folder
    while True:
        query = takeCommand()
        if query is None:
            continue

        query = query.lower()

        # Command logic
        if "wikipedia" in query:
            searchWikipedia(query)

        elif "buka youtube" in query:
            openWebsite("https://youtube.com")

        elif "buka google" in query:
            openWebsite("https://google.com")

        elif "putar musik" in query:
            putarMusik(music_dir)

        elif "volume naik" in query:
            current_volume = pygame.mixer.music.get_volume()
            setVolume(current_volume + 0.1)

        elif "volume turun" in query:
            current_volume = pygame.mixer.music.get_volume()
            setVolume(current_volume - 0.1)

        elif "stop musik" in query:
            stopMusik()

        elif "cuaca di" in query:
            city = query.replace("cuaca di", "").strip()  # Extract city name
            getWeather(city)

        elif "jam berapa sekarang" in query:
            strTime = datetime.datetime.now().strftime("%H:%M:%S")
            hours, minutes, seconds = strTime.split(':')
            
            # Convert the numbers into Indonesian words
            hours_in_words = number_to_indonesian(int(hours))
            minutes_in_words = number_to_indonesian(int(minutes))
            seconds_in_words = number_to_indonesian(int(seconds))
            
            speak(f"{MASTER}, sekarang pukul {hours_in_words} jam, {minutes_in_words} menit, dan {seconds_in_words} detik.")

        elif "keluar" in query or "stop" in query:
            speak(f"Sampai jumpa {MASTER}")
            break

        else:
            speak("Maaf, perintah tidak dikenali.")

# Run the assistant
if __name__ == "__main__":
    main()
