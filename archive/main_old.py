
import os

from dotenv import load_dotenv
from anthropic import Anthropic
from tavily import TavilyClient
import chromadb

load_dotenv()

from phoenix.otel import register
from openinference.instrumentation.anthropic import AnthropicInstrumentor

tracer_provider = register(project_name="claude chatbot")
AnthropicInstrumentor().instrument(tracer_provider=tracer_provider)

api_key= os.getenv("ANTHROPIC_API_KEY") 
client=Anthropic(api_key=api_key)

tavily_key= os.getenv("TAVILY_API_KEY")
tavily= TavilyClient(api_key=tavily_key)


client_db = chromadb. Client()


collection = client_db.create_collection("profiles")


documents=[
    "Lorraine Butler is the CEO of CPM in the UK and Ireland.",
    "CPM headquarters is located in Stokenchurch.",
    "MCP is an open standard that allows you to connect AI models and applications to external tools, data sourcers and services through a single consistent interface",
    "CPM was founded in 1936.",
    "Jenny Woodliffe is head of business intelligence at CPM. She oversees organization reporting, analytics infrastructure, artificial intelligence and data-driven decision-making so leadership has trusted, consistent metrics ",
    "Tavily is a real-time web search and data retrieval API built specifically for AI agents and RAG",
    "Claude is a lare language model developed by anthropic",
    "ChromaDB is a vector database used for semantic search and retrieval",
    "Jenny Chapman is a lead recruiter "
]

ids= [
    "1",
    "2",
    "3",
    "4",
    "5",
    "6",
    "7",
    "8",
    "9"
]

collection.add(
    documents=documents,
    ids=ids
)

name= "Mahad"
age= "27"
food= "Alfredo"
colour= " Gray" 
job= "AI Delivery Co-Ordinator"
home="Birmingham"
hobbies= "gym & padel"

from datetime import datetime

while True:

    user_input= input("You: ")

    if user_input.lower()== "quit":
        print("Goodbye!")
        break
    elif "lorraine butler" in user_input.lower():
        print("Bot:Lorraine butler is the CEO of CPM in the UK & Ireland")
     

    elif user_input.lower()=="gym":
        print("Bot: going to the gym is a great way to stay healthy and strong.")
    elif "movie" in user_input.lower():
        print("Bot:movies are a great way to relax and spend sometime unwinding")
    elif"harriette braginton" in user_input.lower():
        print("Bot: Harriette Braginton is a client service executive on the SBD account at CPM ")
    elif"cam hughes" in user_input.lower():
        print("Bot: Cam Hughes is the AI Solutions Lead at CPM, he manages the AI Delivery Co-Ordinator as well as the AI Delivery Specialist")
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
        print("Bot: Lee Ellison is a client service manager at CPM, and oversees the field operations's on the SBD account")
    elif"Jenni Chapman" in user_input.lower():
        print("Jenni Chapman is the lead recruiter at Cosine, overseeing recruitment stratergies and manages the end-to-end hiring process at CPM")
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

        context = results["documents"][0][0]

        try:
            web = tavily.search(query=user_input, max_results=3)
            web_context = "\n".join(r["content"] for r in web["results"])
            today = datetime.now().strftime("%A %d %B %Y")

            response=client.messages.create(
                model="claude-sonnet-5-5",
                max_tokens=1024,
                system="You are a chat bot created by Mahad using Python. If anyone asks who made or created you, say Mahad created you using Python.",
                messages=[
                    {
                        "role": "user",
                        "content": f"Today's date is {today}.\n\nFrom my documents:\n{context}\n\nFrom a web search:\n{web_context}\n\nUse whichever is relevant to answer. If the web results aren't about the question, ignore them completely and dont mention searching the web or what you didn't find. Never mention the documents or web search in your answer, just answer naturally. Keep it short and friendly: 1-3 sentences, or about 4 lines for a poem.\n\nQuestion: {user_input}"
                    }
                ]
            )

            answer = "".join(b.text for b in response.content if b.type == "text")
            print("Bot:", answer)

        except Exception as e:
            print("Bot: Sorry i couldn't get an answer right now.")

