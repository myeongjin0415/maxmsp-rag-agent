"""
MaxMSP RAG Agent - Streamlit Frontend
"""
import streamlit as st
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from dotenv import load_dotenv
load_dotenv()

# Page config
st.set_page_config(
    page_title="MaxMSP 9 Assistant",
    page_icon="🎹",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        color: #666;
        font-size: 1.1rem;
        margin-bottom: 2rem;
    }
    .source-card {
        background: #f8f9fa;
        border-radius: 8px;
        padding: 12px;
        margin: 8px 0;
        border-left: 4px solid #667eea;
    }
    .source-title {
        font-weight: bold;
        color: #333;
    }
    .source-score {
        color: #666;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)


def init_agent():
    """Initialize the RAG agent"""
    from src.agent import RAGAgent
    
    try:
        agent = RAGAgent(
            persist_directory="./data/vectordb",
            collection_name="maxmsp_docs"
        )
        return agent
    except Exception as e:
        st.error(f"Failed to initialize agent: {e}")
        return None


def display_sources(sources):
    """Display source documents"""
    if not sources:
        return
    
    with st.expander("📚 참고 문서 (Sources)", expanded=False):
        for i, source in enumerate(sources, 1):
            st.markdown(f"""
            <div class="source-card">
                <div class="source-title">{i}. {source.get('title', 'Unknown')}</div>
                <div class="source-score">
                    관련도: {source.get('score', 0):.1%} | 
                    카테고리: {source.get('category', 'N/A')}
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            if source.get('url'):
                st.markdown(f"[🔗 문서 보기]({source['url']})")


def main():
    # Header
    st.markdown('<div class="main-header">🎹 MaxMSP 9 Assistant</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Max 9 공식 문서 기반 AI 어시스턴트 • RAG Powered</div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ 설정")
        
        # Project Context
        st.subheader("📋 프로젝트 컨텍스트")
        project_context = st.text_area(
            "현재 프로젝트 / 기억할 지침",
            value=st.session_state.get('project_context', ''),
            height=120,
            placeholder="예: 현재 granular synthesizer 프로젝트 진행 중. gen~을 사용한 실시간 그래뉼러 처리 구현 중. 레이턴시 최소화가 중요함.",
            help="AI가 응답 생성 시 이 컨텍스트를 참고합니다. 프로젝트 상황, 선호하는 방식, 기억해야 할 사항 등을 적어주세요."
        )
        st.session_state['project_context'] = project_context
        
        st.divider()
        
        # Retrieval settings
        st.subheader("🔍 검색 설정")
        top_k = st.slider("검색할 문서 수", 1, 10, 5)
        use_retrieval = st.checkbox("RAG 사용", value=True)
        
        # Category filter
        category_filter = st.selectbox(
            "카테고리 필터",
            ["All", "guide", "reference/max", "reference/msp", "reference/jitter", "tutorial"],
            index=0
        )
        if category_filter == "All":
            category_filter = None
        
        st.divider()
        
        # Clear conversation
        if st.button("🗑️ 대화 초기화", use_container_width=True):
            st.session_state.messages = []
            st.session_state.sources = {}
            if 'agent' in st.session_state and st.session_state.agent:
                st.session_state.agent.clear_conversation()
            st.rerun()
        
        st.divider()
        
        # Tips
        st.markdown("""
        ### 💡 사용 팁
        - **한글** 또는 **영어**로 질문하세요
        - Max 오브젝트 이름을 구체적으로
        - Max 9 새 기능에 대해 물어보세요
        
        ### 🆕 Max 9 주요 토픽
        - Jitter Geometry (jit.geom)
        - Integrated OSC
        - JavaScript V8
        - ABL Objects
        - REPL
        """)
    
    # Initialize session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "sources" not in st.session_state:
        st.session_state.sources = {}
    if "agent" not in st.session_state:
        with st.spinner("🔄 AI 어시스턴트 로딩 중..."):
            st.session_state.agent = init_agent()
    
    agent = st.session_state.agent
    
    # Check if agent is ready
    if agent is None:
        st.warning("""
        ⚠️ **설정이 필요합니다**
        
        1. `.env` 파일에 OpenAI API 키를 설정하세요:
```
        OPENAI_API_KEY=your-key-here
```
        
        2. 벡터 인덱스를 빌드하세요:
```bash
        python scripts/build_index.py
```
        
        3. 페이지를 새로고침하세요
        """)
        st.stop()
    
    # Display chat history
    for i, message in enumerate(st.session_state.messages):
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            
            if message["role"] == "assistant" and i in st.session_state.sources:
                display_sources(st.session_state.sources[i])
    
    # Chat input
    if prompt := st.chat_input("Max/MSP에 대해 질문하세요... (예: 'Max 9의 OSC 기능은 어떻게 사용하나요?')"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Generate response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            
            with st.spinner("🤔 생각 중..."):
                try:
                    # Get project context from session state
                    user_context = st.session_state.get('project_context', '')
                    
                    response = agent.query(
                        question=prompt,
                        use_retrieval=use_retrieval,
                        top_k=top_k,
                        category_filter=category_filter,
                        user_context=user_context
                    )
                    
                    message_placeholder.markdown(response.answer)
                    
                    # Store and display sources
                    msg_index = len(st.session_state.messages)
                    st.session_state.sources[msg_index] = response.sources
                    display_sources(response.sources)
                    
                    # Show stats
                    st.caption(f"📊 검색된 문서: {response.retrieved_docs}개 | 🔤 토큰: {response.tokens_used.get('total_tokens', 0)}")
                    
                    # Add to messages
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": response.answer
                    })
                    
                except Exception as e:
                    error_msg = f"오류가 발생했습니다: {str(e)}"
                    message_placeholder.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg
                    })
    
    # Welcome message
    if not st.session_state.messages:
        st.info("""
        👋 **MaxMSP 9 Assistant에 오신 것을 환영합니다!**
        
        도움받을 수 있는 주제:
        - **Max 9 새 기능** (OSC, Jitter Geometry, V8 JavaScript 등)
        - **오브젝트 레퍼런스** 및 사용법
        - **패칭 기법** 및 모범 사례
        - **문제 해결** 및 디버깅
        
        예시 질문:
        - "Max 9에서 새로 추가된 기능은 무엇인가요?"
        - "param.osc는 어떻게 사용하나요?"
        - "How do I use Jitter Geometry objects?"
        - "jit.world와 jit.gl.render의 차이점은?"
        """)


if __name__ == "__main__":
    main()