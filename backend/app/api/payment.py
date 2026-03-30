from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import List, Literal, Optional

from app.core.database import get_db
from app.api.auth import get_current_user
from app.models.user import User
from app.services.payment_service import payment_service

router = APIRouter(prefix="/api/payment", tags=["支付充值"])


# ========== 请求/响应模型 ==========

class RechargeRequest(BaseModel):
    """充值请求"""
    amount: float = Field(..., gt=0, le=100000, description="充值金额")
    payment_method: Literal["alipay", "wechat"] = "alipay"


class RechargeResponse(BaseModel):
    """充值响应"""
    success: bool
    message: str
    order_no: str
    amount: float
    payment_url: Optional[str] = None  # 模拟支付链接


class OrderResponse(BaseModel):
    """订单响应"""
    id: int
    order_no: str
    order_type: str
    amount: float
    status: str
    payment_method: Optional[str]
    description: Optional[str]
    created_at: str
    paid_at: Optional[str]
    
    class Config:
        from_attributes = True


class BalanceLogResponse(BaseModel):
    """余额变动记录响应"""
    id: int
    change_amount: float
    balance_before: float
    balance_after: float
    change_type: str
    description: Optional[str]
    created_at: str
    
    class Config:
        from_attributes = True


class BalanceResponse(BaseModel):
    """余额响应"""
    balance: float
    total_recharge: float
    total_consumption: float


class OrderListResponse(BaseModel):
    """订单列表响应"""
    total: int
    items: List[OrderResponse]


class BalanceLogListResponse(BaseModel):
    """余额变动列表响应"""
    total: int
    items: List[BalanceLogResponse]


# ========== API 接口 ==========

@router.post("/recharge", response_model=RechargeResponse)
def create_recharge_order(
    request: RechargeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建充值订单"""
    try:
        order = payment_service.create_recharge_order(
            db=db,
            user_id=current_user.id,
            amount=request.amount,
            payment_method=request.payment_method
        )
        
        # 模拟支付成功（实际项目中这里应该返回支付链接或二维码）
        success, message, updated_order = payment_service.process_recharge(
            db=db,
            order_no=order.order_no,
            payment_success=True
        )
        
        return {
            "success": success,
            "message": message,
            "order_no": order.order_no,
            "amount": request.amount,
            "payment_url": f"/api/payment/mock-pay/{order.order_no}"  # 模拟支付链接
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"创建订单失败: {str(e)}"
        )


@router.get("/mock-pay/{order_no}")
def mock_pay(order_no: str, db: Session = Depends(get_db)):
    """模拟支付回调（用于测试）"""
    success, message, order = payment_service.process_recharge(
        db=db, order_no=order_no, payment_success=True
    )
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    return {
        "success": success,
        "message": message,
        "order_no": order_no,
        "new_balance": order.balance_after if order else None
    }


@router.get("/balance", response_model=BalanceResponse)
def get_balance(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户余额信息"""
    # 计算总充值和总消费
    from app.models.payment import Order, OrderStatus, OrderType
    
    total_recharge = db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.order_type == OrderType.RECHARGE.value,
        Order.status == OrderStatus.PAID.value
    ).with_entities(func.sum(Order.amount)).scalar() or 0
    
    total_consumption = db.query(Order).filter(
        Order.user_id == current_user.id,
        Order.order_type == OrderType.CONSUMPTION.value,
        Order.status == OrderStatus.PAID.value
    ).with_entities(func.sum(func.abs(Order.amount))).scalar() or 0
    
    return {
        "balance": current_user.balance,
        "total_recharge": total_recharge,
        "total_consumption": total_consumption
    }


@router.get("/orders", response_model=OrderListResponse)
def get_orders(
    order_type: Optional[str] = Query(None, description="订单类型: recharge/consumption/refund"),
    status: Optional[str] = Query(None, description="订单状态: pending/paid/failed/refunded"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户订单列表"""
    skip = (page - 1) * page_size
    orders, total = payment_service.get_user_orders(
        db=db,
        user_id=current_user.id,
        order_type=order_type,
        status=status,
        skip=skip,
        limit=page_size
    )
    
    # 格式化时间
    items = []
    for order in orders:
        items.append({
            "id": order.id,
            "order_no": order.order_no,
            "order_type": order.order_type,
            "amount": order.amount,
            "status": order.status,
            "payment_method": order.payment_method,
            "description": order.description,
            "created_at": order.created_at.isoformat() if order.created_at else None,
            "paid_at": order.paid_at.isoformat() if order.paid_at else None
        })
    
    return {"total": total, "items": items}


@router.get("/balance-logs", response_model=BalanceLogListResponse)
def get_balance_logs(
    change_type: Optional[str] = Query(None, description="变动类型: recharge/consumption/refund/bonus"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取余额变动记录"""
    skip = (page - 1) * page_size
    logs, total = payment_service.get_user_balance_logs(
        db=db,
        user_id=current_user.id,
        change_type=change_type,
        skip=skip,
        limit=page_size
    )
    
    items = []
    for log in logs:
        items.append({
            "id": log.id,
            "change_amount": log.change_amount,
            "balance_before": log.balance_before,
            "balance_after": log.balance_after,
            "change_type": log.change_type,
            "description": log.description,
            "created_at": log.created_at.isoformat() if log.created_at else None
        })
    
    return {"total": total, "items": items}


@router.get("/orders/{order_no}")
def get_order_detail(
    order_no: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取订单详情"""
    order = payment_service.get_order_detail(
        db=db, order_no=order_no, user_id=current_user.id
    )
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")
    
    return {
        "id": order.id,
        "order_no": order.order_no,
        "order_type": order.order_type,
        "amount": order.amount,
        "status": order.status,
        "payment_method": order.payment_method,
        "description": order.description,
        "balance_before": order.balance_before,
        "balance_after": order.balance_after,
        "created_at": order.created_at.isoformat() if order.created_at else None,
        "paid_at": order.paid_at.isoformat() if order.paid_at else None
    }


# 管理员接口：给用户充值（测试用）
class AdminRechargeRequest(BaseModel):
    user_id: int
    amount: float = Field(..., gt=0)

@router.post("/admin/recharge")
def admin_recharge(
    data: AdminRechargeRequest,
    db: Session = Depends(get_db)
):
    """管理员为用户充值（无需认证，用于测试）"""
    from app.models.user import User
    
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 创建充值订单并直接完成
    order = payment_service.create_recharge_order(
        db=db, user_id=data.user_id, amount=data.amount, payment_method="admin"
    )
    success, message, updated_order = payment_service.process_recharge(
        db=db, order_no=order.order_no, payment_success=True
    )
    
    return {
        "success": success,
        "message": f"为用户 {user.username} 充值 ¥{data.amount:.2f} 成功",
        "new_balance": updated_order.balance_after if updated_order else user.balance
    }


# 导入 func
from sqlalchemy import func
