from pathlib import Path

from langchain_core.prompts import PromptTemplate


PROMPT_PATH = Path(__file__).with_name("prompt.txt")


def _build_template() -> str:
    template = PROMPT_PATH.read_text(encoding="utf-8")
    template += "\n\nQuestion:\n{question}\n"

    template = template.replace("{context}", "__VECTORVAULT_CONTEXT__")
    template = template.replace("{question}", "__VECTORVAULT_QUESTION__")
    template = template.replace("{", "{{").replace("}", "}}")
    template = template.replace("__VECTORVAULT_CONTEXT__", "{context}")
    template = template.replace("__VECTORVAULT_QUESTION__", "{question}")
    return template


def get_default_prompt():
    return PromptTemplate(
        input_variables=["context", "question"],
        template=_build_template(),
    )
