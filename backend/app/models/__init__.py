from sqlalchemy.orm import relationship
from app.models.user import User
from app.models.questionnaire import Questionnaire, Solution
from app.models.payment import Order, BalanceLog

# 添加反向关联
User.questionnaires = relationship("Questionnaire", back_populates="user")
User.orders = relationship("Order", back_populates="user")
User.balance_logs = relationship("BalanceLog", back_populates="user")
