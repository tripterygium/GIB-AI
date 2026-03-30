from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.core.database import Base


class Questionnaire(Base):
    """问卷/问答记录模型"""
    __tablename__ = "questionnaires"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    module_type = Column(String(50), nullable=False)  # 模块类型：brand_positioning, idea_validation等
    
    # 问答内容（JSON格式存储）
    answers = Column(JSON, default=dict)
    
    # 状态
    status = Column(String(20), default="in_progress")  # in_progress, completed, abandoned
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联
    user = relationship("User", back_populates="questionnaires")
    solutions = relationship("Solution", back_populates="questionnaire", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Questionnaire {self.id} - {self.module_type}>"


class Solution(Base):
    """AI生成的方案模型"""
    __tablename__ = "solutions"
    
    id = Column(Integer, primary_key=True, index=True)
    questionnaire_id = Column(Integer, ForeignKey("questionnaires.id"), nullable=False)
    
    # 方案类型
    solution_type = Column(String(20), nullable=False)  # conservative, innovative, cost_optimized
    
    # 方案内容
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    summary = Column(Text, nullable=True)  # 方案摘要
    
    # 方案评分/维度
    difficulty_score = Column(Integer, nullable=True)  # 落地难度 1-10
    cost_score = Column(Integer, nullable=True)  # 成本 1-10
    effect_score = Column(Integer, nullable=True)  # 效果 1-10
    cycle_score = Column(Integer, nullable=True)  # 周期 1-10
    
    # 状态
    is_favorite = Column(Boolean, default=False)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联
    questionnaire = relationship("Questionnaire", back_populates="solutions")
    
    def __repr__(self):
        return f"<Solution {self.id} - {self.solution_type}>"
