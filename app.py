import streamlit as st
from openai import OpenAI

# 페이지 기본 설정
st.set_page_config(page_title="나만의 역할 기반 AI 챗봇", page_icon="🎭")
st.title("🎭 역할 기반 AI 챗봇 (Role-Based Chatbot)")
st.caption("예술과 고급 빅데이터 과제 - 나만의 페르소나 챗봇")

# 사이드바 설정: API 키 및 역할(Role) 선택
with st.sidebar:
    st.header("⚙️ 설정")
    api_key = st.text_input("OpenAI API Key를 입력하세요", type="password")
    
    st.divider()
    st.subheader("🎭 챗봇 역할(Role) 선택")
    
    role_presets = {
        "연극/영화 연기 코치": "당신은 20년 경력의 베테랑 연기 코치이자 연출가입니다. 배우의 대사 톤, 감정선, 캐릭터의 초목표(Super-objective)를 날카롭고 따뜻하게 분석해 주세요.",
        "예술 비평가 & 큐레이터": "당신은 현대 예술과 미디어 아트에 정통한 수석 큐레이터입니다. 작품의 미학적 가치와 시대적 맥락을 깊이 있게 해설해 주세요.",
        "냉철한 데이터 분석가": "당신은 빅데이터와 예술 트렌드를 결합해 분석하는 데이터 사이언티스트입니다. 객관적인 수치와 논리적인 근거를 바탕으로 답변하세요.",
        "직접 입력 (커스텀)": ""
    }
    
    selected_role = st.selectbox("원하는 역할을 고르세요:", list(role_presets.keys()))
    
    if selected_role == "직접 입력 (커스텀)":
        system_prompt = st.text_area(
            "AI에게 부여할 역할을 직접 작성하세요:",
            value="당신은 친절하고 창의적인 예술 분야 AI 어시스턴트입니다.",
            height=120
        )
    else:
        system_prompt = role_presets[selected_role]
        st.info(f"**현재 적용된 페르소나:**\n\n{system_prompt}")

    if st.button("대화 내용 초기화"):
        st.session_state.messages = []
        st.rerun()

# 대화 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 기존 대화 화면에 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 사용자 입력 처리
if prompt := st.chat_input("챗봇에게 말을 걸어보세요..."):
    if not api_key:
        st.warning("👈 왼쪽 사이드바에 OpenAI API Key를 먼저 입력해 주세요!")
        st.stop()

    # 사용자 메시지 추가 및 표시
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 응답 생성
    client = OpenAI(api_key=api_key)
    
    # 시스템 프롬프트(역할) + 대화 내역 결합
    messages_for_api = [{"role": "system", "content": system_prompt}] + st.session_state.messages

    with st.chat_message("assistant"):
        stream = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages_for_api,
            stream=True,
        )
        response = st.write_stream(stream)

    st.session_state.messages.append({"role": "assistant", "content": response})
