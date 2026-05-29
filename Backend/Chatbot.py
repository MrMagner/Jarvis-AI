from groq import Groq
from json import JSONDecodeError, dump, load
import datetime
from pathlib import Path
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

Username = env_vars.get("Username", "User")
AssistantName = env_vars.get("AssistantName", env_vars.get("Assistantname", "Jarvis"))
GroqAPIKey = env_vars.get("GroqAPIKey")
ChatLogPath = Path("Data") / "ChatLog.json"

client = Groq(api_key=GroqAPIKey)

messages=[]

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {AssistantName} which also has real-time up-to-date information from the internet.
*** Do not tell time until I ask, do not talk too much, just answer the question.***
*** Reply in only English, even if the question is in Hindi, reply in English.***
*** Do not provide notes in the output, just answer the question and never mention your training data. ***
"""

SystemChatBot=[
    {"role":"system","content":System}
]

try:
    ChatLogPath.parent.mkdir(parents=True, exist_ok=True)
    with open(ChatLogPath, "r") as f:
        messages=load(f)
except (FileNotFoundError, JSONDecodeError):
    with open(ChatLogPath, "w") as f:
        dump([],f)


def RealtimeInformation():
    current_data_time=datetime.datetime.now()
    day=current_data_time.strftime("%A")
    date=current_data_time.strftime("%d")
    month=current_data_time.strftime("%B")
    year=current_data_time.strftime("%Y")
    hour=current_data_time.strftime("%H")
    minute=current_data_time.strftime("%M")
    second=current_data_time.strftime("%S")

    data=f"Please use this real-time information if needed,\n"
    data+=f"Day: {day}\nDate:{date}\nMonth: {month}\nYear: {year}\n"
    data+=f"Time:{hour} hours: {minute} minutes: {second} seconds\n"
    return data

def AnswerModifier(Answer):
    lines=Answer.split("\n")
    non_empty_lines=[line for line in lines if line.strip()]
    modified_answer="\n".join(non_empty_lines)
    return modified_answer

def ChatBot(Query, should_cancel=lambda: False):
    """this function sends the user's query to the chatbot and returns the AI'S response"""

    try:
        if should_cancel():
            return ""

        with open(ChatLogPath, "r") as f:
            messages=load(f)
        messages.append({"role":"user","content":f"{Query}"})

        completion=client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=SystemChatBot+[{"role":"system","content":RealtimeInformation()}]+messages,
            max_tokens=1024,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None
        )

        Answer=""

        for chunk in completion:
            if should_cancel():
                return ""

            if chunk.choices[0].delta.content:
                Answer+=chunk.choices[0].delta.content
            
        Answer=Answer.replace("</s>","")

        messages.append({"role":"assistant","content":f"{Answer}"})

        with open(ChatLogPath, "w") as f:
            dump(messages,f,indent=4)

        return AnswerModifier(Answer=Answer)
    except Exception as e:
        print(f"An error occurred: {e}")
        with open(ChatLogPath, "w") as f:
            dump([],f,indent=4)
        return "Sorry, I couldn't process that request right now."
    
if __name__=="__main__":
    while True:
        user_input=input("Enter Your Question: ")
        print(ChatBot(Query=user_input))

