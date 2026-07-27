from __future__ import annotations

from dataclasses import dataclass

from .llm import LLMClient
from .prompts import (
    BOOK_RESEARCH_SYSTEM_PROMPT,
    BOOK_RESEARCH_USER_PROMPT,
    CONTENT_PLANNING_SYSTEM_PROMPT,
    CONTENT_PLANNING_USER_PROMPT,
    SCRIPT_DRAFT_SYSTEM_PROMPT,
    SCRIPT_DRAFT_USER_PROMPT,
    TITLE_COVER_SYSTEM_PROMPT,
    TITLE_COVER_USER_PROMPT,
)


@dataclass
class ScriptPipelineInput:
    book_name: str
    pain_points: str
    opening_type: str
    core_ideas: str
    practice_methods: str


@dataclass
class ScriptPipelineResult:
    planning: str
    script: str
    packaging: str


class BookResearchAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, book_name: str) -> str:
        prompt = BOOK_RESEARCH_USER_PROMPT.format(book_name=book_name)
        return self.llm.chat(BOOK_RESEARCH_SYSTEM_PROMPT, prompt, temperature=0.35)


class ContentPlanningAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, script_input: ScriptPipelineInput) -> str:
        prompt = CONTENT_PLANNING_USER_PROMPT.format(
            book_name=script_input.book_name,
            pain_points=script_input.pain_points,
            opening_type=script_input.opening_type,
            core_ideas=script_input.core_ideas,
            practice_methods=script_input.practice_methods,
        )
        return self.llm.chat(CONTENT_PLANNING_SYSTEM_PROMPT, prompt, temperature=0.35)


class ScriptDraftAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, content_plan: str) -> str:
        prompt = SCRIPT_DRAFT_USER_PROMPT.format(content_plan=content_plan)
        return self.llm.chat(SCRIPT_DRAFT_SYSTEM_PROMPT, prompt, temperature=0.75)


class TitleCoverAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, script_input: ScriptPipelineInput, script: str) -> str:
        prompt = TITLE_COVER_USER_PROMPT.format(
            book_name=script_input.book_name,
            pain_points=script_input.pain_points,
            core_ideas=script_input.core_ideas,
            practice_methods=script_input.practice_methods,
            script=script,
        )
        return self.llm.chat(TITLE_COVER_SYSTEM_PROMPT, prompt, temperature=0.8)


class RedBookAgentSystem:
    def __init__(self, llm: LLMClient) -> None:
        self.book_research_agent = BookResearchAgent(llm)
        self.content_planning_agent = ContentPlanningAgent(llm)
        self.script_draft_agent = ScriptDraftAgent(llm)
        self.title_cover_agent = TitleCoverAgent(llm)

    def research_book(self, book_name: str) -> str:
        return self.book_research_agent.run(book_name)

    def generate_script(
        self,
        book_name: str,
        pain_points: str,
        opening_type: str,
        core_ideas: str,
        practice_methods: str,
    ) -> ScriptPipelineResult:
        script_input = ScriptPipelineInput(
            book_name=book_name,
            pain_points=pain_points,
            opening_type=opening_type,
            core_ideas=core_ideas,
            practice_methods=practice_methods,
        )
        planning = self.content_planning_agent.run(script_input)
        script = self.script_draft_agent.run(planning)
        packaging = self.title_cover_agent.run(script_input, script)
        return ScriptPipelineResult(planning=planning, script=script, packaging=packaging)
