from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.services.question_service import question_service

router = APIRouter(prefix="/api/modules", tags=["功能模块"])


# 响应模型
class ModuleResponse(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    cost: int
    is_available: bool


class QuestionResponse(BaseModel):
    id: str
    type: str
    question: str
    placeholder: str | None = None
    options: List[str] | None = None
    required: bool
    tips: str


class ModuleDetailResponse(BaseModel):
    id: str
    name: str
    description: str
    icon: str
    cost: int
    questions: List[QuestionResponse]


# 获取模块列表
@router.get("", response_model=List[ModuleResponse])
def get_modules():
    """获取所有功能模块列表"""
    modules = question_service.get_module_list()
    return modules


# 获取模块详情（包含问题列表）
@router.get("/{module_id}", response_model=ModuleDetailResponse)
def get_module_detail(module_id: str):
    """获取指定模块的详细信息，包括问答列表"""
    modules = question_service.get_module_list()
    module = next((m for m in modules if m["id"] == module_id), None)
    
    if not module:
        raise HTTPException(status_code=404, detail="模块不存在")
    
    questions = question_service.get_module_questions(module_id)
    
    return {
        "id": module["id"],
        "name": module["name"],
        "description": module["description"],
        "icon": module["icon"],
        "cost": module["cost"],
        "questions": questions
    }
