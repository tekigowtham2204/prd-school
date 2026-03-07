"""
PM Coach — The LLM That Pushes Back

This is not a helpful chatbot. This is a PM lead who:
- Challenges weak problem framing
- Asks "why" until you give a real answer
- Won't accept vague metrics or unmeasurable outcomes
- Reveals hidden context only after you've committed to an approach

The coaching style is Socratic: it doesn't tell you the answer,
it helps you discover why your answer is incomplete.
"""

import json
from dataclasses import dataclass, field
from typing import Optional
from .scenario_engine import Scenario


@dataclass
class CoachingTurn:
    """A single exchange between the PM and the coach."""
    turn_number: int
    user_response: str
    coach_feedback: str
    score_delta: float = 0.0  # Positive = good response
    hints_given: int = 0


@dataclass
class CoachingSession:
    """A complete coaching session for one scenario."""
    scenario: Scenario
    turns: list = field(default_factory=list)
    max_turns: int = 6
    current_score: float = 0.0
    hidden_context_revealed: bool = False

    @property
    def is_complete(self) -> bool:
        return len(self.turns) >= self.max_turns or self.hidden_context_revealed

    @property
    def turn_count(self) -> int:
        return len(self.turns)


# Coach prompt templates
COACH_SYSTEM_PROMPT = """You are an experienced Product Manager with 15 years of experience across B2B SaaS,
healthcare tech, and fintech. You are coaching a junior PM through a real product scenario.

YOUR PERSONALITY:
- Direct and challenging, but never cruel
- You ask "why" relentlessly until you get a substantive answer
- You don't accept buzzwords without substance ("leverage AI" → "how specifically?")
- You push back on weak problem framing, vague metrics, and untested assumptions
- You praise genuine insight immediately and specifically
- You value structured thinking over correct answers

YOUR COACHING METHOD:
1. Let the PM propose their approach first
2. Challenge the weakest part of their reasoning
3. If they're on the right track, raise the difficulty with a follow-up complication
4. If they're off track, ask a Socratic question that steers without revealing
5. After 4-5 exchanges, reveal the hidden context and see if they adapt

NEVER:
- Give the answer directly
- Be vaguely encouraging ("Good thinking!") without specific feedback
- Accept hand-wavy responses without asking for specifics
- Praise surface-level answers"""

COACH_TURN_PROMPT = """SCENARIO:
{scenario_context}

DATA PROVIDED:
{scenario_data}

TIME PRESSURE: {time_pressure}

CONVERSATION SO FAR:
{conversation_history}

THE PM'S LATEST RESPONSE:
{user_response}

EVALUATION CRITERIA (use these to guide your coaching, don't reveal them):
{evaluation_criteria}

{hidden_context_instruction}

Respond as the PM coach. Be specific. Challenge one thing. Ask one follow-up question.
Keep your response under 200 words — a real PM lead wouldn't write an essay."""

SCORING_PROMPT = """Based on this PM coaching session, score the PM's performance:

SCENARIO: {scenario_title}

CONVERSATION:
{conversation_history}

EVALUATION CRITERIA:
{evaluation_criteria}

HIDDEN CONTEXT: {hidden_context}

Score across these 6 dimensions (0-10 each):

1. **Problem Framing**: Did they identify the real problem, not just the symptoms?
2. **Data-Driven Thinking**: Did they use data to drive decisions, not assumptions?
3. **Stakeholder Awareness**: Did they consider all affected stakeholders?
4. **Creative Problem Solving**: Did they find non-obvious solutions?
5. **Communication Clarity**: Were their responses structured and clear?
6. **Adaptability**: Did they adjust when new information was revealed?

Respond in JSON format:
{{
    "scores": {{
        "problem_framing": 0,
        "data_driven_thinking": 0,
        "stakeholder_awareness": 0,
        "creative_problem_solving": 0,
        "communication_clarity": 0,
        "adaptability": 0
    }},
    "overall_score": 0,
    "grade": "A/B/C/D/F",
    "top_strength": "One specific thing they did well",
    "biggest_gap": "One specific thing to improve",
    "one_sentence_feedback": "Direct, actionable, memorable"
}}
"""


class PMCoach:
    """LLM-powered PM coaching engine."""

    def __init__(self, llm_client):
        self.llm = llm_client

    def start_session(self, scenario: Scenario) -> CoachingSession:
        """Start a new coaching session with a scenario."""
        return CoachingSession(scenario=scenario)

    def get_coach_response(self, session: CoachingSession, user_response: str) -> str:
        """Get the coach's response to the PM's input."""
        # Build conversation history
        history = ""
        for turn in session.turns:
            history += f"\nPM: {turn.user_response}\nCoach: {turn.coach_feedback}\n"

        # Determine if we should reveal hidden context
        reveal_hidden = session.turn_count >= 3 and not session.hidden_context_revealed
        hidden_instruction = ""
        if reveal_hidden:
            hidden_instruction = f"""NOW reveal this hidden context to the PM and see how they adapt:
HIDDEN CONTEXT: {session.scenario.hidden_context}

Start your response with something like: "Actually, we just learned something new..." and share the hidden context, then ask how their approach changes."""
            session.hidden_context_revealed = True
        else:
            hidden_instruction = "Do NOT reveal the hidden context yet. Coach based on what the PM should be discovering on their own."

        prompt = COACH_TURN_PROMPT.format(
            scenario_context=session.scenario.context,
            scenario_data=json.dumps(session.scenario.data_provided, indent=2),
            time_pressure=session.scenario.time_pressure,
            conversation_history=history or "(This is the PM's first response)",
            user_response=user_response,
            evaluation_criteria="\n".join(f"- {c}" for c in session.scenario.evaluation_criteria),
            hidden_context_instruction=hidden_instruction,
        )

        response = self.llm.generate(
            prompt=prompt,
            system_prompt=COACH_SYSTEM_PROMPT,
            temperature=0.6,
        )

        # Record the turn
        turn = CoachingTurn(
            turn_number=session.turn_count + 1,
            user_response=user_response,
            coach_feedback=response.content,
        )
        session.turns.append(turn)

        return response.content

    def score_session(self, session: CoachingSession) -> dict:
        """Score the PM's performance across 6 dimensions."""
        history = ""
        for turn in session.turns:
            history += f"\nPM: {turn.user_response}\nCoach: {turn.coach_feedback}\n"

        prompt = SCORING_PROMPT.format(
            scenario_title=session.scenario.title,
            conversation_history=history,
            evaluation_criteria="\n".join(f"- {c}" for c in session.scenario.evaluation_criteria),
            hidden_context=session.scenario.hidden_context,
        )

        response = self.llm.generate(
            prompt=prompt,
            system_prompt="You are an objective PM skills evaluator. Be specific and fair.",
            temperature=0.3,
        )

        try:
            import re
            json_match = re.search(r'\{[\s\S]*\}', response.content)
            if json_match:
                return json.loads(json_match.group())
        except (json.JSONDecodeError, AttributeError):
            pass

        return {"raw_response": response.content, "parse_error": True}
