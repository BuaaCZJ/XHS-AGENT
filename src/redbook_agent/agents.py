from __future__ import annotations

from dataclasses import dataclass

from .llm import LLMClient
from .prompts import (
    BOOK_RESEARCH_SYSTEM_PROMPT,
    BOOK_RESEARCH_USER_PROMPT,
    VIRAL_SCRIPT_LOCAL_PROMPT,
    VIRAL_SCRIPT_SYSTEM_PROMPT,
    VIRAL_SCRIPT_USER_PROMPT,
)


@dataclass
class AgentResult:
    research: str
    script: str


class BookResearchAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, book_name: str) -> str:
        prompt = BOOK_RESEARCH_USER_PROMPT.format(book_name=book_name)
        return self.llm.chat(BOOK_RESEARCH_SYSTEM_PROMPT, prompt, temperature=0.35)


class ViralScriptAgent:
    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def run(self, book_name: str, research: str) -> str:
        prompt = VIRAL_SCRIPT_USER_PROMPT.format(
            book_name=book_name,
            research=research,
            local_prompt=VIRAL_SCRIPT_LOCAL_PROMPT,
        )
        return self.llm.chat(VIRAL_SCRIPT_SYSTEM_PROMPT, prompt, temperature=0.8)


class RedBookAgentSystem:
    def __init__(self, llm: LLMClient) -> None:
        self.book_research_agent = BookResearchAgent(llm)
        self.viral_script_agent = ViralScriptAgent(llm)

    def run(self, book_name: str) -> AgentResult:
        research = self.book_research_agent.run(book_name)
        script = self.viral_script_agent.run(book_name, research)
        return AgentResult(research=research, script=script)
