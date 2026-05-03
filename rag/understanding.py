import json
import os
import re

from dotenv import load_dotenv
from langchain_community.chat_models import ChatOpenAI


load_dotenv()


def _parse_json_response(response: str):
    cleaned = response.strip()

    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 3:
            cleaned = "\n".join(lines[1:-1]).strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        direct_error = exc

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and start < end:
        return json.loads(cleaned[start : end + 1])

    if cleaned.startswith("{") and "}" not in cleaned:
        raise ValueError("LLM response was truncated before the JSON object completed.")

    raise direct_error


def _invoke_llm(llm, prompt: str):
    return llm.invoke(prompt).content


def _looks_like_json(text: str) -> bool:
    cleaned = text.lstrip()
    return cleaned.startswith("{") or cleaned.startswith("```")


def validate_steps(data):
    steps = data.get("step_by_step", [])

    if len(steps) < 3:
        raise ValueError("Too few steps")

    step_numbers = [step["step"] for step in steps]
    if step_numbers != list(range(1, len(steps) + 1)):
        raise ValueError("Steps not sequential")

    for step in steps:
        title = step.get("title", "")
        word_count = len(title.split())
        if word_count < 1 or word_count > 3:
            raise ValueError("Step title too long")

    if not data.get("core_insight"):
        raise ValueError("Missing core_insight")

    if not data.get("learning_flow"):
        raise ValueError("Missing learning_flow")

    if not data.get("input_type"):
        raise ValueError("Missing input_type")

    if not data.get("output"):
        raise ValueError("Missing output")

    return data


def _normalize_steps(data):
    steps = data.get("step_by_step", [])
    if not isinstance(steps, list) or not steps:
        return data

    normalized_steps = []
    for index, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            return data
        normalized_step = dict(step)
        normalized_step["step"] = index
        normalized_steps.append(normalized_step)

    normalized_data = dict(data)
    normalized_data["step_by_step"] = normalized_steps
    return normalized_data


def _derive_topic_title(context: str) -> str:
    cleaned = re.sub(r"\s+", " ", context).strip()
    if not cleaned:
        return "Topic Overview"

    lowered = cleaned.lower()
    if "self-attention" in lowered or "self attention" in lowered:
        return "Understanding Self-Attention"
    if "transformer" in lowered:
        return "Understanding Transformers"

    words = re.findall(r"[A-Za-z0-9\-]+", cleaned)
    if not words:
        return "Topic Overview"

    return "Understanding " + " ".join(words[:4]).title()


def _build_fallback_analysis(context: str):
    lowered = context.lower()

    if "self-attention" in lowered or "self attention" in lowered or "query" in lowered and "key" in lowered:
        return {
            "title": "Understanding Self-Attention",
            "overview": "Self-attention links each token with the others. It builds context-aware meaning efficiently.",
            "step_by_step": [
                {"step": 1, "title": "Embeddings", "explanation": "Turn tokens into vectors."},
                {"step": 2, "title": "QKV", "explanation": "Create query, key, value vectors."},
                {"step": 3, "title": "Attention", "explanation": "Compare tokens and assign importance."},
                {"step": 4, "title": "Output", "explanation": "Blend information into richer vectors."},
            ],
            "key_concepts": [
                {"name": "Embeddings", "meaning": "Vector form of tokens.", "importance": "Makes tokens processable."},
                {"name": "QKV", "meaning": "Three vectors for attention.", "importance": "Supports token comparison."},
                {"name": "Attention Weights", "meaning": "Importance scores across tokens.", "importance": "Highlights useful context."},
                {"name": "Context Output", "meaning": "Updated token representations.", "importance": "Carries richer meaning."},
            ],
            "step_mapping": {
                "Embeddings": ["Embeddings"],
                "QKV": ["QKV"],
                "Attention": ["Attention Weights"],
                "Output": ["Context Output"],
            },
            "analogy": "Like rereading nearby words before deciding one word's meaning.",
            "core_insight": "Each token gathers context from others.",
            "learning_flow": "Tokens -> Embeddings -> QKV -> Attention -> Output",
            "input_type": "Token sequence",
            "output": "Context vectors",
            "outcome_line": "Tokens become context-aware representations.",
            "difficulty": "Beginner",
            "usefulness": "High",
            "why_useful": "Powers modern language models.",
            "recommended_next_steps": ["Study multi-head attention", "Build toy example"],
        }

    title = _derive_topic_title(context)
    return {
        "title": title,
        "overview": "This topic follows a clear input-to-output process. The steps show how the final result is produced.",
        "step_by_step": [
            {"step": 1, "title": "Input", "explanation": "Start with the source information."},
            {"step": 2, "title": "Encode", "explanation": "Turn content into usable signals."},
            {"step": 3, "title": "Process", "explanation": "Apply the main transformation step."},
            {"step": 4, "title": "Output", "explanation": "Produce the final useful result."},
        ],
        "key_concepts": [
            {"name": "Input", "meaning": "The starting information.", "importance": "Begins the process."},
            {"name": "Representation", "meaning": "A usable internal form.", "importance": "Supports processing."},
            {"name": "Transformation", "meaning": "The main operation applied.", "importance": "Creates the result."},
            {"name": "Output", "meaning": "The final produced result.", "importance": "Shows the outcome."},
        ],
        "step_mapping": {
            "Input": ["Input"],
            "Encode": ["Representation"],
            "Process": ["Transformation"],
            "Output": ["Output"],
        },
        "analogy": "Like turning ingredients into a finished meal.",
        "core_insight": "The process converts input into useful output.",
        "learning_flow": "Input -> Encoding -> Processing -> Output",
        "input_type": "Source content",
        "output": "Useful result",
        "outcome_line": "Input becomes a meaningful result.",
        "difficulty": "Beginner",
        "usefulness": "High",
        "why_useful": "Helps learners grasp the full pipeline.",
        "recommended_next_steps": ["Review each step", "Try small example"],
    }


def _build_retry_prompt(base_prompt: str) -> str:
    return (
        f"{base_prompt}\n\n"
        "Your last reply was invalid.\n"
        "Reply again and follow these rules strictly:\n"
        "- Output valid JSON only\n"
        "- Return the JSON on a single line with no markdown and no pretty formatting\n"
        "- Return exactly 4 step_by_step items\n"
        "- Return exactly 4 key_concepts items\n"
        "- Include core_insight as one simple sentence\n"
        "- Include learning_flow as one simple, intuitive line using arrows like A -> B -> C\n"
        "- Include input_type\n"
        "- Include output\n"
        "- Include outcome_line\n"
        "- Steps must be numbered 1, 2, 3, 4 in order\n"
        "- Steps must describe the full process from start to end\n"
        "- Keep every step title to 1 to 3 words only\n"
        "- Keep overview to at most 18 words total\n"
        "- Keep each explanation to at most 10 words\n"
        "- Keep each key concept meaning and importance to at most 8 words\n"
        "- Keep analogy to at most 12 words\n"
        "- Keep core_insight to at most 10 words\n"
        "- Keep input_type and output to at most 4 words each\n"
        "- Keep outcome_line to at most 8 words\n"
        "- Keep why_useful to at most 10 words\n"
        "- Keep recommended_next_steps to exactly 2 short items, 4 words max each\n"
        "- Do not include any extra keys\n"
        "- Do not explain your reasoning\n"
        "- Do not discuss the instructions\n"
        "- Start directly with { and end with }\n"
    )


def analyze_content(context: str):
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not set in the environment.")

    llm = ChatOpenAI(
        openai_api_key=api_key,
        openai_api_base="https://openrouter.ai/api/v1",
        model_name="nvidia/nemotron-3-super-120b-a12b:free",
        temperature=0.2,
        max_tokens=900,
        request_timeout=60,
        model_kwargs={"response_format": {"type": "json_object"}},
        default_headers={
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "RAG-App",
        },
    )

    prompt_path = os.path.join(os.path.dirname(__file__), "prompt.txt")
    with open(prompt_path, "r", encoding="utf-8") as f:
        prompt_template = f.read()

    prompt = prompt_template.replace("{context}", context)
    try:
        response = _invoke_llm(llm, prompt)
    except Exception as exc:
        error_message = str(exc)
        if "429" in error_message or "rate-limit" in error_message.lower() or "rate limit" in error_message.lower():
            return {
                "error": "LLM provider is temporarily rate-limited",
                "raw_output": error_message,
            }
        return {
            "error": "LLM request failed",
            "raw_output": error_message,
        }

    try:
        parsed = _parse_json_response(response)
        normalized = _normalize_steps(parsed)
        return validate_steps(normalized)
    except Exception as exc:
        retry_prompt = _build_retry_prompt(prompt)
        try:
            retry_response = _invoke_llm(llm, retry_prompt)
            if not _looks_like_json(retry_response):
                raise ValueError("Retry response was not JSON.")
            parsed_retry = _parse_json_response(retry_response)
            normalized_retry = _normalize_steps(parsed_retry)
            return validate_steps(normalized_retry)
        except Exception as retry_exc:
            fallback = _build_fallback_analysis(context)
            fallback["fallback_used"] = True
            fallback["fallback_reason"] = str(retry_exc)
            return fallback
