import speech_recognition as sr
import pyttsx3
import pywhatkit
import time
import difflib

# Initialize TTS engine
engine = pyttsx3.init()
engine.setProperty("rate", 170)

def speak(text):
    print("💬 DJ:", text)
    try:
        engine.say(text)
        engine.runAndWait()
    except:
        pass  # Continue if TTS fails

def listen():
    r = sr.Recognizer()
    r.energy_threshold = 300
    r.pause_threshold = 1.0  # Increased for better recognition
    
    with sr.Microphone() as source:
        print("🎧 Listening...")
        r.adjust_for_ambient_noise(source, duration=0.5)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=10)
            query = r.recognize_google(audio, language="en-in").lower()
            print(f"✅ You said: '{query}'")
            return query
        except sr.WaitTimeoutError:
            print("⏳ No speech detected...")
            return ""
        except sr.UnknownValueError:
            print("😶 Didn't catch that.")
            return ""
        except sr.RequestError:
            print("⚠️ Speech service error.")
            return ""

def listen_for_wake_word_only():
    """Special listening mode that ONLY detects wake word"""
    r = sr.Recognizer()
    r.energy_threshold = 400  # Higher threshold for wake word
    r.pause_threshold = 1.5
    
    with sr.Microphone() as source:
        print("🎵 [Music Mode] Listening only for 'Hey DJ'...")
        r.adjust_for_ambient_noise(source, duration=0.3)
        try:
            audio = r.listen(source, timeout=3, phrase_time_limit=5)
            query = r.recognize_google(audio, language="en-in").lower()
            print(f"🔍 Heard: '{query}'")
            
            # Only return if it's a wake word, otherwise return empty
            if is_wake_word(query):
                return query
            else:
                print("🎵 [Ignoring - not wake word]")
                return ""
                
        except (sr.WaitTimeoutError, sr.UnknownValueError, sr.RequestError):
            return ""  # Silent fail, no messages
def is_wake_word(text):
    """Check if text contains wake word with flexible matching"""
    wake_phrases = ["hey dj", "hey dj", "hi dj", "hey d j", "dj", "hey"]
    
    for phrase in wake_phrases:
        # Direct check
        if phrase in text:
            return True
        # Fuzzy matching
        ratio = difflib.SequenceMatcher(None, text, phrase).ratio()
        if ratio > 0.7:  # Lowered threshold for better detection
            return True
    return False

def play_song(song_name):
    """Play song on YouTube"""
    try:
        print(f"🔍 Searching for: {song_name}")
        speak(f"Playing {song_name}")
        pywhatkit.playonyt(song_name)
        print(f"🎶 Now playing: {song_name}")
        speak("Music is playing! Say 'Hey DJ' to control me again.")
        return True
    except Exception as e:
        print(f"❌ Error playing song: {e}")
        speak("Sorry, couldn't play that song.")
        return False

def MrDJ():
    speak("🤖 Mr. DJ activated. Say 'Hey DJ' to wake me up.")
    is_awake = False  # DJ starts sleeping
    is_playing_music = False
    
    while True:
        # If DJ is sleeping or music is playing, only listen for wake word
        if not is_awake or is_playing_music:
            query = listen_for_wake_word_only()
            if query and is_wake_word(query):
                if not is_awake:
                    print("🎤 Wake word detected! DJ is now awake...")
                    is_awake = True
                    speak("Hello! I'm MrDJ. What can I do for you?")
                else:
                    print("🎤 Wake word detected! Exiting music mode...")
                    is_playing_music = False
                    speak("Yes! I'm back. What do you want?")
                continue
            else:
                continue  # Keep waiting for wake word silently
        
        # Normal listening mode when DJ is awake and not playing music
        else:
            query = listen()
            
            if not query:  # If no speech detected, continue listening
                continue
                
            print(f"🔍 Processing command: '{query}'")
            
            # Exit conditions
            if any(word in query for word in ["stop", "exit", "quit", "bye", "sleep"]):
                speak("Going to sleep. Say 'Hey DJ' to wake me up again!")
                is_awake = False
                continue
            
            # Play command
            elif any(word in query for word in ["play", "song", "music"]) or not is_wake_word(query):
                # Remove "play" if present
                song = query.replace("play", "").replace("song", "").replace("music", "").strip()
                
                if song:  # If there's a song name
                    if play_song(song):
                        is_playing_music = True
                        time.sleep(2)  # Give time for song to start
                        print("🎶 Entering Music Mode - Only 'Hey DJ' will wake me")
                else:
                    speak("What song should I play?")
            
            # Another wake word when already awake
            elif is_wake_word(query):
                speak("I'm already awake! What do you want?")

if __name__ == "__main__":
    try:
        MrDJ()
    except KeyboardInterrupt:
        print("\n🛑 Program stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")