import logging

from pydantic import BaseModel
from fastapi import APIRouter, HTTPException

from services.workspace_service import accept_workspace, ask_workspace, get_workspace, list_workspaces


router = APIRouter()
logger = logging.getLogger(__name__)


class AcceptWorkspaceRequest(BaseModel):
    draft_id: str


class AskVaultRequest(BaseModel):
    workspace_id: str | None = None
    draft_id: str | None = None
    question: str


@router.post("/accept-workspace")
async def accept_workspace_route(request: AcceptWorkspaceRequest):
    try:
        return accept_workspace(request.draft_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/ask-vault")
async def ask_vault(request: AskVaultRequest):
    question = request.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    if not request.workspace_id and not request.draft_id:
        raise HTTPException(status_code=400, detail="workspace_id or draft_id is required.")

    try:
        return ask_workspace(
            question=question,
            workspace_id=request.workspace_id,
            draft_id=request.draft_id,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("ask-vault failed: %s", exc)
        raise HTTPException(status_code=500, detail="The vault could not answer right now.") from exc


@router.get("/workspace/{workspace_id}")
async def get_workspace_route(workspace_id: str):
    try:
        return get_workspace(workspace_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/workspaces")
async def list_workspaces_route():
    return {"items": list_workspaces()}


@router.post("/query")
async def query_legacy(request: AskVaultRequest):
    return await ask_vault(request)
