"""
RAG Agent Module
Main agent that integrates all components
"""
import os
from typing import List, Dict, Optional, Generator, Tuple
from dataclasses import dataclass, field

from ..retrieval.retriever import Retriever, RetrievalResult, create_retriever
from ..llm.gpt_client import GPTClient, ChatResponse, create_gpt_client


@dataclass
class AgentResponse:
    """Complete response from the RAG agent"""
    answer: str
    sources: List[Dict]
    tokens_used: Dict
    retrieved_docs: int
    
    def to_dict(self) -> dict:
        return {
            'answer': self.answer,
            'sources': self.sources,
            'tokens_used': self.tokens_used,
            'retrieved_docs': self.retrieved_docs
        }


@dataclass
class ConversationTurn:
    """A single turn in the conversation"""
    query: str
    response: str
    sources: List[Dict] = field(default_factory=list)


class RAGAgent:
    """
    Main RAG Agent for MaxMSP assistance
    
    Integrates:
    - Document retrieval from vector store
    - Context-aware response generation
    - Multi-turn conversation support
    - Bilingual (Korean/English) support
    """
    
    def __init__(
        self,
        retriever: Retriever = None,
        gpt_client: GPTClient = None,
        api_key: str = None,
        persist_directory: str = "./data/vectordb",
        collection_name: str = "maxmsp_docs",
        llm_model: str = "gpt-4o-mini",
        top_k: int = 5
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.top_k = top_k
        
        # Initialize retriever
        if retriever:
            self.retriever = retriever
        else:
            self.retriever = create_retriever(
                persist_directory=persist_directory,
                collection_name=collection_name,
                api_key=self.api_key
            )
        
        # Initialize GPT client
        if gpt_client:
            self.gpt_client = gpt_client
        else:
            self.gpt_client = create_gpt_client(
                api_key=self.api_key,
                model=llm_model
            )
        
        # Conversation history
        self.conversation_history: List[ConversationTurn] = []
    
    def query(
        self,
        question: str,
        use_retrieval: bool = True,
        top_k: int = None,
        category_filter: str = None,
        user_context: str = None
    ) -> AgentResponse:
        """Process a user query"""
        top_k = top_k or self.top_k
        
        # Retrieve relevant documents
        context = ""
        sources = []
        retrieved_count = 0
        
        if use_retrieval:
            context, results = self.retriever.retrieve_with_context(
                query=question,
                top_k=top_k
            )
            retrieved_count = len(results)
            
            sources = [
                {
                    'title': r.metadata.get('title', 'Unknown'),
                    'url': r.metadata.get('url', ''),
                    'score': round(r.score, 3),
                    'category': r.metadata.get('category', '')
                }
                for r in results
            ]
        
        # Add user's project context to the context if provided
        if user_context and user_context.strip():
            context = f"[USER PROJECT CONTEXT]\n{user_context.strip()}\n\n[DOCUMENTATION]\n{context}"
        
        # Generate response
        response = self.gpt_client.chat(
            message=question,
            context=context,
            use_history=True
        )
        
        # Store in conversation history
        self.conversation_history.append(ConversationTurn(
            query=question,
            response=response.content,
            sources=sources
        ))
        
        return AgentResponse(
            answer=response.content,
            sources=sources,
            tokens_used=response.usage,
            retrieved_docs=retrieved_count
        )
    
    def query_stream(
        self,
        question: str,
        use_retrieval: bool = True,
        top_k: int = None
    ) -> Generator[Tuple[str, Optional[List[Dict]]], None, None]:
        """Process a query with streaming response"""
        top_k = top_k or self.top_k
        
        # Retrieve context
        context = ""
        sources = []
        
        if use_retrieval:
            context, results = self.retriever.retrieve_with_context(
                query=question,
                top_k=top_k
            )
            sources = [
                {
                    'title': r.metadata.get('title', 'Unknown'),
                    'url': r.metadata.get('url', ''),
                    'score': round(r.score, 3)
                }
                for r in results
            ]
        
        # First yield includes sources
        first_chunk = True
        full_response = ""
        
        for chunk in self.gpt_client.chat_stream(
            message=question,
            context=context,
            use_history=True
        ):
            full_response += chunk
            if first_chunk:
                yield (chunk, sources)
                first_chunk = False
            else:
                yield (chunk, None)
        
        # Store in history
        self.conversation_history.append(ConversationTurn(
            query=question,
            response=full_response,
            sources=sources
        ))
    
    def get_conversation_history(self) -> List[Dict]:
        """Get conversation history"""
        return [
            {
                'query': turn.query,
                'response': turn.response,
                'sources': turn.sources
            }
            for turn in self.conversation_history
        ]
    
    def clear_conversation(self) -> None:
        """Clear conversation history"""
        self.conversation_history = []
        self.gpt_client.clear_history()


def create_agent(
    api_key: str = None,
    persist_directory: str = "./data/vectordb",
    collection_name: str = "maxmsp_docs",
    llm_model: str = "gpt-4o-mini"
) -> RAGAgent:
    """Factory function to create a configured RAG Agent"""
    return RAGAgent(
        api_key=api_key,
        persist_directory=persist_directory,
        collection_name=collection_name,
        llm_model=llm_model
    )