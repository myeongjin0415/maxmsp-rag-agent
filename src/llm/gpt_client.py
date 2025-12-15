"""
GPT Client Module
Handles communication with OpenAI GPT API
"""
import os
from typing import List, Dict, Generator
from dataclasses import dataclass

from openai import OpenAI

from .prompts import PromptTemplates


@dataclass
class ChatMessage:
    """Represents a chat message"""
    role: str
    content: str
    
    def to_dict(self) -> dict:
        return {'role': self.role, 'content': self.content}


@dataclass
class ChatResponse:
    """Represents a response from GPT"""
    content: str
    model: str
    usage: Dict
    finish_reason: str


class GPTClient:
    """Client for OpenAI GPT API"""
    
    def __init__(
        self,
        api_key: str = None,
        model: str = "gpt-4o-mini",
        temperature: float = 0.7,
        max_tokens: int = 2000
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        
        self.system_prompt = PromptTemplates.SYSTEM_PROMPT
        self.conversation_history: List[ChatMessage] = []
    
    def chat(
        self,
        message: str,
        context: str = None,
        use_history: bool = True
    ) -> ChatResponse:
        """Send a chat message and get response"""
        messages = [{"role": "system", "content": self.system_prompt}]
        
        # Add conversation history
        if use_history and self.conversation_history:
            for msg in self.conversation_history[-10:]:
                messages.append(msg.to_dict())
        
        # Build user message with context
        if context:
            query_type = PromptTemplates.detect_query_type(message)
            user_content = PromptTemplates.get_rag_prompt(
                question=message,
                context=context,
                prompt_type=query_type
            )
        else:
            user_content = message
        
        messages.append({"role": "user", "content": user_content})
        
        # Call API
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens
        )
        
        assistant_message = response.choices[0].message.content
        
        # Update history
        self.conversation_history.append(ChatMessage("user", message))
        self.conversation_history.append(ChatMessage("assistant", assistant_message))
        
        return ChatResponse(
            content=assistant_message,
            model=response.model,
            usage={
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'total_tokens': response.usage.total_tokens
            },
            finish_reason=response.choices[0].finish_reason
        )
    
    def chat_stream(
        self,
        message: str,
        context: str = None,
        use_history: bool = True
    ) -> Generator[str, None, None]:
        """Send a chat message and stream the response"""
        messages = [{"role": "system", "content": self.system_prompt}]
        
        if use_history and self.conversation_history:
            for msg in self.conversation_history[-10:]:
                messages.append(msg.to_dict())
        
        if context:
            query_type = PromptTemplates.detect_query_type(message)
            user_content = PromptTemplates.get_rag_prompt(
                question=message,
                context=context,
                prompt_type=query_type
            )
        else:
            user_content = message
        
        messages.append({"role": "user", "content": user_content})
        
        stream = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            stream=True
        )
        
        full_response = ""
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_response += content
                yield content
        
        # Update history
        self.conversation_history.append(ChatMessage("user", message))
        self.conversation_history.append(ChatMessage("assistant", full_response))
    
    def clear_history(self) -> None:
        """Clear conversation history"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict]:
        """Get conversation history as list of dicts"""
        return [msg.to_dict() for msg in self.conversation_history]


def create_gpt_client(
    api_key: str = None,
    model: str = "gpt-4o-mini"
) -> GPTClient:
    """Factory function to create a GPT client"""
    return GPTClient(api_key=api_key, model=model)