import uuid
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.payment import Order, BalanceLog, OrderStatus, OrderType, PaymentMethod


class PaymentService:
    """支付服务 - 处理充值、扣费、订单管理"""
    
    @staticmethod
    def generate_order_no() -> str:
        """生成唯一订单号"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_id = uuid.uuid4().hex[:8].upper()
        return f"ORD{timestamp}{unique_id}"
    
    @classmethod
    def create_recharge_order(cls, db: Session, user_id: int, amount: float, 
                              payment_method: str = "alipay") -> Order:
        """创建充值订单"""
        order = Order(
            order_no=cls.generate_order_no(),
            user_id=user_id,
            order_type=OrderType.RECHARGE.value,
            amount=amount,
            payment_method=payment_method,
            status=OrderStatus.PENDING.value,
            description=f"账户充值 ¥{amount:.2f}"
        )
        db.add(order)
        db.commit()
        db.refresh(order)
        return order
    
    @classmethod
    def process_recharge(cls, db: Session, order_no: str, 
                         payment_success: bool = True) -> Tuple[bool, str, Order]:
        """处理充值（模拟支付回调）"""
        order = db.query(Order).filter(Order.order_no == order_no).first()
        if not order:
            return False, "订单不存在", None
        
        if order.status != OrderStatus.PENDING.value:
            return False, "订单状态不正确", order
        
        user = db.query(User).filter(User.id == order.user_id).first()
        
        if payment_success:
            # 更新订单状态
            order.status = OrderStatus.PAID.value
            order.paid_at = datetime.now()
            order.balance_before = user.balance
            order.balance_after = user.balance + order.amount
            
            # 更新用户余额
            user.balance += order.amount
            
            # 记录余额变动
            balance_log = BalanceLog(
                user_id=user.id,
                change_amount=order.amount,
                balance_before=order.balance_before,
                balance_after=order.balance_after,
                order_id=order.id,
                change_type="recharge",
                description=f"充值 ¥{order.amount:.2f}"
            )
            db.add(balance_log)
            db.commit()
            
            return True, "充值成功", order
        else:
            order.status = OrderStatus.FAILED.value
            db.commit()
            return False, "支付失败", order
    
    @classmethod
    def deduct_for_module(cls, db: Session, user_id: int, module_type: str, 
                          module_cost: int, questionnaire_id: int = None) -> Tuple[bool, str, Order]:
        """模块扣费"""
        user = db.query(User).filter(User.id == user_id).first()
        
        # 检查余额
        if user.balance < module_cost:
            return False, f"余额不足，当前余额 ¥{user.balance:.2f}，需要 ¥{module_cost:.2f}", None
        
        # 创建消费订单
        order = Order(
            order_no=cls.generate_order_no(),
            user_id=user_id,
            order_type=OrderType.CONSUMPTION.value,
            amount=-module_cost,  # 负数表示支出
            payment_method=PaymentMethod.BALANCE.value,
            status=OrderStatus.PAID.value,  # 余额支付直接成功
            module_type=module_type,
            questionnaire_id=questionnaire_id,
            description=f"使用模块 [{module_type}] 扣除 ¥{module_cost:.2f}",
            paid_at=datetime.now(),
            balance_before=user.balance,
            balance_after=user.balance - module_cost
        )
        db.add(order)
        
        # 扣减余额
        user.balance -= module_cost
        
        # 记录余额变动
        balance_log = BalanceLog(
            user_id=user.id,
            change_amount=-module_cost,
            balance_before=order.balance_before,
            balance_after=order.balance_after,
            order_id=order.id,
            module_type=module_type,
            questionnaire_id=questionnaire_id,
            change_type="consumption",
            description=f"模块消费 [{module_type}] -¥{module_cost:.2f}"
        )
        db.add(balance_log)
        db.commit()
        db.refresh(order)
        
        return True, "扣费成功", order
    
    @classmethod
    def get_user_orders(cls, db: Session, user_id: int, 
                        order_type: str = None, 
                        status: str = None,
                        skip: int = 0, 
                        limit: int = 20) -> Tuple[List[Order], int]:
        """获取用户订单列表"""
        query = db.query(Order).filter(Order.user_id == user_id)
        
        if order_type:
            query = query.filter(Order.order_type == order_type)
        if status:
            query = query.filter(Order.status == status)
        
        total = query.count()
        orders = query.order_by(Order.created_at.desc()).offset(skip).limit(limit).all()
        
        return orders, total
    
    @classmethod
    def get_user_balance_logs(cls, db: Session, user_id: int,
                              change_type: str = None,
                              skip: int = 0,
                              limit: int = 20) -> Tuple[List[BalanceLog], int]:
        """获取用户余额变动记录"""
        query = db.query(BalanceLog).filter(BalanceLog.user_id == user_id)
        
        if change_type:
            query = query.filter(BalanceLog.change_type == change_type)
        
        total = query.count()
        logs = query.order_by(BalanceLog.created_at.desc()).offset(skip).limit(limit).all()
        
        return logs, total
    
    @classmethod
    def get_order_detail(cls, db: Session, order_no: str, user_id: int = None) -> Optional[Order]:
        """获取订单详情"""
        query = db.query(Order).filter(Order.order_no == order_no)
        if user_id:
            query = query.filter(Order.user_id == user_id)
        return query.first()
    
    @classmethod
    def refund_order(cls, db: Session, order_no: str, reason: str = None) -> Tuple[bool, str, Order]:
        """订单退款"""
        order = db.query(Order).filter(Order.order_no == order_no).first()
        if not order:
            return False, "订单不存在", None
        
        if order.status != OrderStatus.PAID.value:
            return False, "只有已支付订单可以退款", order
        
        user = db.query(User).filter(User.id == order.user_id).first()
        
        # 更新订单状态
        order.status = OrderStatus.REFUNDED.value
        
        # 退回金额
        refund_amount = abs(order.amount)
        order.balance_before = user.balance
        order.balance_after = user.balance + refund_amount
        user.balance += refund_amount
        
        # 记录余额变动
        balance_log = BalanceLog(
            user_id=user.id,
            change_amount=refund_amount,
            balance_before=order.balance_before,
            balance_after=order.balance_after,
            order_id=order.id,
            change_type="refund",
            description=f"退款 [{order.order_no}] +¥{refund_amount:.2f}"
        )
        db.add(balance_log)
        db.commit()
        
        return True, "退款成功", order


# 创建服务实例
payment_service = PaymentService()
