from dotenv import dotenv_values
import os 
import mtranslate as mt
from pathlib import Path

env_vars = dotenv_values(".env")
InputLanguage = env_vars.get("InputLanguage", "en-US")

HtmlCode = '''<!DOCTYPE html>
<html lang="en">
<head>
    <title>Speech Recognition</title>
</head>
<body>
    <button id="start" onclick="startRecognition()">Start Recognition</button>
    <button id="end" onclick="stopRecognition()">Stop Recognition</button>
    <p id="output"></p>
    <script>
        const output = document.getElementById('output');
        let recognition;

        function startRecognition() {
            const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
            if (!SpeechRecognition) {
                output.textContent = "Speech recognition is not supported in this browser.";
                return;
            }
            recognition = new SpeechRecognition();
            recognition.lang = '';
            recognition.continuous = true;
            recognition.interimResults = false;

            recognition.onresult = function(event) {
                const transcript = event.results[event.results.length - 1][0].transcript;
                output.textContent += transcript;
            };

            recognition.onend = function() {
                recognition.start();
            };
            recognition.start();
        }

        function stopRecognition() {
            recognition.stop();
            output.innerHTML = "";
        }
    </script>
</body>
</html>'''

HtmlCode = HtmlCode.replace("recognition.lang = '';", f"recognition.lang = '{InputLanguage}';")

with open(r"Data\Voice.html","w") as f:
    f.write(HtmlCode)

current_dir = os.getcwd()

Link = (Path(current_dir) / "Data" / "Voice.html").resolve().as_uri()

driver = None

TempDirpath = rf"{current_dir}/Frontend/Files"

def SetAssistantStatus(Status):
    with open(rf"{TempDirpath}/Status.data","w",encoding="utf-8") as file:
        file.write(Status)

def QueryModifier(Query):
    new_query=Query.lower().strip()
    query_words=new_query.split()
    if not query_words:
        return ""
    question_words=["what","when","where","who","why","how","which","whom","whose","can you","what's","where's","how's","can you"]

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in [".","?","!"]:
            new_query=new_query[:-1]+"?"
        else:
            new_query+= "?"
    else:
        if query_words[-1][-1] in [".","?","!"]:
            new_query=new_query[:-1]+"."
        else:
            new_query+="."

    return new_query.capitalize()

def UniversalTranslator(Text):
    english_translation=mt.translate(Text,"en","auto")
    return english_translation.capitalize()

def GetDriver():
    global driver

    if driver is not None:
        return driver

    from selenium import webdriver
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.chrome.options import Options
    from webdriver_manager.chrome import ChromeDriverManager

    chrome_options = Options()
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.142.86 Safari/537.36"
    chrome_options.add_argument(f"user-agent={user_agent}")
    chrome_options.add_argument("--use-fake-ui-for-media-stream")
    chrome_options.add_argument("--window-size=480,320")
    chrome_options.add_argument("--window-position=-32000,-32000")

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def SpeechRecognition(should_cancel=lambda: False):
    from selenium.webdriver.common.by import By

    active_driver = GetDriver()
    active_driver.get(Link)
    active_driver.find_element(by=By.ID,value="start").click()

    while True:
        if should_cancel():
            try:
                active_driver.find_element(by=By.ID,value="end").click()
            except Exception:
                pass
            return ""

        try:
            Text = active_driver.find_element(by=By.ID,value="output").text

            if Text:
                active_driver.find_element(by=By.ID,value="end").click()

                if InputLanguage.lower()=="en" or "en" in InputLanguage.lower():
                    return QueryModifier(Text)
                else:
                    SetAssistantStatus("Translating...")
                    return QueryModifier(UniversalTranslator(Text))
                
        except Exception as e:
            pass


if __name__=="__main__":
    while True:
        Text = SpeechRecognition()
        print(Text)

                
    
