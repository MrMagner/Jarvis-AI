import requests
from bs4 import BeautifulSoup
from urllib.parse import quote_plus
from groq import Groq
from json import load, dump
import datetime
from dotenv import dotenv_values

env_vars = dotenv_values(".env")

Username = env_vars.get("Username", "User")
AssistantName = env_vars.get("AssistantName", env_vars.get("Assistantname", "Jarvis"))
GroqAPIKey = env_vars.get("GroqAPIKey")

client = Groq(api_key=GroqAPIKey)

System = f"""Hello, I am {Username}, You are a very accurate and advanced AI chatbot named {AssistantName} which has real-time up-to-date information from the internet.
*** Provide answers in a professional way with proper grammar and punctuation. ***
*** Use the provided search result data to answer the user's question when it is available. ***
*** If no search result text is available, answer directly using your knowledge and do not mention missing or empty search results. ***
*** Never output phrases like 'search results are empty', 'showing only [start] and [end]', or 'I couldn't find real-time information'. ***"""

try:
    with open("Data/ChatLog.json", "r") as f:
        messages = load(f)
except:
    with open("Data/ChatLog.json", "w") as f:
        dump([], f)


def WebSearch(prompt, max_results=5):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    }
    results = []

    try:
        response = requests.get(
            "https://www.bing.com/search",
            params={"q": prompt, "count": max_results},
            headers=headers,
            timeout=15,
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        for item in soup.select("li.b_algo")[:max_results]:
            link_tag = item.select_one("h2 a")
            description_tag = item.select_one("p")
            title = link_tag.get_text(" ", strip=True) if link_tag else ""
            url = link_tag.get("href", "") if link_tag else ""
            description = description_tag.get_text(" ", strip=True) if description_tag else ""

            if title or description:
                results.append({"title": title, "description": description, "url": url})

    except Exception:
        results = []

    if not results:
        try:
            ddg_response = requests.get(
                "https://api.duckduckgo.com/",
                params={
                    "q": prompt,
                    "format": "json",
                    "no_redirect": "1",
                    "skip_disambig": "1",
                },
                headers=headers,
                timeout=15,
            )
            ddg_response.raise_for_status()
            ddg_data = ddg_response.json()
            abstract = ddg_data.get("AbstractText", "").strip()
            abstract_url = ddg_data.get("AbstractURL", "")
            if abstract:
                results.append({"title": "DuckDuckGo Instant Answer", "description": abstract, "url": abstract_url})
            for topic in ddg_data.get("RelatedTopics", [])[:max_results]:
                if isinstance(topic, dict) and topic.get("Text"):
                    results.append(
                        {
                            "title": topic.get("Text", ""),
                            "description": BeautifulSoup(topic.get("Result", ""), "html.parser").get_text(" ", strip=True),
                            "url": topic.get("FirstURL", ""),
                        }
                    )
                    if len(results) >= max_results:
                        break
        except Exception:
            pass

    if not results:
        return ""

    answer = f"The search results for '{prompt}' are:\n[start]\n"
    for item in results[:max_results]:
        answer += f"Title: {item['title']}\nDescription: {item['description']}\nURL: {item['url']}\n\n"
    answer += "[end]"
    return answer


def AnswerModifier(Answer):
    lines = Answer.split("\n")
    non_empty_lines = [line for line in lines if line.strip()]
    modified_answer = "\n".join(non_empty_lines)
    return modified_answer

SystemChatBot = [
    {"role": "system", "content": System},
    {"role": "user", "content": "Hi"},
    {"role": "assistant", "content": "Hello, how can I help you?"},
]


def Information():
    data = ""
    current_data_time = datetime.datetime.now()
    day = current_data_time.strftime("%A")
    date = current_data_time.strftime("%d")
    month = current_data_time.strftime("%B")
    year = current_data_time.strftime("%Y")
    hour = current_data_time.strftime("%H")
    minute = current_data_time.strftime("%M")
    second = current_data_time.strftime("%S")
    data += f"Please use this real-time information if needed,\n"
    data += f"Day: {day}\n"
    data += f"Date:{date}\n"
    data += f"Month: {month}\n"
    data += f"Year: {year}\n"
    data += f"Time:{hour} hours: {minute} minutes: {second} seconds\n"
    return data


def RealtimeSearchEngine(prompt, should_cancel=lambda: False):
    global SystemChatBot, messages

    messages.append({"role": "user", "content": f"{prompt}"})

    try:
        if should_cancel():
            return ""

        search_content = WebSearch(prompt)
        if should_cancel():
            return ""

        completion_messages = SystemChatBot.copy()
        if search_content:
            completion_messages.append({"role": "assistant", "content": search_content})
        completion_messages.append(
            {
                "role": "system",
                "content": "If no search result text is available, answer using your own knowledge and do not mention missing or empty search results. Only use search text when it is present.",
            }
        )
        completion_messages.append({"role": "user", "content": f"{prompt}"})

        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=completion_messages,
            max_tokens=2048,
            temperature=0.7,
            top_p=1,
            stream=True,
            stop=None,
        )

        Answer = ""

        for chunk in completion:
            if should_cancel():
                return ""

            if chunk.choices[0].delta.content:
                Answer += chunk.choices[0].delta.content

        Answer = Answer.strip().replace("</s>", "")
    except Exception as e:
        print(f"Realtime search error: {e}")
        Answer = "Sorry, I couldn't complete the realtime search right now."

    messages.append({"role": "assistant", "content": f"{Answer}"})

    with open(r"Data/ChatLog.json", "w") as f:
        dump(messages, f, indent=4)

    return AnswerModifier(Answer=Answer)


if __name__ == "__main__":
    while True:
        prompt = input("Enter your prompt: ")
        print(RealtimeSearchEngine(prompt))
