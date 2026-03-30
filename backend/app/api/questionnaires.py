from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.models.questionnaire import Questionnaire, Solution
from app.services.question_service import question_service
from app.services.ai_service import ai_service
from app.services.payment_service import payment_service

router = APIRouter(prefix="/api/questionnaires", tags=["问卷"])


# 请求/响应模型
class AnswerRequest(BaseModel):
    answers: Dict


class QuestionnaireCreate(BaseModel):
    module_type: str


class QuestionnaireResponse(BaseModel):
    id: int
    module_type: str
    status: str
    answers: Dict
    created_at: datetime
    updated_at: Optional[datetime]


class SolutionResponse(BaseModel):
    id: int
    solution_type: str
    title: str
    content: str
    summary: Optional[str]
    difficulty_score: Optional[int]
    cost_score: Optional[int]
    effect_score: Optional[int]
    cycle_score: Optional[int]
    is_favorite: bool
    created_at: datetime


class SolutionCompareRequest(BaseModel):
    solution_ids: List[int]


# 创建问卷
@router.post("", response_model=QuestionnaireResponse)
def create_questionnaire(
    data: QuestionnaireCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新的问卷记录（自动扣费）"""
    # 验证模块是否存在
    modules = question_service.get_module_list()
    module = next((m for m in modules if m["id"] == data.module_type), None)
    if not module:
        raise HTTPException(status_code=400, detail="无效的模块类型")
    
    # 检查模块是否可用
    if not module.get("is_available", False):
        raise HTTPException(status_code=400, detail="该模块暂未开放")
    
    # 检查余额并扣费
    module_cost = module.get("cost", 0)
    if module_cost > 0:
        success, message, order = payment_service.deduct_for_module(
            db=db,
            user_id=current_user.id,
            module_type=data.module_type,
            module_cost=module_cost
        )
        if not success:
            raise HTTPException(status_code=400, detail=message)
    
    # 创建问卷
    questionnaire = Questionnaire(
        user_id=current_user.id,
        module_type=data.module_type,
        answers={},
        status="in_progress"
    )
    
    db.add(questionnaire)
    db.commit()
    db.refresh(questionnaire)
    
    return questionnaire


# 获取用户的问卷列表（支持筛选和分页）
@router.get("")
def get_questionnaires(
    status: Optional[str] = Query(None, description="状态筛选: in_progress/completed"),
    module_type: Optional[str] = Query(None, description="模块类型筛选"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的所有问卷记录（支持筛选和分页）"""
    query = db.query(Questionnaire).filter(Questionnaire.user_id == current_user.id)
    
    # 应用筛选
    if status:
        query = query.filter(Questionnaire.status == status)
    if module_type:
        query = query.filter(Questionnaire.module_type == module_type)
    
    # 获取总数
    total = query.count()
    
    # 分页
    skip = (page - 1) * page_size
    questionnaires = query.order_by(Questionnaire.created_at.desc()).offset(skip).limit(page_size).all()
    
    # 格式化响应
    items = []
    for q in questionnaires:
        items.append({
            "id": q.id,
            "module_type": q.module_type,
            "status": q.status,
            "answers": q.answers,
            "created_at": q.created_at.isoformat() if q.created_at else None,
            "updated_at": q.updated_at.isoformat() if q.updated_at else None,
            "solutions_count": len(q.solutions) if q.solutions else 0
        })
    
    return {"total": total, "items": items}


# 获取单个问卷详情
@router.get("/{questionnaire_id}", response_model=QuestionnaireResponse)
def get_questionnaire(
    questionnaire_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取指定问卷的详细信息"""
    questionnaire = db.query(Questionnaire).filter(
        Questionnaire.id == questionnaire_id,
        Questionnaire.user_id == current_user.id
    ).first()
    
    if not questionnaire:
        raise HTTPException(status_code=404, detail="问卷不存在")
    
    return questionnaire


# 保存问卷答案
@router.put("/{questionnaire_id}/answers")
def save_answers(
    questionnaire_id: int,
    data: AnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """保存问卷答案"""
    questionnaire = db.query(Questionnaire).filter(
        Questionnaire.id == questionnaire_id,
        Questionnaire.user_id == current_user.id
    ).first()
    
    if not questionnaire:
        raise HTTPException(status_code=404, detail="问卷不存在")
    
    if questionnaire.status == "completed":
        raise HTTPException(status_code=400, detail="已完成的问卷不能修改")
    
    # 验证答案
    is_valid, error_msg = question_service.validate_answers(
        questionnaire.module_type, 
        data.answers
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # 保存答案
    questionnaire.answers = data.answers
    db.commit()
    
    return {"message": "答案保存成功"}


# 提交问卷并生成方案
@router.post("/{questionnaire_id}/submit")
async def submit_questionnaire(
    questionnaire_id: int,
    data: SubmitRequest = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交问卷并生成AI方案"""
    questionnaire = db.query(Questionnaire).filter(
        Questionnaire.id == questionnaire_id,
        Questionnaire.user_id == current_user.id
    ).first()
    
    if not questionnaire:
        raise HTTPException(status_code=404, detail="问卷不存在")
    
    if questionnaire.status == "completed":
        raise HTTPException(status_code=400, detail="问卷已提交")
    
    # 验证答案完整性
    is_valid, error_msg = question_service.validate_answers(
        questionnaire.module_type,
        questionnaire.answers
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    # 获取模型选择
    model = data.model if data else None
    
    # 调用AI生成方案
    try:
        solutions_data = await ai_service.generate_solutions(
            module_type=questionnaire.module_type,
            answers=questionnaire.answers,
            model=model
        )
        
        # 保存方案到数据库
        for sol_data in solutions_data:
            solution = Solution(
                questionnaire_id=questionnaire.id,
                solution_type=sol_data["type"],
                title=sol_data["title"],
                content=sol_data["content"],
                difficulty_score=sol_data.get("difficulty"),
                cost_score=sol_data.get("cost"),
                effect_score=sol_data.get("effect"),
                cycle_score=sol_data.get("cycle")
            )
            db.add(solution)
        
        # 更新问卷状态
        questionnaire.status = "completed"
        db.commit()
        
        return {
            "message": "方案生成成功",
            "questionnaire_id": questionnaire_id,
            "solutions_count": len(solutions_data)
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail=f"方案生成失败: {str(e)}"
        )


# 获取问卷的方案列表
@router.get("/{questionnaire_id}/solutions", response_model=List[SolutionResponse])
def get_solutions(
    questionnaire_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取指定问卷的所有方案"""
    questionnaire = db.query(Questionnaire).filter(
        Questionnaire.id == questionnaire_id,
        Questionnaire.user_id == current_user.id
    ).first()
    
    if not questionnaire:
        raise HTTPException(status_code=404, detail="问卷不存在")
    
    solutions = db.query(Solution).filter(
        Solution.questionnaire_id == questionnaire_id
    ).order_by(Solution.created_at.desc()).all()
    
    return solutions


# 获取单个方案详情
@router.get("/solutions/{solution_id}")
def get_solution(
    solution_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取指定方案的详细信息"""
    solution = db.query(Solution).filter(Solution.id == solution_id).first()
    
    if not solution:
        raise HTTPException(status_code=404, detail="方案不存在")
    
    # 验证权限
    if solution.questionnaire.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该方案")
    
    return {
        "id": solution.id,
        "questionnaire_id": solution.questionnaire_id,
        "solution_type": solution.solution_type,
        "title": solution.title,
        "content": solution.content,
        "summary": solution.summary,
        "difficulty_score": solution.difficulty_score,
        "cost_score": solution.cost_score,
        "effect_score": solution.effect_score,
        "cycle_score": solution.cycle_score,
        "is_favorite": solution.is_favorite,
        "created_at": solution.created_at.isoformat() if solution.created_at else None,
        "module_type": solution.questionnaire.module_type
    }


# 获取用户所有方案列表（支持筛选和分页）
@router.get("/solutions")
def get_all_solutions(
    module_type: Optional[str] = Query(None, description="模块类型筛选"),
    is_favorite: Optional[bool] = Query(None, description="是否只显示收藏"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户所有方案列表（支持筛选和分页）"""
    query = db.query(Solution).join(Questionnaire).filter(
        Questionnaire.user_id == current_user.id
    )
    
    # 应用筛选
    if module_type:
        query = query.filter(Questionnaire.module_type == module_type)
    if is_favorite is not None:
        query = query.filter(Solution.is_favorite == is_favorite)
    
    # 获取总数
    total = query.count()
    
    # 分页
    skip = (page - 1) * page_size
    solutions = query.order_by(Solution.created_at.desc()).offset(skip).limit(page_size).all()
    
    # 格式化响应
    items = []
    for s in solutions:
        items.append({
            "id": s.id,
            "questionnaire_id": s.questionnaire_id,
            "module_type": s.questionnaire.module_type,
            "solution_type": s.solution_type,
            "title": s.title,
            "summary": s.summary,
            "difficulty_score": s.difficulty_score,
            "cost_score": s.cost_score,
            "effect_score": s.effect_score,
            "cycle_score": s.cycle_score,
            "is_favorite": s.is_favorite,
            "created_at": s.created_at.isoformat() if s.created_at else None
        })
    
    return {"total": total, "items": items}


# 收藏/取消收藏方案
@router.put("/solutions/{solution_id}/favorite")
def toggle_favorite(
    solution_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """切换方案的收藏状态"""
    solution = db.query(Solution).filter(Solution.id == solution_id).first()
    
    if not solution:
        raise HTTPException(status_code=404, detail="方案不存在")
    
    if solution.questionnaire.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权操作")
    
    solution.is_favorite = not solution.is_favorite
    db.commit()
    
    return {
        "message": "操作成功",
        "is_favorite": solution.is_favorite
    }
