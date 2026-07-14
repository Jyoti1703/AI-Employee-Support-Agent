from typing import TypedDict
from pathlib import Path
import os

from dotenv import load_dotenv

from langgraph.graph import StateGraph, END

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma


# =====================================================
# Load Environment Variables
# =====================================================

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")


# =====================================================
# Initialize LLM
# =====================================================

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0
)


# =====================================================
# Load Existing Vector Database
# =====================================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "employee_db"

embedding_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2"
)

vector_store = Chroma(
    persist_directory=str(DB_PATH),
    embedding_function=embedding_model
)

retriever = vector_store.as_retriever(
    search_kwargs={
        "k": 3
    }
)


# =====================================================
# Agent State
# =====================================================

class AgentState(TypedDict):
    query: str
    intent: str
    documents: str
    sources: list
    response: str


# =====================================================
# Node 1 - Intent Detection
# =====================================================

def detect_intent(state):

    prompt = ChatPromptTemplate.from_template(
        """
        Classify the employee query into one category:

        HR
        Leave
        Holiday
        Benefits
        WFH
        Onboarding
        Referral
        General

        Query:
        {query}

        Return only category name.
        """
    )

    chain = prompt | llm

    intent = chain.invoke(
        {
            "query": state["query"]
        }
    ).content.strip()

    return {
        "intent": intent
    }


# =====================================================
# Node 2 - Retrieve Documents
# =====================================================

def retrieve_documents(state):

    docs = retriever.invoke(
        state["query"]
    )

    context = "\n\n".join(
        [
            doc.page_content
            for doc in docs
        ]
    )

    sources = []

    for doc in docs:

        source_name = Path(
            doc.metadata.get("source", "")
        ).name

        page_number = doc.metadata.get(
            "page",
            "N/A"
        )

        sources.append(
            f"{source_name} - Page {page_number}"
        )

    return {
        "documents": context,
        "sources": list(set(sources))
    }


# =====================================================
# Node 3 - Generate Response
# =====================================================

def generate_response(state):

    prompt = ChatPromptTemplate.from_template(
        """
        You are an AI Employee Support Agent for India-based employees.

        Your responsibilities include helping employees with:

        - Leave Policies
        - Holiday Calendar
        - Employee Benefits
        - Flexible Work From Home Policy
        - Onboarding Information
        - Employee Referral Policy
        - HR Guidelines
        - Company Policies

        Important Instructions:

        1. The holiday calendar, leave policy, onboarding process,
           employee referral policy and HR policies are applicable
           only to employees located in India.

        2. Use ONLY the information provided in the context.

        3. Do not make up information.

        4. If the answer is not available in the context,
           respond exactly:

           "I could not find this information in the available company documents."

        5. If the user sends a greeting such as:

           - Hi
           - Hello
           - Hey
           - Good Morning
           - Good Afternoon
           - Good Evening
           - How are you

           Respond with:

           Hello! 👋

           I'm your AI Employee Support Agent.

           I can help you with:

           • Leave Policies
           • India Holiday Calendar
           • Flexible Work From Home Policy
           • India Onboarding Information
           • Employee Referral Policy
           • HR Guidelines

           How can I assist you today?

        6. If the question is unrelated to employee services,
           HR policies, holidays, onboarding, referral policy,
           workplace guidelines or company documents, respond:

           I'm designed to assist employees with company-related HR,
           leave, holiday, onboarding, referral and workplace policy
           questions. Please ask a question related to employee
           services or company policies.

        7. Keep answers professional, concise and employee-friendly.

        Context:
        {documents}

        Employee Question:
        {query}

        Answer:
        """
    )

    chain = prompt | llm

    answer = chain.invoke(
        {
            "documents": state["documents"],
            "query": state["query"]
        }
    ).content

    sources_text = ""

    if state.get("sources"):

        sources_text += "\n\nSources:\n"

        for source in state["sources"]:
            sources_text += f"- {source}\n"

    return {
        "response": answer + sources_text
    }


# =====================================================
# Build LangGraph Workflow
# =====================================================

workflow = StateGraph(
    AgentState
)

workflow.add_node(
    "detect_intent",
    detect_intent
)

workflow.add_node(
    "retrieve_documents",
    retrieve_documents
)

workflow.add_node(
    "generate_response",
    generate_response
)

workflow.add_edge(
    "detect_intent",
    "retrieve_documents"
)

workflow.add_edge(
    "retrieve_documents",
    "generate_response"
)

workflow.add_edge(
    "generate_response",
    END
)

workflow.set_entry_point(
    "detect_intent"
)

app = workflow.compile()


# =====================================================
# Public Function
# =====================================================

def ask_agent(query: str):

    result = app.invoke(
        {
            "query": query
        }
    )

    return result["response"]


# =====================================================
# Local Testing
# =====================================================

if __name__ == "__main__":

    while True:

        query = input("\nEmployee: ")

        if query.lower() in ["exit", "quit"]:
            break

        response = ask_agent(query)

        print("\nAgent:")
        print(response)
