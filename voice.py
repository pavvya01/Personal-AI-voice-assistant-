import threading
import tkinter as tk
import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes
import os
import pyautogui
import webbrowser
import requests
import keyboard
from bs4 import BeautifulSoup
from playsound import playsound
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import schedule
import time
from tkinter import filedialog
from newsapi import NewsApiClient
from tkinter import simpledialog
from tkinter import messagebox

# ======= CONFIG =======
OPENWEATHER_API_KEY = "4f8083c5a7aaf760ea3762f5c5c7eedd"
USER_CITY = "karnataka"
BEEP_SOUND = "beep.mp3"
NEWS_API_KEY = "ad529e7896f546c8a3cea7b9418f8c80"

# ======= SETUP =======
listener = sr.Recognizer()
engine = pyttsx3.init()
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # Female voice
engine_lock = threading.Lock()

newsapi = NewsApiClient(api_key=NEWS_API_KEY)

# ======= GUI =======
window = tk.Tk()
window.title("AI Voice Assistant")
window.geometry("500x400")
window.configure(bg="#1c1c1c")

output_box = tk.Text(window, height=20, width=60, bg="#1c1c1c", fg="#39ff14", font=("Consolas", 10))
output_box.pack(padx=10, pady=10)

def gui_output(text):
    def insert_text():
        output_box.insert(tk.END, "Assistant: " + text + "\n")
        output_box.see(tk.END)
    output_box.after(0, insert_text)
    talk(text)

def talk(text):
    with engine_lock:
        engine.say(text)
        engine.runAndWait()

def beep():
    try:
        playsound(BEEP_SOUND)
    except:
        print("Beep failed or file not found.")

def listen(timeout=5):
    command = ""
    try:
        with sr.Microphone() as source:
            beep()
            gui_output("Listening...")
            voice = listener.listen(source, timeout=timeout)
            command = listener.recognize_google(voice)
            command = command.lower()
            gui_output(f"You said: {command}")
    except sr.UnknownValueError:
        gui_output("Could not understand you.")
    except sr.RequestError:
        gui_output("Could not request results.")
    return command

def send_email(from_email, to_email, subject, body, app_password):
    try:
        msg = MIMEMultipart()
        msg['From'] = from_email
        msg['To'] = to_email
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, app_password)
        server.sendmail(from_email, to_email, msg.as_string())
        server.quit()

        gui_output(f"Email sent successfully to {to_email}!")
    except Exception as e:
        gui_output(f"Failed to send email: {str(e)}")

def send_email_from_assistant():
    def on_send_button_click():
        from_email = from_email_entry.get()
        to_email = to_email_entry.get()
        subject = subject_entry.get()
        body = body_entry.get("1.0", tk.END)
        app_password = password_entry.get()

        send_email(from_email, to_email, subject, body, app_password)

    email_window = tk.Toplevel(window)
    email_window.title("Send Email")

    from_email_label = tk.Label(email_window, text="From Email:")
    from_email_label.pack(pady=5)
    from_email_entry = tk.Entry(email_window, width=50)
    from_email_entry.pack(pady=5)

    password_label = tk.Label(email_window, text="App Password:")
    password_label.pack(pady=5)
    password_entry = tk.Entry(email_window, width=50, show="*")
    password_entry.pack(pady=5)

    to_email_label = tk.Label(email_window, text="To Email:")
    to_email_label.pack(pady=5)
    to_email_entry = tk.Entry(email_window, width=50)
    to_email_entry.pack(pady=5)

    subject_label = tk.Label(email_window, text="Subject:")
    subject_label.pack(pady=5)
    subject_entry = tk.Entry(email_window, width=50)
    subject_entry.pack(pady=5)

    body_label = tk.Label(email_window, text="Body:")
    body_label.pack(pady=5)
    body_entry = tk.Text(email_window, width=50, height=10)
    body_entry.pack(pady=5)

    send_button = tk.Button(email_window, text="Send", command=on_send_button_click)
    send_button.pack(pady=10)

# ======= NEW FEATURE: NEWS =======
def get_latest_news():
    try:
        top_headlines = newsapi.get_top_headlines(country='in', language='en', page_size=5)
        articles = top_headlines['articles']
        gui_output("Here are the latest news headlines:")
        for i, article in enumerate(articles, 1):
            gui_output(f"{i}. {article['title']}")
    except Exception as e:
        gui_output("Sorry, couldn't fetch news.")

# ======= UPDATED COMMAND HANDLER =======
def handle_command(command):
    if 'play' in command:
        song = command.replace('play', '').strip()
        gui_output(f'Sure! Playing {song} for you.')
        pywhatkit.playonyt(song)

    elif 'stop' in command:
        pyautogui.hotkey('ctrl', 'w')
        gui_output('Stopped playback. Let me know if you need anything else.')

    elif 'time' in command:
        now = datetime.datetime.now().strftime('%I:%M %p')
        gui_output(f"It's currently {now}. Hope you're having a good day!")

    elif 'weather' in command:
        gui_output("Sure, let me check the weather for you.")
        get_real_weather()

    elif 'joke' in command:
        gui_output("Here's something to make you smile:")
        gui_output(pyjokes.get_joke())

    elif 'ipl' in command:
        gui_output("Fetching latest IPL info for you...")
        get_ipl_info()

    elif 'send email' in command:
        gui_output("Let's get that email ready. Opening the email form.")
        send_email_from_assistant()

    elif 'news' in command:
        get_latest_news()

    elif 'who is' in command:
        person = command.replace('who is', '').strip()
        try:
            info = wikipedia.summary(person, sentences=2)
            gui_output(info)
        except wikipedia.exceptions.DisambiguationError:
            gui_output("Too many results. Please be more specific.")
        except wikipedia.exceptions.PageError:
            gui_output("Sorry, I couldn't find any information on that.")

    else:
        gui_output("I'm not sure how to help with that yet. Try asking something else!")

def get_ipl_info():
    url = "https://www.espncricinfo.com/series/ipl-2025-1340399"
    try:
        res = requests.get(url, headers={'User-Agent': 'Mozilla/5.0'})
        soup = BeautifulSoup(res.text, 'html.parser')

        # Try to find match info divs
        match_info_divs = soup.find_all("div", class_="ds-px-4 ds-py-3")  # Updated class name from ESPN

        if not match_info_divs:
            gui_output("Could not find current IPL match info.")
            return

        # Grab the first match info block
        current_match = match_info_divs[0].get_text(separator=" ", strip=True)
        gui_output(f"Current IPL Match: {current_match}")

    except Exception as e:
        gui_output(f"Error fetching IPL data: {str(e)}")


def get_real_weather():
    try:
        url = f"http://api.openweathermap.org/data/2.5/weather?q={USER_CITY}&appid={OPENWEATHER_API_KEY}"
        response = requests.get(url)
        data = response.json()
        temp = data["main"]["temp"] - 273.15
        description = data["weather"][0]["description"]
        gui_output(f"Current weather in {USER_CITY}: {temp:.2f}°C, {description}")
    except Exception as e:
        gui_output(f"Failed to retrieve weather data: {str(e)}")

# ======= CONVERSATION LOOP UPDATED =======
def conversation():
    gui_output("Hi! I'm your assistant. How can I help you today?")
    while True:
        command = listen()
        if command:
            handle_command(command)
            gui_output("Do you need help with anything else?")
            follow_up = listen()
            if 'no' in follow_up or 'exit' in follow_up:
                gui_output("Alright, take care! Talk to you soon.")
                break

def wake_word_listener():
    while True:
        command = listen()
        if command and 'alexa' in command:
            conversation()

def hotkey_trigger():
    while True:
        if keyboard.is_pressed("F9"):
            conversation()

def start_assistant():
    threading.Thread(target=wake_word_listener, daemon=True).start()
    threading.Thread(target=hotkey_trigger, daemon=True).start()
    gui_output("🔊 Assistant ready. Say 'Alexa' or press F9 to talk.")
    window.mainloop()

start_assistant()