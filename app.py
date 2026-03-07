"""
PRD School — Learn PM by Doing, Not Reading

Every lesson is a real broken-product scenario. No tutorials. No theory.
Just judgment under pressure.
"""

import streamlit as st
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.scenario_engine import ScenarioEngine, SCENARIOS
from src.core.coach import PMCoach, CoachingSession
from src.llm.base import BaseLLMClient, LLMResponse


# ============================================================
# Demo Coach (works without API keys)
# ============================================================
class DemoCoach(BaseLLMClient):
    """Demo LLM that provides realistic coaching responses."""

    def __init__(self):
        self.turn_count = 0

    def generate(self, prompt: str, system_prompt: str = "", temperature: float = 0.3) -> LLMResponse:
        self.turn_count += 1

        if "reveal this hidden context" in prompt.lower():
            return LLMResponse(
                content="""Actually, we just learned something critical. [Hidden context revealed in the scenario details above.]

Now — how does this new information change your approach? Specifically:
1. What assumption in your original plan just broke?
2. What's the first thing you'd do differently with this new intel?

Don't give me a generic "I'd re-evaluate" — tell me a concrete next action.""",
                model="demo", confidence=0.9,
            )

        coaching_responses = [
            """Okay, let me push back on something specific. You jumped straight to a solution without framing the problem precisely.

**What's the actual problem?** Not "DAU is down" — that's a symptom. What's the *cause hypothesis* you're testing? And what data would *disprove* your hypothesis?

Before you do anything else: what's the ONE number you'd look at first, and why that number specifically?""",

            """Better. But you're making an assumption I want you to examine.

You said you'd check the infrastructure. But the infra team already said "everything looks fine." So either:
1. They're wrong (their monitoring has blind spots), or
2. The problem isn't infrastructure at all

Which scenario are you betting on? And what would you check in the next 10 minutes to validate that bet?""",

            """Now we're getting somewhere. But here's what I notice you haven't addressed yet:

**Stakeholder communication.** The CEO wants answers in 30 minutes. You don't have root cause yet. What do you tell the CEO at 11 AM? 

A great PM separates the investigation from the communication. What's your update structure when you don't have the answer yet?""",

            """Good instinct on that one. Let me grade your approach so far:

✅ You identified the right data to look at first
✅ You separated diagnosis from communication
⚠️ You haven't considered the downstream impact on the enterprise client
⚠️ Your communication plan is reactive, not proactive

The enterprise client is 22% of ARR. Have you called them? Why or why not?""",
        ]

        idx = min(self.turn_count - 1, len(coaching_responses) - 1)
        return LLMResponse(content=coaching_responses[idx], model="demo", confidence=0.85)

    def is_available(self) -> bool:
        return True


# ============================================================
# LLM Client Factory (reuse pattern from carenote-ai)
# ============================================================
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class OpenAIClientWrapper(BaseLLMClient):
    def __init__(self, api_key, model):
        from openai import OpenAI
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate(self, prompt, system_prompt="", temperature=0.3):
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        try:
            response = self.client.chat.completions.create(model=self.model, messages=messages, temperature=temperature)
            return LLMResponse(content=response.choices[0].message.content, model=self.model)
        except Exception as e:
            return LLMResponse(content=f"[ERROR] {e}", model=self.model, confidence=0.0)

    def is_available(self):
        return True


def get_llm_client():
    from dotenv import load_dotenv
    load_dotenv()
    backend = os.getenv("LLM_BACKEND", "demo")
    if backend == "openai" and os.getenv("OPENAI_API_KEY"):
        return OpenAIClientWrapper(os.getenv("OPENAI_API_KEY"), os.getenv("OPENAI_MODEL", "gpt-4"))
    return DemoCoach()


# ============================================================
# Streamlit App
# ============================================================
def main():
    st.set_page_config(
        page_title="PRD School",
        page_icon="🎓",
        layout="wide",
    )

    st.markdown("""
    <style>
        .main-header {
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, #f97316 0%, #dc2626 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        .scenario-card {
            background: #1e293b;
            color: #f1f5f9;
            padding: 1.5rem;
            border-radius: 12px;
            margin: 1rem 0;
            border-left: 4px solid #f97316;
        }
        .coach-msg {
            background: linear-gradient(135deg, #1e1b4b, #312e81);
            color: #e0e7ff;
            padding: 1.5rem;
            border-radius: 12px;
            margin: 0.5rem 0;
            border-left: 4px solid #818cf8;
        }
        .pm-msg {
            background: #f8fafc;
            padding: 1.5rem;
            border-radius: 12px;
            margin: 0.5rem 0;
            border-left: 4px solid #10b981;
        }
        .score-section {
            background: linear-gradient(135deg, #f0fdf4, #dcfce7);
            padding: 1.5rem;
            border-radius: 12px;
            border: 1px solid #86efac;
        }
        .data-badge {
            background: #1e293b;
            color: #94a3b8;
            padding: 0.5rem 1rem;
            border-radius: 8px;
            font-family: monospace;
            font-size: 0.85rem;
        }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<h1 class="main-header">🎓 PRD School</h1>', unsafe_allow_html=True)
    st.markdown("**Learn PM by doing, not reading.** Every lesson is a real broken-product scenario. No tutorials. No theory. Just judgment under pressure.")

    # Initialize
    engine = ScenarioEngine()
    llm_client = get_llm_client()
    coach = PMCoach(llm_client)

    # Sidebar
    with st.sidebar:
        st.markdown("### 🎯 Select Scenario")
        difficulty = st.selectbox("Difficulty", ["Any"] + engine.get_all_difficulties())
        category = st.selectbox("Category", ["Any"] + engine.get_all_categories())

        st.divider()
        st.markdown("### 📚 Scenario Library")
        for s in engine.list_scenarios():
            emoji = {"metric_drop": "📉", "feature_request": "💡", "prioritization": "⚖️", "crisis": "🔥"}.get(s["category"], "📋")
            diff_badge = {"junior": "🟢", "mid": "🟡", "senior": "🟠", "director": "🔴"}.get(s["difficulty"], "⚪")
            st.markdown(f"{diff_badge} {emoji} **{s['title'][:45]}...**")

        st.divider()
        st.markdown("### 🧠 About")
        st.markdown("""
        **Built by [Gowtham Bhaskar Teki](https://github.com/tekigowtham2204)**

        _Because PM is a craft learned through reps, not lectures._
        """)

    # Main area
    tab1, tab2 = st.tabs(["🎮 Training Session", "📊 Scoreboard"])

    with tab1:
        if st.button("🎲 Start New Scenario", type="primary"):
            diff = None if difficulty == "Any" else difficulty
            cat = None if category == "Any" else category
            scenario = engine.get_random_scenario(difficulty=diff, category=cat)
            st.session_state["current_scenario"] = scenario
            st.session_state["session"] = coach.start_session(scenario)
            st.session_state["messages"] = []
            if isinstance(llm_client, DemoCoach):
                llm_client.turn_count = 0

        if "current_scenario" in st.session_state:
            scenario = st.session_state["current_scenario"]
            session = st.session_state["session"]

            # Scenario brief
            st.markdown(f"### 📋 {scenario.title}")
            diff_color = {"junior": "green", "mid": "orange", "senior": "red", "director": "darkred"}.get(scenario.difficulty, "gray")
            st.markdown(f"**Difficulty:** :{diff_color}[{scenario.difficulty.upper()}] | **Category:** {scenario.category.replace('_', ' ').title()} | **Time Pressure:** {scenario.time_pressure}")

            st.markdown(f'<div class="scenario-card">{scenario.context}</div>', unsafe_allow_html=True)

            # Show data
            if scenario.data_provided:
                with st.expander("📊 Data Provided"):
                    for key, val in scenario.data_provided.items():
                        st.markdown(f"**{key.replace('_', ' ').title()}:** `{val}`")

            # Conversation history
            for msg in st.session_state.get("messages", []):
                if msg["role"] == "pm":
                    st.markdown(f'<div class="pm-msg">🧑‍💼 <strong>You:</strong> {msg["content"]}</div>', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="coach-msg">🎯 <strong>PM Coach:</strong> {msg["content"]}</div>', unsafe_allow_html=True)

            # Input
            if not session.is_complete:
                user_input = st.text_area(
                    f"Your response (Turn {session.turn_count + 1}/{session.max_turns}):",
                    placeholder="What's your approach? Be specific — the coach will challenge vague answers...",
                    height=150,
                    key=f"input_{session.turn_count}",
                )

                if st.button("📤 Submit Response"):
                    if user_input:
                        st.session_state["messages"].append({"role": "pm", "content": user_input})
                        coach_response = coach.get_coach_response(session, user_input)
                        st.session_state["messages"].append({"role": "coach", "content": coach_response})
                        st.rerun()
            else:
                st.success("✅ Session complete! Click 'Score My Performance' to see your results.")
                if st.button("📊 Score My Performance"):
                    with st.spinner("Evaluating your PM performance..."):
                        scores = coach.score_session(session)
                        st.session_state["scores"] = scores

                if "scores" in st.session_state:
                    scores = st.session_state["scores"]
                    if "parse_error" not in scores:
                        st.markdown(f'<div class="score-section">', unsafe_allow_html=True)
                        st.markdown(f"### 🏆 Grade: {scores.get('grade', 'N/A')} ({scores.get('overall_score', 0)}/10)")
                        st.markdown(f"**💪 Top Strength:** {scores.get('top_strength', 'N/A')}")
                        st.markdown(f"**🎯 Biggest Gap:** {scores.get('biggest_gap', 'N/A')}")
                        st.markdown(f"**💬 Feedback:** {scores.get('one_sentence_feedback', 'N/A')}")
                        st.markdown("</div>", unsafe_allow_html=True)

                        if "scores" in scores:
                            st.markdown("#### Dimension Scores")
                            for dim, score in scores["scores"].items():
                                st.progress(score / 10, text=f"{dim.replace('_', ' ').title()}: {score}/10")
                    else:
                        st.info("Demo mode scoring — connect an LLM backend for detailed AI-powered evaluation.")

    with tab2:
        st.markdown("### 📊 Performance Dashboard")
        st.info("Complete scenarios to build your scoreboard. Each session is scored across 6 PM dimensions.")
        st.markdown("""
        | Dimension | What It Measures |
        |-----------|-----------------|
        | Problem Framing | Do you find the real problem, not just symptoms? |
        | Data-Driven Thinking | Do you use data to validate, not just assume? |
        | Stakeholder Awareness | Do you consider all affected parties? |
        | Creative Problem Solving | Can you find non-obvious solutions? |
        | Communication Clarity | Are your responses structured and clear? |
        | Adaptability | Can you pivot when new information arrives? |
        """)


if __name__ == "__main__":
    main()
