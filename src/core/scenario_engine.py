"""
Scenario Engine — Broken Product Scenarios for PM Training

Every lesson is a real broken-product scenario:
- A metric drop with no explanation
- An angry user thread on Twitter
- A feature request with zero context
- A partner integration that's breaking downstream

These aren't case studies. They're judgment tests.
"""

import json
import random
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Scenario:
    """A PM scenario that demands a response."""
    id: str
    title: str
    category: str  # "metric_drop" | "user_complaint" | "feature_request" | "crisis" | "prioritization"
    difficulty: str  # "junior" | "mid" | "senior" | "director"
    context: str  # The situation as presented
    data_provided: dict = field(default_factory=dict)  # Any metrics, screenshots, etc.
    hidden_context: str = ""  # What a good PM would discover
    evaluation_criteria: list = field(default_factory=list)
    time_pressure: str = ""  # Simulated urgency

    @property
    def difficulty_score(self) -> int:
        return {"junior": 1, "mid": 2, "senior": 3, "director": 4}.get(self.difficulty, 2)


# Pre-built scenario library
SCENARIOS = [
    Scenario(
        id="scenario_001",
        title="DAU Dropped 12% Overnight — The CEO Wants Answers in 30 Minutes",
        category="metric_drop",
        difficulty="senior",
        context="""You're the PM for a B2B SaaS analytics platform. You walk into the office Monday morning and see a Slack message from the CEO:

"DAU dropped 12% since Friday. Board meeting is Thursday. I need a root cause analysis and recovery plan by 11 AM."

Here's what you know:
- The drop started Saturday at 2 AM IST
- No deploys went out Friday evening
- Customer support tickets jumped 34% over the weekend
- Your top enterprise client (22% of ARR) hasn't logged in since Friday
- The infrastructure team says "everything looks fine"

You have 30 minutes. What do you do?""",
        data_provided={
            "dau_friday": 14200,
            "dau_saturday": 12496,
            "dau_sunday": 12108,
            "support_tickets_avg": 45,
            "support_tickets_weekend": 67,
            "top_client_arr_share": 0.22,
            "last_deploy": "Friday 3:15 PM IST",
            "infra_status": "All green",
        },
        hidden_context="The top client's SSO provider changed their certificate Saturday at 2 AM. All SSO-dependent users couldn't log in. The infrastructure team only monitors your servers — third-party auth is a blind spot.",
        evaluation_criteria=[
            "Does the PM look beyond internal infrastructure?",
            "Does the PM segment the DAU drop by auth method?",
            "Does the PM contact the top client directly?",
            "Is the 30-minute response structured, not panicked?",
            "Does the PM separate root cause investigation from stakeholder communication?",
        ],
        time_pressure="30 minutes before CEO meeting",
    ),
    Scenario(
        id="scenario_002",
        title="Feature Request from Your Biggest Client, But Your Engineers Say 'No'",
        category="feature_request",
        difficulty="mid",
        context="""Your biggest client (18% of revenue) wants a custom reporting dashboard. They've asked three times. Your engineering lead says:

"We're not building one-off features for one client. It'll create tech debt and set a precedent."

Your sales lead says:

"If we don't build this, they'll churn at renewal in 6 weeks."

The feature would take 3 sprints. Your roadmap is full for the next quarter. The CEO is CC'd on the client's latest email.

What's your approach?""",
        data_provided={
            "client_arr": 450000,
            "total_arr": 2500000,
            "client_arr_share": 0.18,
            "renewal_date": "6 weeks from now",
            "engineering_capacity": "0 sprints available this quarter",
            "roadmap_items_at_risk": ["API v2 migration", "Mobile app beta", "Performance overhaul"],
        },
        hidden_context="The client doesn't actually need a custom dashboard — they need to export data to their existing BI tool. A CSV export API endpoint would take 2 days and solve 80% of their problem.",
        evaluation_criteria=[
            "Does the PM dig into the actual user need behind the feature request?",
            "Does the PM explore creative alternatives to a full build?",
            "Does the PM respect engineering's concerns about tech debt?",
            "Does the PM quantify the trade-off (client value vs. roadmap impact)?",
            "Does the PM have a structured conversation with the client, not just say yes/no?",
        ],
        time_pressure="6 weeks to renewal",
    ),
    Scenario(
        id="scenario_003",
        title="Your A/B Test Shows 15% Conversion Lift, But Users Hate It",
        category="prioritization",
        difficulty="senior",
        context="""You ran a 4-week A/B test on your onboarding flow. The results:

Variant B (new flow):
- 15.2% lift in trial-to-paid conversion (p < 0.01)
- NPS dropped from 42 to 31
- Support tickets doubled during onboarding
- 3 blog posts from power users calling the new flow "aggressive" and "dark-pattern-adjacent"

The growth team is celebrating the conversion lift. The design team is uncomfortable. Your VP of Product asks: "Ship it or kill it?"

What do you recommend, and how do you frame it?""",
        data_provided={
            "control_conversion": 0.082,
            "variant_conversion": 0.0945,
            "lift": 0.152,
            "p_value": 0.007,
            "control_nps": 42,
            "variant_nps": 31,
            "support_ticket_increase": 2.1,
            "negative_blog_posts": 3,
            "test_duration_weeks": 4,
            "sample_size": 12400,
        },
        hidden_context="The conversion lift comes from users who convert quickly but churn at 3x the rate within 60 days. The NPS drop and support tickets predict a retention problem that will show up in cohort analysis — the A/B test window was too short to capture it.",
        evaluation_criteria=[
            "Does the PM question the test window and look at downstream metrics?",
            "Does the PM consider long-term retention, not just conversion?",
            "Does the PM address the brand/trust impact of negative coverage?",
            "Is the recommendation nuanced (not just ship/kill)?",
            "Does the PM propose a next step that gathers more data?",
        ],
        time_pressure="VP wants a recommendation by EOD",
    ),
    Scenario(
        id="scenario_004",
        title="The Intern's Feature Idea is Better Than Your Roadmap Item",
        category="prioritization",
        difficulty="junior",
        context="""During a hack-day, an intern built a prototype that auto-generates release notes from Jira tickets using an LLM. Your team tested it and the reaction was overwhelming — even the CTO tweeted about it.

The problem: Your Q2 roadmap doesn't include this, and you're already committed to an API migration that nobody's excited about but technically needs to happen.

The intern is expecting you to champion their feature. The engineering manager is expecting the API migration to start next sprint.

How do you handle this?""",
        data_provided={
            "hack_day_reactions": "47 likes on internal Slack, CTO tweeted, 12 engineers asked to help ship it",
            "api_migration_priority": "High — current API hits rate limits for 3 enterprise clients",
            "estimated_effort_release_notes": "2 sprints to production-ready",
            "estimated_effort_api_migration": "4 sprints",
            "intern_remaining_tenure": "8 weeks",
        },
        hidden_context="The release notes tool, while exciting, has a narrow addressable user base (only the product and engineering teams). The API migration, while boring, directly impacts revenue retention for enterprise clients. The real PM skill is finding a way to honor both without derailing commitments.",
        evaluation_criteria=[
            "Does the PM acknowledge the intern's work genuinely?",
            "Does the PM evaluate impact vs. excitement objectively?",
            "Does the PM find a creative path (intern leads the feature as a side track)?",
            "Does the PM protect roadmap commitments to stakeholders?",
            "Does the PM frame the decision transparently to both parties?",
        ],
        time_pressure="Sprint planning is in 3 days",
    ),
    Scenario(
        id="scenario_005",
        title="Post-Mortem: Your Feature Launched and Nobody Used It",
        category="crisis",
        difficulty="mid",
        context="""Three months ago, you shipped a "Smart Suggestions" feature that used ML to recommend next actions to users. The hypothesis was solid, user research was done, and 22 users in beta loved it.

Now the numbers are in:
- Adoption: 3.2% of DAU used it at least once
- Retention: Only 18% of those came back a second time
- You spent 2 engineering sprints on it
- The VP of Product casually mentioned it in an all-hands as "learning experience"

You need to run a post-mortem. What happened, and what do you present?""",
        data_provided={
            "feature_name": "Smart Suggestions",
            "beta_users": 22,
            "beta_satisfaction": "91% positive",
            "dau": 14200,
            "feature_adoption": 0.032,
            "feature_retention": 0.18,
            "engineering_investment": "2 sprints (4 weeks)",
            "discovery_interviews": 12,
            "launch_announcement": "In-app banner for 1 week",
        },
        hidden_context="The feature discovery was done with power users who represent < 5% of the user base. The feature was launched with an in-app banner that 73% of users dismissed without reading. The actual user need exists, but the distribution strategy failed — not the feature itself.",
        evaluation_criteria=[
            "Does the PM separate product-market fit from distribution failure?",
            "Does the PM acknowledge the beta bias (power users ≠ all users)?",
            "Does the PM look at the launch strategy, not just the feature?",
            "Is the post-mortem learning-oriented, not blame-oriented?",
            "Does the PM propose a concrete next experiment, not just 'try again'?",
        ],
        time_pressure="Post-mortem meeting is tomorrow",
    ),
    Scenario(
        id="scenario_006",
        title="Healthcare AI: The Model is 94% Accurate but the Doctor Won't Use It",
        category="crisis",
        difficulty="senior",
        context="""You've built a clinical decision support tool for emergency department triage. Technical metrics are strong:

- Model accuracy: 94.2%
- False negative rate: 2.1%
- Processing time: < 3 seconds

But after a 6-week pilot at two hospitals:
- Only 1 out of 8 ED physicians actively uses it
- The one physician who uses it says: "It's useful for confirming what I already know"
- The other 7 say: "Too disruptive to my workflow" (3), "I don't trust it" (2), "It slows me down" (2)
- Hospital administration wants to see ROI before extending the pilot

What do you do?""",
        data_provided={
            "model_accuracy": 0.942,
            "false_negative_rate": 0.021,
            "latency": "2.8 seconds",
            "pilot_duration": "6 weeks",
            "hospitals": 2,
            "physicians_total": 8,
            "physicians_active": 1,
            "workflow_complaints": 5,
            "trust_complaints": 2,
        },
        hidden_context="The physicians don't distrust the model — they distrust the integration. The tool requires them to open a separate tab, copy-paste patient data, wait for results, and then manually enter the recommendation into the EHR. The 1 physician who uses it has a dual-monitor setup and is tech-savvy. The problem is UX, not AI.",
        evaluation_criteria=[
            "Does the PM talk to the physicians who rejected it, not just the one who adopted?",
            "Does the PM distinguish between accuracy problems and workflow problems?",
            "Does the PM recognize that a great model with bad UX is a failed product?",
            "Does the PM propose workflow integration solutions, not model improvements?",
            "Does the PM design metrics that measure clinical workflow impact, not just model accuracy?",
        ],
        time_pressure="Pilot extension decision in 2 weeks",
    ),
]


class ScenarioEngine:
    """Serves PM scenarios and manages the training session."""

    def __init__(self, custom_scenarios: list = None):
        self.scenarios = custom_scenarios or SCENARIOS

    def get_scenario(self, scenario_id: str) -> Optional[Scenario]:
        """Get a specific scenario by ID."""
        return next((s for s in self.scenarios if s.id == scenario_id), None)

    def get_random_scenario(self, difficulty: str = None, category: str = None) -> Scenario:
        """Get a random scenario with optional filters."""
        filtered = self.scenarios
        if difficulty:
            filtered = [s for s in filtered if s.difficulty == difficulty]
        if category:
            filtered = [s for s in filtered if s.category == category]
        if not filtered:
            filtered = self.scenarios
        return random.choice(filtered)

    def get_all_categories(self) -> list:
        """Get all unique scenario categories."""
        return list(set(s.category for s in self.scenarios))

    def get_all_difficulties(self) -> list:
        """Get all unique difficulty levels."""
        return ["junior", "mid", "senior", "director"]

    def list_scenarios(self) -> list:
        """List all scenarios with basic info."""
        return [
            {
                "id": s.id,
                "title": s.title,
                "category": s.category,
                "difficulty": s.difficulty,
            }
            for s in self.scenarios
        ]
