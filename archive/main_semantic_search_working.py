import random
import os

from dotenv import load_dotenv
from anthropic import Anthropic
from tavily import TavilyClient
import chromadb

load_dotenv()

api_key= os.getenv("ANTHROPIC_API_KEY") 
client=Anthropic(api_key=api_key)

tavily_key= os.getenv("TAVILY_API_KEY")
tavily= TavilyClient(api_key=tavily_key)

client_db= chromadb. Client()

client_db = chromadb. Client()


collection = client_db.create_collection("profiles")


documents=[
    "Lorraine Butler is the CEO of CPM in the UK and Ireland.",
    "CPM headquarters is located in Stokenchur h.",
    "MCP is an open standard that allows you to connect AI models and applications to external tools, data sourcers and services through a single consistent interface",
    "CPM was founded in 1936.",
    "Jenny Woodliffe is head of business intelligence.",
    "Tavily is a real-time web search and data retrieval API built specifically for AI agents and RAG",
    "Claude is a lare language model developed by anthropic",
    "ChromaDB is a vector database used for semantic search and retrieval"
]

ids= [
    "1",
    "2",
    "3",
    "4",
    "5",
    "6",
    "7",
    "8"
]

collection.add(
    documents=documents,
    ids=ids
)

name=input("what is your name")
age=input("what is your age") 
food=input("what is your favourite food" )
colour=input("what is your favourite colour" ) 
job=input("what is your job")
home=input("where do you live" )
hobbies=input("what are your hobbies")


print("Hello," + name)
print("you are "+age+" years old")
print("your favourite food is "+ food)
print("your favourite colour is" +colour)
print("my job is" + job)
print("i live in" +home)
print("my hobbies are" +hobbies)
  
import random
padel_options=[
        "padel is brialliant",
        "i love playing padel",
        "padel is the new tennis",
        "padel is a fun way to socialising"
    ] 
ai_options=[
    "AI is fascinating",
    "AI is changing the world",
    "AI can help solve tricky problems"
    ]

football_options = [
    " football is a great sport",
    "i enjoy watching football",
    " football brings people together",
    ]

import random
from datetime import datetime

while True:

    user_input= input("You: ")

    if user_input.lower()== "quit":
        print("Goodbye!")
        break
    elif "lorraine butler" in user_input.lower():
        print("Bot:Lorraine butler is the CEO of CPM in the UK & Ireland")
     
    elif "padel" in user_input.lower():
        print("Bot: " + random.choice(padel_options))

    elif "ai" in user_input.lower():
        print("Bot: " + random.choice(ai_options))

    elif "football" in user_input.lower():
        print("Bot: " + random.choice(football_options))
    

    elif user_input.lower()=="gym":
        print("Bot: going to the gym is a great way to stay healthy and strong.")
    elif "movie" in user_input.lower():
        print("Bot:movies are a great way to relax and spend sometime unwinding")
    elif"harriette braginton" in user_input.lower():
        print("Bot: Harriette Braginton is the best CSE at CPM")
    elif"cam hughes" in user_input.lower():
        print("Bot: Cam Hughes is the AI Solutions Lead at CPM")
    elif "what is my name" in user_input.lower():
        print(f"Bot: your name is {name}")
    elif"what is my age" in user_input.lower():
        print("Bot: you are " + age + " years old")
    elif"where do i live" in user_input.lower():
        print("Bot: you live in " + home)
    elif"what is my job" in user_input.lower():
        print("Bot: you're a " + job)
    elif"who created this chatbot" in user_input.lower():
        print ("Bot: Mahad created me using python!")
    elif"how are you doing" in user_input.lower():
        print("Bot: I'm doing great thanks for asking!")
    elif"tell me about myself" in user_input.lower():
        print(f"Bot: you're{name}, currently working as an{job} living in{home}, You also like{hobbies}")
    elif"lee ellison" in user_input.lower():
        print("Bot: Lee Ellison is a client service manager at CPM and, despite his many talets, occasionally hits a golf ball backwards")
    elif"Lorraine butler" in user_input.lower():
        print("Bot: Lorraine butler is the CEO of CPM in the UK and Ireland")
    elif"what is the time" in user_input.lower():
        print(f"Bot:the current time is {datetime.now().strftime('%H:%M')}")
    elif"date" in user_input.lower():
        print(f"Bot: Today's date is {datetime.now().strftime('%d/%m/%Y')}")
    elif"what day is it today" in user_input.lower():
        print(f"Bot:Today is {datetime.now().strftime('%A')}")

    else:
        
        results = collection.query(
        query_texts=[user_input],
        n_results=1
    )

        print("REACHED RAG SECTION")

        context = results["documents"][0][0]

        print("CONTEXT:", context)

        response=client.messages.create(
            model="claude-sonnet-5-5",
            max_tokens=300,
            messages=[
                {
                    "role": "user",
                    "content" : f"Context: {context}\n\nQuestion: {user_input}\n\nAnswer using the context above."
                }
            ]
        )

print("RAW RESPONSE:", response)

