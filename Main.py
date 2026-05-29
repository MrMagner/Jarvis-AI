from Frontend.GUI import(
GraphicalUserInterface,
SetAssistantStatus,
ShowTextToScreen,
TempDirPath,
SetMicrophoneStatus,
AnswerModifier,
QueryModifier,
GetMicrophoneStatus,
GetAssistantStatus,
SetCancelStatus,
GetCancelStatus
)
from Backend.Model import FirstLayerDMM
from Backend.RealtimeSearchEngine import RealtimeSearchEngine
from Backend.Automation import Automation
from Backend.SpeechToText import SpeechRecognition
from Backend.Chatbot import ChatBot
from Backend.TextToSpeech import TextToSpeech
from dotenv import dotenv_values
from asyncio import run
from time import sleep
import subprocess
import threading
import json
import os

env_vars=dotenv_values(".env")
Username = env_vars.get("Username", "User")
Assistantname = env_vars.get("AssistantName", env_vars.get("Assistantname", "Jarvis"))
DefaultMessage=f'''{Username} : Hello {Assistantname}, How are you? 
{Assistantname}: Welcome {Username}. I am doing well. How may i help you?'''
subprocesses_list=[]
Functions=["open","close","play","system","content","google search","youtube search"]

def ShowDefaultChatIfNoChats():
    with open(r'Data\ChatLog.json','r',encoding='utf-8') as File:
        has_chats = len(File.read()) >= 5

    if not has_chats:
        with open(rf'{TempDirPath}\Database.data', 'w', encoding='utf-8') as file:
            file.write("")
        
        with open(rf'{TempDirPath}\Responses.data', 'w', encoding='utf-8') as file:
            file.write(DefaultMessage)

def ReadChatLogJson():
    with open(r'Data\ChatLog.json','r',encoding='utf-8') as file:
        chatlog_data=json.load(file)
    return chatlog_data

def ChatLogIntegration():
    json_data=ReadChatLogJson()
    formatted_chatlog=""
    for entry in json_data:
        if entry["role"] == "user":
            formatted_chatlog+=f"User:{entry['content']}\n"
        elif entry["role"]=="assistant":
            formatted_chatlog+=f"Assistant:{entry['content']}\n"
    formatted_chatlog=formatted_chatlog.replace("User",Username+ " ")
    formatted_chatlog=formatted_chatlog.replace("Assistant",Assistantname+ " ")

    with open(rf'{TempDirPath}\Database.data', 'w', encoding='utf-8') as file:
        file .write(AnswerModifier(formatted_chatlog))


def ShowChatOnGUI():
    with open(rf'{TempDirPath}\Database.data', 'r', encoding='utf-8') as File:
        Data=File.read()
    if len(str(Data))>0:
        lines=Data.split('\n')
        result='\n'.join(lines)
        with open(rf'{TempDirPath}\Responses.data', 'w', encoding='utf-8') as File:
            File.write(result)

def InitialExecution():
    SetMicrophoneStatus("False")
    SetCancelStatus("False")
    ShowTextToScreen("")
    ShowDefaultChatIfNoChats()
    ChatLogIntegration()
    ShowChatOnGUI()

InitialExecution()

def CancellationRequested():
    return GetCancelStatus() == "True"

def ResetCancellation():
    SetCancelStatus("False")

def HandleCancellation():
    ShowTextToScreen(f"{Assistantname}: Cancelled.")
    SetAssistantStatus("Available...")
    ResetCancellation()
    return True

def ContinueIfNotCancelled(*_):
    return not CancellationRequested()

def IsCancelCommand(Query):
    return Query.lower().strip(" .?!") in {
        "cancel",
        "stop",
        "nevermind",
        "never mind",
        "forget it",
        "leave it",
    }

def MainExecution():
    TaskExecution=False
    ImageExecution=False
    ImageGenerationQuery=""

    ResetCancellation()
    SetAssistantStatus("Listening...")
    Query=SpeechRecognition(CancellationRequested)
    if CancellationRequested() or not Query:
        return HandleCancellation()

    if IsCancelCommand(Query):
        return HandleCancellation()

    ShowTextToScreen(f"{Username} : {Query}")
    SetAssistantStatus("Thinking...")

    Decision=FirstLayerDMM(Query)
    if CancellationRequested():
        return HandleCancellation()

    print("")
    print(f"Decision:{Decision}")
    print("")

    G=any([i for i in Decision if i.startswith("general")])
    R=any([i for i in Decision if i.startswith("realtime")])

    Merged_query=" and ".join(
        [" ".join(i.split()[1:]) for i in Decision if i.startswith("general") or i.startswith("realtime")]
    )

    for queries in Decision:
        if "generate" in queries:
            ImageGenerationQuery=str(queries)
            ImageExecution=True

    for queries in Decision:
        if TaskExecution==False:
            if any(queries.startswith(func) for func in Functions):
                SetAssistantStatus("Working...")
                run(Automation(list(Decision)))
                TaskExecution=True
                if CancellationRequested():
                    return HandleCancellation()

    if ImageExecution==True:

        with open(r"Frontend\Files\ImageGeneration.data","w") as file:
            file.write(f"{ImageGenerationQuery},True")

        try:
            p1=subprocess.Popen(['python',r'Backend\ImageGeneration.py'],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                stdin=subprocess.PIPE, shell=False)
            subprocesses_list.append(p1)

        except Exception as e:
             print(f"Error starting ImageGeneration.py: {e}")

    if TaskExecution and not G and not R:
        Answer = "Done."
        ShowTextToScreen(f"{Assistantname}: {Answer}")
        SetAssistantStatus("Available...")
        return True

    if G and R or R:
        # Placeholder for realtime/general processing continuation
        SetAssistantStatus("Searching...")
        # further processing would go here
        Answer=RealtimeSearchEngine(QueryModifier(Merged_query), CancellationRequested)
        if CancellationRequested():
            return HandleCancellation()
        ShowTextToScreen(f"{Assistantname}:{Answer}")
        SetAssistantStatus("Answering...")
        TextToSpeech(Answer, ContinueIfNotCancelled)
        if CancellationRequested():
            return HandleCancellation()
        return True
    
    else:
        for Queries in Decision:

            if "general" in Queries:
                SetAssistantStatus("Thinking...")
                QueryFinal=Queries.replace("general ","")
                Answer=ChatBot(QueryModifier(QueryFinal), CancellationRequested)
                if CancellationRequested():
                    return HandleCancellation()
                ShowTextToScreen(f"{Assistantname}:{Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer, ContinueIfNotCancelled)
                if CancellationRequested():
                    return HandleCancellation()
                return True
            
            elif "exit" in Queries:
                QueryFinal="okay, Bye!"
                Answer=ChatBot(QueryModifier(QueryFinal), CancellationRequested)
                ShowTextToScreen(f"{Assistantname}:{Answer}")
                SetAssistantStatus("Answering...")
                TextToSpeech(Answer, ContinueIfNotCancelled)
                SetAssistantStatus("Answering...")
                os._exit(1)


def FirstThread():
    while True:

        CurrentStatus=GetMicrophoneStatus()

        if CurrentStatus=="True":
            MainExecution()
        else:
            AIStatus=GetAssistantStatus()

            if "Available..." in AIStatus:
                sleep(0.1)
            else:
                SetAssistantStatus("Available...")

def SecondThread():
    GraphicalUserInterface()

if __name__=="__main__":
    thread2=threading.Thread(target=FirstThread,daemon=True)
    thread2.start()
    SecondThread()


        
