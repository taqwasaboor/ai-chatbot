from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
import os
import json
from datetime import datetime
from typing import List 


#load envirenment  variable
load_dotenv()
app = FastAPI()

#mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

#initialize hugging face client
hf_token = os.getenv("HF_API_TOKEN")
client = InferenceClient(token=hf_token)

#store active connections
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        
    async def connect (self, websocket : WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        
    def disconnect (self, websocket: WebSocket):
        self.active_connections.remove(websocket)
        
    async def send_message(self, websocket: WebSocket, message: str):
        await websocket.send_text(message)
        
manager = ConnectionManager()

def get_ai_response(user_message: str) -> str:
    """Get response from Hugging face AI"""
    try:
        messages= [
            {"role": "user", "content": user_message}
        ]
        response = ""
        for message in client.chat_completion (
            messages=messages,
            model= "mistralai/Mistral-7B-Instruct-v0.2",
            max_tokens=150,
            stream= True,
        ):
            response += message.choices[0].delta.content
            
        return response.strip()
    except Exception as e:
        print(f"AI Error: {e}")
        return "Sorry, I'm having trouble thinking right now. Please try again!"
@app.get("/")
async def get():
    with open ("static/index.html", "r") as f:
        return HTMLResponse(f.read())

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    print("Client connected")
    
    try:
        while True:
            #receive message from client
            data = await websocket.receive_text()
            print(f"Received:{data}")
                
            message_data = json.loads(data)
            user_message =  message_data["message"]
                
                #Get Ai reponse
            bot_response = get_ai_response(user_message)
                
                #Send bot reesponse back
            response ={
                    "message": bot_response,
                    "sender": "bot",
                    "timestamp": datetime.now().isoformat()
                }
                
            print(f"Sending: {response}")
            await manager.send_message(websocket, json.dumps(response))
                
    except WebSocketDisconnect:
        print("client disconnected")
        manager.disconnect(websocket)
    except Exception as e:
        print(f"Error: {e}")
        manager.disconnect(websocket)
        
                
                
            