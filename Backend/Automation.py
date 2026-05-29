from AppOpener import close, open as appopen
from webbrowser import open as webopen
from dotenv import dotenv_values
from bs4 import BeautifulSoup
from rich import print
from groq import Groq
import webbrowser
import subprocess
import requests
import keyboard
import asyncio
import os
import re
import shutil
import winreg

env_vars = dotenv_values(".env")
GroqAPIKey = env_vars.get("GroqAPIKey")
Username = env_vars.get("Username", "User")

classes = ["zCubwf","hgKElc","LTKOO sY7ric","Z0LcW","gsrt vk_bk FzvWSb YwPhnf","pclqee","tw-Data-test tw-text-small tw-ta","IZ6rdc","O5uR6d LTKOO","vlzY6d","webanswers-webanswers_table__webanswers-table","dDoNo ikb4Bb gsrt","sXLa0e","LWkfKe","VQF4g","qv3Wpe","kno-rdesc","SPZz6b"]


useragent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/100.0.4896.75 Safari/537.36"

client = Groq(api_key=GroqAPIKey)

professional_responses=[
    "Your satisfaction is my top priority; feel free to reach out if there's anything else I can assist you with.",
    "I'm at your service for any additional questions or assistance you may need; don't hesitate to ask.",
]

messages=[]

SystemChatBot = [{"role":"system","content":f"Hello, I am {Username}, You're a content writer. You have to write content"}]

WEBSITES = {
        "google": "https://www.google.com",
        "youtube": "https://www.youtube.com",
        "facebook": "https://www.facebook.com",
        "instagram": "https://www.instagram.com",
        "twitter": "https://twitter.com",
        "x": "https://x.com",
        "whatsapp": "https://web.whatsapp.com",
        "gmail": "https://mail.google.com",
        "google mail": "https://mail.google.com",
        "github": "https://github.com",
        "linkedin": "https://www.linkedin.com",
        "reddit": "https://www.reddit.com",
        "amazon": "https://www.amazon.com",
        "flipkart": "https://www.flipkart.com",
        "netflix": "https://www.netflix.com",
        "spotify": "https://open.spotify.com",
}

APP_ALIASES = {
        "brave browser": ["brave", "brave.exe"],
        "brave": ["brave", "brave.exe"],
        "chrome browser": ["chrome", "chrome.exe"],
        "chrome": ["chrome", "chrome.exe"],
        "google chrome": ["chrome", "chrome.exe"],
        "edge browser": ["msedge", "msedge.exe"],
        "microsoft edge": ["msedge", "msedge.exe"],
        "firefox browser": ["firefox", "firefox.exe"],
        "firefox": ["firefox", "firefox.exe"],
        "todoist": ["todoist", "todoist.exe"],
}


def CleanCommandText(text):
        text = text.lower().strip()
        text = re.sub(r"^(the|a|an)\s+", "", text)
        text = re.sub(r"\s+", " ", text)
        return text


def AppSearchNames(app):
        app = CleanCommandText(app)
        names = []

        if app in APP_ALIASES:
                names.extend(APP_ALIASES[app])

        names.append(app)

        for suffix in (" app", " application", " browser"):
                if app.endswith(suffix):
                        names.append(app.removesuffix(suffix).strip())

        normalized = []
        for name in names:
                if name and name not in normalized:
                        normalized.append(name)

        return normalized


def OpenFromPath(app):
        for name in AppSearchNames(app):
                executable = name if name.endswith(".exe") else f"{name}.exe"

                path = shutil.which(name) or shutil.which(executable)
                if path:
                        subprocess.Popen([path])
                        return True

                registry_path = FindAppPath(executable)
                if registry_path:
                        subprocess.Popen([registry_path])
                        return True

        return False


def FindAppPath(executable):
        registry_locations = [
                (winreg.HKEY_CURRENT_USER, rf"Software\Microsoft\Windows\CurrentVersion\App Paths\{executable}"),
                (winreg.HKEY_LOCAL_MACHINE, rf"Software\Microsoft\Windows\CurrentVersion\App Paths\{executable}"),
                (winreg.HKEY_LOCAL_MACHINE, rf"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\{executable}"),
        ]

        for root, key_path in registry_locations:
                try:
                        with winreg.OpenKey(root, key_path) as key:
                                value, _ = winreg.QueryValueEx(key, None)
                                if value and os.path.exists(value):
                                        return value
                except OSError:
                        pass

        return None


def OpenStartMenuShortcut(app):
        search_names = AppSearchNames(app)
        shortcut_roots = [
                os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs"),
                os.path.join(os.environ.get("PROGRAMDATA", ""), r"Microsoft\Windows\Start Menu\Programs"),
        ]

        for root in shortcut_roots:
                if not root or not os.path.isdir(root):
                        continue

                for current_dir, _, files in os.walk(root):
                        for file in files:
                                if not file.lower().endswith(".lnk"):
                                        continue

                                shortcut_name = CleanCommandText(os.path.splitext(file)[0])
                                if any(name == shortcut_name or name in shortcut_name for name in search_names):
                                        os.startfile(os.path.join(current_dir, file))
                                        return True

        return False


def OpenInstalledApp(app):
        for name in AppSearchNames(app):
                try:
                        appopen(name, match_closest=True, output="True", throw_errors=True)
                        return True
                except Exception:
                        pass

        if OpenFromPath(app):
                return True

        if OpenStartMenuShortcut(app):
                return True

        return False


def CloseInstalledApp(app):
        for name in AppSearchNames(app):
                try:
                        close(name, match_closest=True, output="True", throw_errors=True)
                        return True
                except Exception:
                        pass

        for name in AppSearchNames(app):
                process_name = name if name.endswith(".exe") else f"{name}.exe"

                try:
                        result = subprocess.run(
                                ["taskkill", "/IM", process_name, "/F"],
                                stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL,
                                check=False,
                        )

                        if result.returncode == 0:
                                return True
                except Exception:
                        pass

        return False


def WebsiteUrl(name):
        name = CleanCommandText(name)

        if name in WEBSITES:
                return WEBSITES[name]

        if "." in name and " " not in name:
                if name.startswith(("http://", "https://")):
                        return name
                return f"https://{name}"

        return None


def GoogleSearch(Topic):
        webbrowser.open(f"https://www.google.com/search?q={Topic}")
        return True

def Content(Topic):
        
        def OpenNotepad(File):
                default_text_editor='notepad.exe'
                subprocess.Popen([default_text_editor, File])

        def ContentWriterAI(prompt):
                messages.append({"role":"user","content":f"{prompt}"})
                
                completion=client.chat.completions.create(
                        model="mixtral-8x7b-32768",
                        messages=SystemChatBot+messages,
                        temperature=0.7,
                        max_tokens=2048,
                        top_p=1,
                        stream=True,
                        stop=None
                )

                Answer=""   


                for chunk in completion:
                        if chunk.choices[0].delta.content:
                                Answer+=chunk.choices[0].delta.content
                
                Answer=Answer.replace("</s>"," ")
                messages.append({"role":"assistant","content":f"{Answer}"})
                return Answer
        
        Topic:str=Topic.replace("content ","")
        ContentByAI=ContentWriterAI(Topic)

        output_path = os.path.join("Data", f"{Topic.lower().replace(' ', '_')}.txt")
        with open(output_path, "w", encoding="utf-8") as file:
                file.write(ContentByAI)

        OpenNotepad(output_path)
        return True


def YouTubeSearch(Topic):
        Url4search=f"https://www.youtube.com/results?search_query={Topic}"
        webbrowser.open(Url4search)
        return True

def PlayYouTubeVideo(query):
        from pywhatkit import playonyt

        playonyt(query)
        return True

def OpenApp(app,sess=requests.Session()):
        app = CleanCommandText(app)

        try:
                if OpenInstalledApp(app):
                        return True

        except Exception as e:
                print(f"Could not open installed app: {app}. Error: {e}")

        website_url = WebsiteUrl(app)
        if website_url:
                webopen(website_url)
                return True

        def extract_links(html):
                if html is None:
                        return []
                soup = BeautifulSoup(html, "html.parser")
                links=soup.find_all("a",{"jsname":"UWckNb"})
                return [link.get("href") for link in links]

        def search_google(query):
                url = f"https://www.google.com/search?q={query}"
                headers = {"User-Agent": useragent}
                response = sess.get(url, headers=headers, timeout=10)

                if response.status_code == 200:
                        return response.text

                print(f"Failed to retrieve search results. Status code: {response.status_code}")
                return None

        html=search_google(f"download or open {app}")

        if html:
                links = extract_links(html)
                if links:
                        webopen(links[0])
                        return True

        webopen(f"https://www.google.com/search?q={app}")
        return True
        
def CloseApp(app):
        app = CleanCommandText(app)

        if CloseInstalledApp(app):
                return True

        print(f"Could not close app: {app}")
        return False
            

def System(command):
        
        def mute():
                keyboard.press_and_release("volume mute")

        def unmute():
                keyboard.press_and_release("volume mute")

        def volumeup():
                keyboard.press_and_release("volume up")

        def volumedown():
                keyboard.press_and_release("volume down")

        if command=="mute":
                mute()
        elif command=="unmute":
                unmute()
        elif command=="volume up":
                volumeup()
        elif command=="volume down":
                volumedown()

        return True

async def TranslateAndExecute(commands: list[str]):
         
    func=[]

    for command in commands:
        if command.startswith("open "):
                         
            if "open it" in command:
                pass
            if "open file" in command:
                pass
                         
            else:
                fun = asyncio.to_thread(OpenApp, command.removeprefix("open "))
                func.append(fun)

        elif command.startswith("general "):
            pass
        elif command.startswith("realtime "):
            pass
        elif command.startswith("close "):
            fun = asyncio.to_thread(CloseApp, command.removeprefix("close "))
            func.append(fun)
        elif command.startswith("play "):
            fun = asyncio.to_thread(PlayYouTubeVideo, command.removeprefix("play "))
            func.append(fun)
        elif command.startswith("content"):
            fun = asyncio.to_thread(Content, command.removeprefix("content "))
            func.append(fun)
        elif command.startswith("google search "):
            fun = asyncio.to_thread(GoogleSearch, command.removeprefix("google search "))
            func.append(fun)
        elif command.startswith("youtube search "):
            fun = asyncio.to_thread(YouTubeSearch, command.removeprefix("youtube search "))
            func.append(fun)
        elif command.startswith("system "):
            fun = asyncio.to_thread(System, command.removeprefix("system "))
            func.append(fun)
        else:
            print(f"No function found. for command: {command}")

    results = await asyncio.gather(*func)

    for result in results:
        if isinstance(result,str):
               yield result
        else:
               yield result

async def Automation(commands: list[str]):
       
       async for result in TranslateAndExecute(commands):
              pass
       return True
        
        
