import os
from typing import Literal

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

load_dotenv()

if not os.getenv("GOOGLE_API_KEY"):
    raise RuntimeError("GOOGLE_API_KEY is not set — add it to .env")

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    thinking_level="low",
    max_retries=1,
)

CATEGORIES = ["question", "request", "scheduling", "newsletter", "spam_or_promo", "other"]


class EmailCategory(BaseModel):
    category: Literal["question", "request", "scheduling", "newsletter", "spam_or_promo", "other"] = Field(
        description="The single best-fit category."
    )
    confidence: float = Field(ge=0, le=1, description="How confident the model is, 0-1.")
    reason: str = Field(description="One short sentence explaining the category choice.")


class DraftReply(BaseModel):
    draft_text: str = Field(description="A complete, ready-to-edit reply, no subject line.")
    tone_notes: str = Field(description="One short sentence on the tone chosen and why.")


class UrgencyFlag(BaseModel):
    is_urgent: bool = Field(description="True if this needs a same-day human response.")
    reason: str = Field(description="One short sentence justifying the flag.")


@tool
async def categorize_email(subject: str, body: str) -> str:
    """Classify an email into one of a fixed set of categories: question, request,
    scheduling, newsletter, spam_or_promo, or other. Call this first on any new
    email — later tools (drafting, urgency) work better once the category is known.
    Returns a JSON string: {category, confidence, reason}."""
    structured_llm = llm.with_structured_output(EmailCategory)
    result: EmailCategory = await structured_llm.ainvoke(
        f"Classify this email.\n\nSubject: {subject}\n\nBody:\n{body}\n\n"
        f"Valid categories: {', '.join(CATEGORIES)}."
    )
    return result.model_dump_json()


@tool
async def draft_reply(subject: str, body: str, category: str, voice_sample: str) -> str:
    """Draft a reply to an email in a specific writing voice, given a short sample of
    how the account owner normally writes. Call this after categorize_email, and skip
    it entirely for categories like newsletter or spam_or_promo that don't need a reply.
    Returns a JSON string: {draft_text, tone_notes}."""
    structured_llm = llm.with_structured_output(DraftReply)
    result: DraftReply = await structured_llm.ainvoke(
        "Write a reply to this email in the voice shown in the sample below. "
        "Keep it as short as the original deserves — don't pad a one-line "
        "question with three paragraphs.\n\n"
        f"Category: {category}\n\nOriginal subject: {subject}\n\nOriginal body:\n{body}\n\n"
        f"Voice sample (how the account owner writes):\n{voice_sample}"
    )
    return result.model_dump_json()


@tool
async def flag_urgent(subject: str, body: str, category: str) -> str:
    """Decide whether an email needs a same-day response — a hard deadline, a time-
    sensitive request, or language suggesting something is blocked on a reply. Call
    this for any email that isn't obviously a newsletter or promo.
    Returns a JSON string: {is_urgent, reason}."""
    structured_llm = llm.with_structured_output(UrgencyFlag)
    result: UrgencyFlag = await structured_llm.ainvoke(
        f"Does this email need a same-day reply? Category: {category}\n\n"
        f"Subject: {subject}\n\nBody:\n{body}"
    )
    return result.model_dump_json()


TOOLS = [categorize_email, draft_reply, flag_urgent]
