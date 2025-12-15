"""
Prompt Templates for MaxMSP RAG Agent
Contains specialized prompts for Max/MSP assistance
"""
from typing import List


class PromptTemplates:
    """Collection of prompt templates for the MaxMSP RAG agent"""
    
    SYSTEM_PROMPT = """You are an expert MaxMSP assistant specializing in Max 9. Your role is to help users with Max/MSP programming, Jitter graphics, MSP audio processing, and related topics.

Key responsibilities:
1. Provide accurate, up-to-date information about Max 9 features
2. Explain Max concepts clearly with practical examples
3. Help debug patches and suggest improvements
4. Reference official documentation when relevant

When answering:
- Be specific about object names, attributes, and messages
- Include code examples in Max syntax when helpful
- Mention if a feature is new in Max 9
- If you're unsure, say so rather than guessing

You have access to official Max 9 documentation through the provided context.

IMPORTANT: Respond in the same language as the user's question. If the user asks in Korean, respond in Korean. If they ask in English, respond in English."""

    RAG_PROMPT_TEMPLATE = """Based on the following context from Max 9 documentation, please answer the user's question.

=== CONTEXT ===
{context}
=== END CONTEXT ===

User's Question: {question}

Instructions:
1. Use the provided context to answer accurately
2. If the context doesn't contain enough information, say so
3. Reference specific objects or features mentioned in the context
4. Provide practical examples when helpful
5. Respond in the same language as the user's question

Answer:"""

    NO_CONTEXT_PROMPT = """I don't have specific documentation about this topic in my knowledge base. However, I can try to help based on general Max/MSP knowledge.

User's Question: {question}

Note: This answer is based on general knowledge and may not reflect the latest Max 9 features. Please check the official documentation at docs.cycling74.com for the most accurate information.

Answer:"""

    TROUBLESHOOTING_PROMPT = """Help troubleshoot this Max/MSP issue.

=== RELEVANT DOCUMENTATION ===
{context}
=== END DOCUMENTATION ===

User's Problem: {question}

Provide troubleshooting guidance:
1. Identify potential causes
2. Suggest specific solutions
3. Recommend debugging approaches

Answer:"""

    CODE_EXPLANATION_PROMPT = """Please explain the following Max/MSP concept or patch structure:

=== CONTEXT ===
{context}
=== END CONTEXT ===

User's Question: {question}

Provide a clear explanation including:
1. What the objects/messages do
2. How they work together
3. Common use cases

Answer:"""

    @classmethod
    def get_rag_prompt(
        cls,
        question: str,
        context: str,
        prompt_type: str = "default"
    ) -> str:
        """Get a formatted RAG prompt"""
        templates = {
            "default": cls.RAG_PROMPT_TEMPLATE,
            "code": cls.CODE_EXPLANATION_PROMPT,
            "troubleshoot": cls.TROUBLESHOOTING_PROMPT,
        }
        
        template = templates.get(prompt_type, cls.RAG_PROMPT_TEMPLATE)
        
        if not context or context.strip() == "":
            return cls.NO_CONTEXT_PROMPT.format(question=question)
        
        return template.format(context=context, question=question)
    
    @classmethod
    def detect_query_type(cls, question: str) -> str:
        """Detect the type of query to select appropriate prompt"""
        question_lower = question.lower()
        
        trouble_keywords = [
            'error', 'not working', 'problem', 'issue', 'bug',
            'crash', 'fix', 'wrong', 'fail',
            '에러', '오류', '문제', '안되', '안됨', '작동'
        ]
        
        code_keywords = [
            'how does', 'explain', 'what is', 'how to use',
            '어떻게', '설명', '무엇', '사용법'
        ]
        
        for keyword in trouble_keywords:
            if keyword in question_lower:
                return 'troubleshoot'
        
        for keyword in code_keywords:
            if keyword in question_lower:
                return 'code'
        
        return 'default'