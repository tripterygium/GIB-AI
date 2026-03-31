from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import HTMLResponse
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


class SubmitRequest(BaseModel):
    model: Optional[str] = None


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


# =====================
# 静态路由（必须在动态路由之前）
# =====================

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
    
    if module_type:
        query = query.filter(Questionnaire.module_type == module_type)
    if is_favorite is not None:
        query = query.filter(Solution.is_favorite == is_favorite)
    
    total = query.count()
    skip = (page - 1) * page_size
    solutions = query.order_by(Solution.created_at.desc()).offset(skip).limit(page_size).all()
    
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
    
    return {"total": total, "page": page, "page_size": page_size, "items": items}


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


# 导出方案为 HTML（供前端打印为 PDF）
@router.get("/solutions/{solution_id}/export", response_class=HTMLResponse)
def export_solution(
    solution_id: int,
    token: Optional[str] = Query(None, description="访问令牌（URL参数传递）"),
    db: Session = Depends(get_db)
):
    """导出方案为格式化的 HTML 页面（可打印为 PDF）"""
    # 支持 URL query 传递 token
    from app.api.auth import verify_token
    current_user = verify_token(token=token, db=db)
    if not current_user:
        return HTMLResponse("<html><body><h2>无权访问，请重新登录</h2></body></html>", status_code=401)
    solution = db.query(Solution).filter(Solution.id == solution_id).first()

    if not solution:
        raise HTTPException(status_code=404, detail="方案不存在")

    if solution.questionnaire.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权访问该方案")

    MODULE_NAMES = {
        "idea_validation": "Idea验证",
        "brand_positioning": "品牌定位",
        "product_planning": "产品规划",
        "pricing_strategy": "定价策略",
        "value_chain": "价值链规划",
        "channel_layout": "渠道布局",
        "marketing_plan": "营销策划",
        "content_marketing": "内容营销",
        "launch_plan": "上市落地",
        "operation_iteration": "运营迭代",
    }
    TYPE_NAMES = {
        "conservative": "保守型",
        "innovative": "创新型",
        "cost_optimized": "成本优化型",
    }
    module_name = MODULE_NAMES.get(solution.questionnaire.module_type, solution.questionnaire.module_type)
    type_name = TYPE_NAMES.get(solution.solution_type, solution.solution_type)
    created_at = solution.created_at.strftime("%Y年%m月%d日") if solution.created_at else ""

    # 处理 Markdown 内容，简单转换为 HTML
    import re
    content = solution.content or ""
    # 转义 HTML 特殊字符（保留换行处理）
    content_html = content
    # 标题
    content_html = re.sub(r'^### (.+)$', r'<h3>\1</h3>', content_html, flags=re.MULTILINE)
    content_html = re.sub(r'^## (.+)$', r'<h2>\1</h2>', content_html, flags=re.MULTILINE)
    content_html = re.sub(r'^# (.+)$', r'<h1>\1</h1>', content_html, flags=re.MULTILINE)
    # 加粗
    content_html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', content_html)
    # 列表
    content_html = re.sub(r'^- (.+)$', r'<li>\1</li>', content_html, flags=re.MULTILINE)
    content_html = re.sub(r'(<li>.*</li>\n?)+', lambda m: f'<ul>{m.group()}</ul>', content_html)
    # 段落
    content_html = re.sub(r'\n\n+', '</p><p>', content_html)
    content_html = f'<p>{content_html}</p>'

    scores_html = ""
    if solution.difficulty_score:
        scores = [
            ("落地难度", solution.difficulty_score),
            ("成本投入", solution.cost_score),
            ("预期效果", solution.effect_score),
            ("落地周期", solution.cycle_score),
        ]
        scores_items = "".join([
            f'<div class="score-item"><span class="score-label">{label}</span><span class="score-value">{val}/10</span></div>'
            for label, val in scores if val
        ])
        scores_html = f'<div class="scores">{scores_items}</div>'

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{solution.title} - 匠心妙想</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family: "PingFang SC", "Microsoft YaHei", sans-serif; font-size: 14px; line-height: 1.8; color: #333; background: #fff; padding: 40px; max-width: 800px; margin: 0 auto; }}
    .header {{ border-bottom: 3px solid #00a89e; padding-bottom: 24px; margin-bottom: 32px; }}
    .brand {{ font-size: 13px; color: #00a89e; font-weight: 600; margin-bottom: 16px; letter-spacing: 1px; }}
    .tags {{ display: flex; gap: 8px; margin-bottom: 12px; }}
    .tag {{ padding: 4px 12px; border-radius: 4px; font-size: 12px; font-weight: 500; }}
    .tag-module {{ background: #e8f5f4; color: #00a89e; }}
    .tag-type {{ background: #fff3e0; color: #e6a23c; }}
    h1.title {{ font-size: 24px; color: #1a1a1a; font-weight: 700; margin-bottom: 8px; }}
    .meta {{ font-size: 12px; color: #999; }}
    .summary {{ background: #f8fffe; border-left: 4px solid #00a89e; padding: 16px 20px; margin: 24px 0; border-radius: 0 8px 8px 0; color: #555; font-size: 14px; }}
    .scores {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; background: #f9f9f9; border-radius: 8px; padding: 20px; margin: 24px 0; }}
    .score-item {{ text-align: center; }}
    .score-label {{ display: block; font-size: 12px; color: #888; margin-bottom: 4px; }}
    .score-value {{ font-size: 20px; font-weight: 700; color: #00a89e; }}
    .content {{ margin-top: 24px; }}
    .content h1 {{ font-size: 20px; color: #1a1a1a; margin: 24px 0 12px; padding-bottom: 8px; border-bottom: 1px solid #e4e7ed; }}
    .content h2 {{ font-size: 18px; color: #303133; margin: 20px 0 10px; }}
    .content h3 {{ font-size: 16px; color: #303133; margin: 16px 0 8px; }}
    .content p {{ margin: 8px 0; color: #555; }}
    .content ul {{ padding-left: 20px; margin: 8px 0; }}
    .content li {{ margin: 4px 0; color: #555; }}
    .content strong {{ color: #333; }}
    .footer {{ margin-top: 48px; padding-top: 24px; border-top: 1px solid #e4e7ed; display: flex; justify-content: space-between; align-items: center; }}
    .footer-brand {{ color: #00a89e; font-weight: 600; font-size: 13px; }}
    .footer-date {{ font-size: 12px; color: #999; }}
    @media print {{
      body {{ padding: 20px; }}
      @page {{ margin: 20mm; }}
    }}
  </style>
</head>
<body>
  <div class="header">
    <div class="brand">匠心妙想 · 品牌AI营销智能工具</div>
    <div class="tags">
      <span class="tag tag-module">{module_name}</span>
      <span class="tag tag-type">{type_name}</span>
    </div>
    <h1 class="title">{solution.title}</h1>
    <div class="meta">生成日期：{created_at}</div>
  </div>
  {'<div class="summary">' + solution.summary + '</div>' if solution.summary else ''}
  {scores_html}
  <div class="content">
    {content_html}
  </div>
  <div class="footer">
    <span class="footer-brand">匠心妙想 · AI营销方案</span>
    <span class="footer-date">生成于 {created_at}</span>
  </div>
  <script>
    // 自动触发打印对话框（可选）
    // window.onload = () => window.print()
  </script>
</body>
</html>"""

    return HTMLResponse(content=html, status_code=200)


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
    
    return {"message": "操作成功", "is_favorite": solution.is_favorite}


# =====================
# 问卷 CRUD 路由
# =====================

# 创建问卷
@router.post("", response_model=QuestionnaireResponse)
def create_questionnaire(
    data: QuestionnaireCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新的问卷记录（自动扣费）"""
    modules = question_service.get_module_list()
    module = next((m for m in modules if m["id"] == data.module_type), None)
    if not module:
        raise HTTPException(status_code=400, detail="无效的模块类型")
    
    if not module.get("is_available", False):
        raise HTTPException(status_code=400, detail="该模块暂未开放")
    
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
    
    if status:
        query = query.filter(Questionnaire.status == status)
    if module_type:
        query = query.filter(Questionnaire.module_type == module_type)
    
    total = query.count()
    skip = (page - 1) * page_size
    questionnaires = query.order_by(Questionnaire.created_at.desc()).offset(skip).limit(page_size).all()
    
    items = []
    for q in questionnaires:
        items.append({
            "id": q.id,
            "module_type": q.module_type,
            "status": q.status,
            "answers": q.answers,
            "created_at": q.created_at.isoformat() if q.created_at else None,
            "updated_at": q.updated_at.isoformat() if q.updated_at else None,
            "solutions_count": db.query(Solution).filter(Solution.questionnaire_id == q.id).count()
        })
    
    return {"total": total, "page": page, "page_size": page_size, "questionnaires": items}


# =====================
# 动态路由（必须在静态路由之后）
# =====================

# 删除问卷
@router.delete("/{questionnaire_id}")
def delete_questionnaire(
    questionnaire_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除问卷及其所有方案"""
    questionnaire = db.query(Questionnaire).filter(
        Questionnaire.id == questionnaire_id,
        Questionnaire.user_id == current_user.id
    ).first()

    if not questionnaire:
        raise HTTPException(status_code=404, detail="问卷不存在")

    # 级联删除关联的方案
    db.query(Solution).filter(Solution.questionnaire_id == questionnaire_id).delete()
    db.delete(questionnaire)
    db.commit()

    return {"message": "删除成功"}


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
    
    is_valid, error_msg = question_service.validate_answers(
        questionnaire.module_type,
        data.answers
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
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
    
    is_valid, error_msg = question_service.validate_answers(
        questionnaire.module_type,
        questionnaire.answers
    )
    
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)
    
    model = data.model if data else None
    
    try:
        solutions_data = await ai_service.generate_solutions(
            module_type=questionnaire.module_type,
            answers=questionnaire.answers,
            model=model
        )
        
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
        
        questionnaire.status = "completed"
        db.commit()
        
        return {
            "message": "方案生成成功",
            "questionnaire_id": questionnaire_id,
            "solutions_count": len(solutions_data)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"方案生成失败: {str(e)}")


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
