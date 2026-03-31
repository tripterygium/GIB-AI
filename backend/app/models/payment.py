from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class OrderStatus(str, enum.Enum):
    """订单状态"""
    PENDING = "pending"           # 待支付
    PAID = "paid"                 # 已支付
    FAILED = "failed"             # 支付失败
    REFUNDED = "refunded"         # 已退款
    CANCELLED = "cancelled"       # 已取消


class OrderType(str, enum.Enum):
    """订单类型"""
    RECHARGE = "recharge"         # 充值
    CONSUMPTION = "consumption"   # 消费（模块使用）
    REFUND = "refund"             # 退款


class PaymentMethod(str, enum.Enum):
    """支付方式"""
    ALIPAY = "alipay"             # 支付宝
    WECHAT = "wechat"             # 微信支付
    BALANCE = "balance"           # 余额抵扣


class Order(Base):
    """订单模型"""
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # 订单信息
    order_no = Column(String(64), unique=True, index=True, nullable=False)  # 订单号
    order_type = Column(String(20), nullable=False)  # recharge/consumption/refund
    
    # 金额信息
    amount = Column(Float, nullable=False)           # 订单金额（正数为收入，负数为支出）
    balance_before = Column(Float, default=0)        # 变动前余额
    balance_after = Column(Float, default=0)         # 变动后余额
    
    # 支付信息
    payment_method = Column(String(20), nullable=True)  # alipay/wechat/balance
    status = Column(String(20), default="pending")      # pending/paid/failed/refunded/cancelled
    
    # 关联信息
    module_type = Column(String(50), nullable=True)     # 消费时关联的模块
    questionnaire_id = Column(Integer, ForeignKey("questionnaires.id"), nullable=True)
    
    # 描述信息
    description = Column(Text, nullable=True)           # 订单描述
    remark = Column(Text, nullable=True)                # 备注
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    paid_at = Column(DateTime(timezone=True), nullable=True)  # 支付时间

    # 关联关系
    user = relationship("User", back_populates="orders")
    
    def __repr__(self):
        return f"<Order {self.order_no} - {self.order_type} - {self.status}>"


class BalanceLog(Base):
    """余额变动日志"""
    __tablename__ = "balance_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # 变动信息
    change_amount = Column(Float, nullable=False)      # 变动金额（正数增加，负数减少）
    balance_before = Column(Float, nullable=False)     # 变动前余额
    balance_after = Column(Float, nullable=False)      # 变动后余额
    
    # 关联信息
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=True)
    module_type = Column(String(50), nullable=True)
    questionnaire_id = Column(Integer, ForeignKey("questionnaires.id"), nullable=True)
    
    # 描述
    change_type = Column(String(20), nullable=False)   # recharge/consumption/refund/bonus
    description = Column(Text, nullable=True)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关联关系
    user = relationship("User", back_populates="balance_logs")
    
    def __repr__(self):
        return f"<BalanceLog {self.user_id} - {self.change_type} - {self.change_amount}>"
