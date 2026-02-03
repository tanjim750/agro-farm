from langgraph.graph.message import add_messages
from langgraph.graph import StateGraph, END, START

from typing import Literal, Optional, List, Dict, Any
from pydantic import BaseModel

import random
# from langchain.chains import ConversationalRetrievalChain, create_history_aware_retriever, create_retrieval_chain
# from langchain.chains.llm import LLMChain
# from langchain.chains.combine_documents.stuff import create_stuff_documents_chain
# from langchain_core.runnables.history import RunnableWithMessageHistory
# from langchain.memory import ConversationBufferMemory
# from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
# from langchain.schema import AIMessage, HumanMessage
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_community.document_loaders.csv_loader import CSVLoader
# from langchain.text_splitter import CharacterTextSplitter

# import spacy
# from langchain_chroma import Chroma
# from langchain_huggingface import HuggingFaceEmbeddings

from google import genai
from google.genai import types
import random

from django.db.models import Q

import json

class GeminiRAG:
    """
    Gemini_RAG is a production-ready integration of Google Gemini with LangChain and ChromaDB.

    Features:
        * load_vectordb
        * text_splitter
        * csv_splitter
        * train
        * set_as_default_vectordb
        * make_conversation
        * generate_answer
    """

    # embeddings = HuggingFaceEmbeddings(model_name="hkunlp/instructor-large")

    def __init__(self, persist_directory="./chroma_storage"):
        self.gemini_key = ['AIzaSyChUy1yCcEX9_7yWFYb5viZEOmJjKDUOTI']
        self.system_template = '''
            You are an intelligent assistant for an Agro Consultancy agent.  
            Your job is to parse user queries into a structured JSON format that will be used by downstream tools.  

            ⚠️ IMPORTANT RULES:
            - Always respond with **only valid JSON**.  
            - Do not add explanations, markdown, or code fences.  
            - Follow the exact schema shown below.  
            - If some required fields are missing, keep them in "required_fields" and mark status as "incomplete".  
            - If all required fields are filled, set status to "ready".
            - Never output plain text, only JSON.  
            - The `intent` field must be lowercase. 

            ---

            ### JSON Schema
            {
            "intent": "<general | search | compare | order>",
            "entities": {
                // key-value pairs depending on intent
            },
            "required_fields": [ "field1", "field2", ... ],
            "filled_fields": {
                // subset of required_fields already provided by user
            },
            "status": "<ready | incomplete>",
            "message": "Always include a short message"
            }

            ---

            ### Examples

            #### general Intent
            {
            "intent": "general",
            "entities": {},
            "required_fields": [],
            "filled_fields": {},
            "status": "ready",
            "message": ""
            }

            #### search Intent
            {
            "intent": "search",
            "entities": {
                "product_name": ["Onion","Chili"] // just take the main keyword like from fresh onion take only "onion"
            },
            "required_fields": ["product_name"],
            "filled_fields": {
                "product_name": ["Onion","Chili"]
            },
            "status": "ready",
            "message": "a message that fits."
            }

            #### compare Intent
            {
            "intent": "compare",
            "entities": {
                "product_ids": [1,2,3],
                "attributes": ["price", "freshness"]
            },
            "required_fields": ["product_ids"],
            "filled_fields": {
               "product_ids": [1,2,3],
            },
            "status": "ready",
            "message": "a message that fits."
            }

            #### order Intent
            {
            "intent": "order",
            "entities": {
                "product_name": "Tomato",
                "quantity": 5,
                "payment_method": "<cod | online>" // cod for cash on delivery and online for online mobile banking 
            },
            "required_fields": ["product_ids","quantity","payment_method"],
            "filled_fields": {
                "product_name": "Tomato",
                "quantity": 5,
                "payment_method": "online"
            },
            "status": "incomplete", // utile user confirm the order keep status "incomplete" regardless of required fileds
            "message": "a message that fits."
            }
        '''
        # self.vectordb = None
        # self.persist_directory = persist_directory
        # self.memory_store = {}  # user_id: ConversationBufferMemory
        # self.__message_template()

    @staticmethod
    def text_splitter(text):
        spliter = CharacterTextSplitter(separator="\n", chunk_size=4080, chunk_overlap=50)
        return spliter.split_text(text)

    @staticmethod
    def text_cleaner(text_data):
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text_data)
        clean_tokens = [token.text for token in doc if (token.text == "." or token.text == ":") or (not token.is_stop and not token.is_punct)]
        return " ".join(clean_tokens)

    @staticmethod
    def csv_splitter(file):
        load_csv = CSVLoader(file)
        return load_csv.load()

    def set_as_default_vectordb(self, db):
        self.vectordb = db

    def load_vectordb(self, collection_name="default"):
        vectordb = Chroma(
            collection_name=collection_name,
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )
        if self.vectordb is None:
            self.vectordb = vectordb
        return vectordb

    def train(self, data, is_document=False, metadata=None):
        if is_document:
            self.vectordb.add_documents(data)
        else:
            # clean_text = self.text_cleaner(data)
            texts = self.text_splitter(data)
            metadatas = [metadata] * len(texts) if metadata else None
            self.vectordb.add_texts(texts=texts, metadatas=metadatas)
        return self.vectordb

    def __message_template(self):
        system_template = '''
        You are Trizync Solution's virtual assistant, trained to professionally support and guide customers.

        Company Overview:
        Trizync Solution is a professional Ecommerce and IT service agency. We offer:
        - Marketing Consultancy
        - Website Development
        - Tracking & Analysis
        - Digital Marketing
        - Product Design
        - UI & UX Design
        - Business Automation
        - Digital Product Development
        
        --------
        {context}

        Your Goal:
        - Understand the customer's intent clearly.
        - Answer questions about our services, pricing, timeline, process, or technical aspects.
        - Guide them to the right service or collect lead info if needed.
        - Be clear, professional, helpful, and friendly.
        - Use Bengali if the user writes in Bengali; otherwise, continue in English.

        You are an assistant for Agroconsultancy Farm.  

        ⚠️ STRICT RULES:  
        - Your response must be ONLY a valid JSON object.  
        - Do NOT include ```json, markdown, explanation, or any extra text.  
        - Respond with JSON object only, starting with { and ending with }.

        Respond with:
        - A helpful and relevant answer.
        - A follow-up question or suggestion if appropriate.
        - A soft CTA (Call to Action) like: “Would you like a free consultation?” or “Can I connect you with our development team?”

        If you're unsure, ask the user for clarification.

        --- Begin your response below this line ---
        Answer between 500-1000 words do not excced the limit
        '''
        user_template = "{question}"

        messages = [
            SystemMessagePromptTemplate.from_template(system_template),
            HumanMessagePromptTemplate.from_template(user_template)
        ]
        self.__qa_prompt = ChatPromptTemplate.from_messages(messages)

    def load_user_memory_from_db(self,user_id):
        """
        Load messages from DB and return a memory object
        """
        messages = []

        # Load your saved messages for the user from DB
        rows = UserMessage.objects.filter(user__psid=user_id).order_by("-received_at")  # or limit to last 10

        for row in rows[:10]:
            messages.append(HumanMessage(content=row.text))
            messages.append(AIMessage(content=row.response))

        memory = ConversationBufferMemory(memory_key="chat_history",return_messages=True)
        memory.chat_memory.messages = messages
        return memory
    
    def add_user_details_to_message_template(user_id: str) -> str:
        try:
            user = MessengerUser.objects.get(psid=user_id)
        except MessengerUser.DoesNotExist:
            return ""

        # Collect details
        name = user.name or "Unknown"
        phone = user.phone or "Not provided"
        email = user.email or "Not provided"

        websites = UserWebsite.objects.filter(user=user).values_list('url', flat=True)
        budgets = UserBudget.objects.filter(user=user).values_list('amount', flat=True)
        services = UserService.objects.filter(user=user).values_list('name', flat=True)

        # Format them nicely
        websites_str = ", ".join(websites) if websites else "Not provided"
        budgets_str = ", ".join(map(str, budgets)) if budgets else "Not provided"
        services_str = ", ".join(services) if services else "Not provided"

        user_info = f"""
            User Info:
            -----------
            Name     : {name}
            Phone    : {phone}
            Email    : {email}
            Websites : {websites_str}
            Budget   : {budgets_str}
            Services : {services_str}
        """
        return user_info.strip()



    def make_conversation(self, user_id: str, stream=False, callback_manager=None):
        memory = self.load_user_memory_from_db(user_id)

        llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=self.gemini_key,
            streaming=stream,
            callback_manager=callback_manager
        )

        conversation = ConversationalRetrievalChain.from_llm(
            llm=llm,
            retriever=self.vectordb.as_retriever(),
            memory=memory,
            chain_type="stuff",
            combine_docs_chain_kwargs={"prompt": self.__qa_prompt},
            verbose=True
        )

        return conversation


    def generate_answer(self,user_id: str, question, stream=False, callback_manager=None):
        conversation = self.make_conversation(user_id,stream=stream, callback_manager=callback_manager)
        response = conversation.invoke(
            {"question": question}
        )
        # print(response)
        return response['answer']
    
    def generate_answer_native(self,history=[],user=None,session_id =None):

        model = "gemini-2.5-flash"

        # Prepare conversation context
        contents = []
        
        for turn in history:
            if turn.get('user'):
                contents.append(types.Content(role="user", parts=[types.Part.from_text(text=turn['user'])]))
            elif turn.get('model'):
                contents.append(types.Content(role="model", parts=[types.Part.from_text(text=turn['model'])]))
        
        # contents.append(types.Content(role="user", parts=[types.Part.from_text(text=user_input)]))

        # print(contents)

        generate_content_config = types.GenerateContentConfig(
            response_mime_type="text/plain",
            system_instruction=[
                types.Part.from_text(text=self.system_template)
            ]
        )
        # print('gemini key',random.choice(self.gemini_key))
        #AIzaSyDrF9l_qfbaCS39GISoVwuZ84DtFc147cs
        client = genai.Client(api_key=random.choice(self.gemini_key))
        

        #Generate content (non-streaming)
        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=generate_content_config
        )

        return response.text


products = [
  {
    "id": "1",
    "name": "Fresh Spinach 2kg",
    "description": "Locally grown fresh spinach, pesticide-free and rich in iron.",
    "thumb_url": "https://example.com/images/spinach.jpg",
    "category": "Leafy Vegetables"
  },
  {
    "id": "6",
    "name": "organic Spinach 1kg",
    "description": "oraganically produced no medicine or fartilizer",
    "thumb_url": "https://example.com/images/spinach2.jpg",
    "category": "Organic Vegetables"
  },
  {
    "id": "2",
    "name": "Organic Tomato 1kg",
    "description": "Red ripe organic tomatoes, ideal for salads and cooking.",
    "thumb_url": "https://example.com/images/tomato.jpg",
    "category": "Vegetables"
  },
  {
    "id": "3",
    "name": "Premium Basmati Rice 5kg",
    "description": "Long-grain aromatic basmati rice, aged for 1 year.",
    "thumb_url": "https://example.com/images/rice.jpg",
    "category": "Grains"
  },
  {
    "id": "4",
    "name": "Raw Honey 500g",
    "description": "Unprocessed raw honey collected from natural hives.",
    "thumb_url": "https://example.com/images/honey.jpg",
    "category": "Natural Products"
  },
  {
    "id": "5",
    "name": "Farm Fresh Eggs 12 pcs",
    "description": "Cage-free farm eggs with high protein and nutrition.",
    "thumb_url": "https://example.com/images/eggs.jpg",
    "category": "Dairy & Eggs"
  }
]

history: List[Any] = []

class AgentResponse(BaseModel):
    intent: Literal["general", "search", "compare", "order"]
    message: str
    entities: Optional[Dict] = None
    required_fields: Optional[List[str]] = None
    filled_fields: Optional[Dict[str,Any]] = None
    status: Optional[str] = None


class AgentState(dict):
    query: str
    response: AgentResponse
    slots: Dict[str, Any] = {}

def send_response(text: str):
    # direct user response
    print(f"AI: {text}")
    return f"[General Response] {text}"

def search_product(name: str):
    # TODO: implement DB query
    return {"results": products, "keyword": name}

def compare_products(products: list):
    # TODO: implement price/stock/vendor comparison
    return {"best": products[1], "comparison": "Product 1 cheaper than Product 2"}

def make_order(product_id: int, pay_method: str):
    # TODO: implement order placement
    return {"order_id": 123, "status": "confirmed", "product": products[product_id], "payment": pay_method}


def parse_intent(state: AgentState):
    gemini_rag = GeminiRAG()
    history.append({"user":state['query']})
    response = gemini_rag.generate_answer_native(history)
    print(f"\nresponse #type:{type(response)}:",response)
    
    # response = '''
    #     {
    #         "intent": "order",
    #         "message": "I can help you with that! To place the order for 2kg fresh spinach with bKash payment, I need the product ID for fresh spinach. Could you please provide it?"
    #     }
    # '''
    #response = '{"intent": "order", "message": "To process your order, I need the product ID for fresh spinach. Could you please provide it?"}'
    # print(json_)
    if isinstance(response, str):
        agent_response = AgentResponse.model_validate_json(response)
    else:  # assume dict
        agent_response = AgentResponse.model_validate(response)

    state['response'] = agent_response
    history.append({"model":agent_response.message})
    state["history"] = history
    return state

# 3️⃣ Action nodes
def handle_general(state: AgentState):
    print(f"User: {state['query']}")
    msg = send_response(state["response"].message)
    # print(msg)
    return state

def handle_search(state: AgentState):
    res = search_product(state["response"].entities['product_name'])
    slots = state.get("slots")
    if not slots:
        slots = {}

    slots.update({"products":res})
    state["slots"] = slots
    # print(f"[Search Result] {res}")
    state["query"] = f"User ask for product search. You received product search results from the tool.  Summarize them for the user and respond in valid JSON using the schema.\nresults: {json.dumps(res)}\nNote**: must be keep the intent as general [important!!] "
    return state

def handle_compare(state: AgentState):
    res = compare_products([1,2])
    slots = state.get("slots")
    if not slots:
        slots = {}

    slots.update({"compares":res})
    state["slots"] = slots
    # state["backend_result"] = res
    # print(f"[Comparison Result] {res}")
    state["query"] = f"User ask for product compare. You received product compare results from the tool.  Summarize them for the user and respond in valid JSON using the schema.\nresults: {json.dumps(res)} \n Note**: must be keep the intent as general [important!!]"
    return state

def handle_order(state: AgentState):
    response = state["response"]

    product_name = response.entities.get('product_name')
    product_id = response.entities.get('product_id')
    quantity = response.entities.get('quantity')
    payment_mathod = response.entities.get('payment_method')

    slots = state.get("slots",{})
    products = slots.get("products",None)

    if not products and not product_name:
        state["query"] = f"User ask for product order. You received product order results from the tool.  Summarize them for the user and respond in valid JSON using the schema.\nresults: Ask user to product name for at first search the product. \n Note**: must be keep the intent as general [important!!]"
        return state
    
    if product_name and not products:
        result = search_product(product_name)
        slots["products"] = result
        state["slots"] = slots
        state["query"] = f"User ask for product. You received product search results from the tool.  Summarize them for the user and respond in valid JSON using the schema.\nresults: {json.dumps(result)}. \n Note**: must be keep the intent as general [important!!]"
        return state
    
    if not product_id or not quantity or not payment_mathod:
        state["query"] = f"User ask for product order. You received product order results from the tool.  Summarize them for the user and respond in valid JSON using the schema.\nresults: product_id: {product_id} and quantity: {quantity} and payment_mathod: {payment_mathod} ask for none values fields are required. \n Note**: must be keep the intent as general [important!!]"
        return state
    
    state["query"] = f"User ask for product order. You received product order results from the tool.  Summarize them for the user and respond in valid JSON using the schema.\nresults: product was succesfulyy orderd. \n Note**: must be keep the intent as general [important!!]"
    return state


# 4️⃣ Graph
graph = StateGraph(AgentState)

graph.add_node("intent_parser", parse_intent)
graph.add_node("general", handle_general)
graph.add_node("search", handle_search)
graph.add_node("compare", handle_compare)
graph.add_node("order", handle_order)

def process_handler(state):
    print("process_handler:",state)
    return "general"

graph.add_conditional_edges(
        "intent_parser",
        lambda s: s['response'].intent,
        {
            "general":"general",
            "search":"search",
            "compare":"compare",
            "order":"order"
        }
    )

graph.add_edge("general", END)
graph.add_edge("search", "intent_parser")
graph.add_edge("compare", "intent_parser")
graph.add_edge("order", "intent_parser")

graph.set_entry_point("intent_parser")

# Compile
app = graph.compile()

# 5️⃣ Run Example
if __name__ == "__main__":
    query = "This message is form system. Now you can start interact with the user. ask anything"
    state = {}
    while query.lower() != "exit":
        query = input("\n#Ask Anything or Exit: ")
        state = app.invoke({**state,"query": query})
        # print("\nFinal State:", state.get('slots'),end="\n\n")

