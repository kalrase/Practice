"""ExamService - 试卷管理服务

提供试卷 CRUD、试卷题目管理、随机抽题、试卷状态管理等功能。
"""

import random
from typing import List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models import Exam, ExamQuestion, Question


class ExamService:
    """试卷管理服务"""

    # ==================================================================
    # 试卷 CRUD
    # ==================================================================
    @staticmethod
    def create_exam(db: Session, title: str, duration: int, description: Optional[str] = None,
                    need_login: bool = False, is_active: bool = True) -> Exam:
        """创建试卷

        Args:
            db: 数据库会话
            title: 试卷标题
            duration: 考试时长（分钟）
            description: 试卷描述
            need_login: 是否需要登录
            is_active: 是否启用

        Returns:
            创建成功的 Exam 对象
        """
        exam = Exam(
            title=title,
            description=description,
            duration=duration,
            need_login=need_login,
            is_active=is_active,
        )
        db.add(exam)
        db.commit()
        db.refresh(exam)
        return exam

    @staticmethod
    def get_exam_by_id(db: Session, exam_id: int, load_questions: bool = False) -> Optional[Exam]:
        """通过 ID 获取试卷

        Args:
            db: 数据库会话
            exam_id: 试卷 ID
            load_questions: 是否同时加载关联的题目

        Returns:
            Exam 对象，不存在时返回 None
        """
        query = db.query(Exam)
        if load_questions:
            query = query.options(joinedload(Exam.questions))
        return query.filter(Exam.id == exam_id).first()

    @staticmethod
    def list_exams(db: Session, page: int = 1, page_size: int = 20,
                   keyword: Optional[str] = None, is_active: Optional[bool] = None) -> Tuple[int, List[Exam]]:
        """分页查询试卷列表

        Args:
            db: 数据库会话
            page: 页码（从1开始）
            page_size: 每页数量
            keyword: 关键词搜索（匹配标题）
            is_active: 是否启用筛选

        Returns:
            (total, items) 元组
        """
        query = db.query(Exam)
        if keyword:
            query = query.filter(Exam.title.contains(keyword))
        if is_active is not None:
            query = query.filter(Exam.is_active == is_active)

        total = query.count()
        items = query.order_by(Exam.id.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return total, items

    @staticmethod
    def update_exam(db: Session, exam_id: int, **kwargs) -> Exam:
        """更新试卷

        Args:
            db: 数据库会话
            exam_id: 试卷 ID
            **kwargs: 需要更新的字段 (title, description, duration, need_login, is_active)

        Returns:
            更新后的 Exam 对象

        Raises:
            ValueError: 试卷不存在
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        for field, value in kwargs.items():
            if value is not None and hasattr(exam, field):
                setattr(exam, field, value)

        db.commit()
        db.refresh(exam)
        return exam

    @staticmethod
    def delete_exam(db: Session, exam_id: int) -> bool:
        """删除试卷（级联删除关联的 exam_questions）

        Raises:
            ValueError: 试卷不存在
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        db.delete(exam)
        db.commit()
        return True

    # ==================================================================
    # 试卷题目管理
    # ==================================================================
    @staticmethod
    def add_questions_to_exam(db: Session, exam_id: int, question_ids: List[int]) -> int:
        """批量添加题目到试卷

        Args:
            db: 数据库会话
            exam_id: 试卷 ID
            question_ids: 题目 ID 列表

        Returns:
            成功添加的题目数量

        Raises:
            ValueError: 试卷不存在
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        added = 0
        for qid in question_ids:
            # 检查题目是否存在
            question = db.query(Question).filter(Question.id == qid).first()
            if not question:
                continue

            # 检查是否已关联
            exists = db.query(ExamQuestion).filter(
                ExamQuestion.exam_id == exam_id, ExamQuestion.question_id == qid
            ).first()
            if exists:
                continue

            db.add(ExamQuestion(exam_id=exam_id, question_id=qid))
            added += 1

        # 更新试卷题目数量
        exam.question_count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count() + added
        db.commit()
        return added

    @staticmethod
    def remove_question_from_exam(db: Session, exam_id: int, question_id: int) -> bool:
        """从试卷中移除题目

        Raises:
            ValueError: 该题目不在试卷中
        """
        eq = db.query(ExamQuestion).filter(
            ExamQuestion.exam_id == exam_id, ExamQuestion.question_id == question_id
        ).first()
        if not eq:
            raise ValueError("该题目不在试卷中")

        db.delete(eq)

        # 更新试卷题目数量
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if exam:
            exam.question_count = max(0, exam.question_count - 1)

        db.commit()
        return True

    @staticmethod
    def get_exam_questions(db: Session, exam_id: int) -> List[Question]:
        """获取试卷中的所有题目"""
        return (
            db.query(Question)
            .join(ExamQuestion, ExamQuestion.question_id == Question.id)
            .filter(ExamQuestion.exam_id == exam_id)
            .all()
        )

    @staticmethod
    def get_exam_question_ids(db: Session, exam_id: int) -> List[int]:
        """获取试卷中的所有题目 ID"""
        results = (
            db.query(ExamQuestion.question_id)
            .filter(ExamQuestion.exam_id == exam_id)
            .all()
        )
        return [r[0] for r in results]

    # ==================================================================
    # 随机抽题
    # ==================================================================
    @staticmethod
    def get_random_questions(db: Session, exam_id: int, count: int) -> List[Question]:
        """从试卷题库中随机抽取指定数量的题目

        如果试卷中的题目数量少于请求的数量，则返回所有题目。

        Args:
            db: 数据库会话
            exam_id: 试卷 ID
            count: 需要抽取的题目数量

        Returns:
            随机选取的 Question 列表
        """
        all_questions = ExamService.get_exam_questions(db, exam_id)
        if not all_questions:
            return []

        if count >= len(all_questions):
            return all_questions

        return random.sample(all_questions, count)

    # ==================================================================
    # 试卷状态管理
    # ==================================================================
    @staticmethod
    def activate_exam(db: Session, exam_id: int) -> Exam:
        """启用试卷

        Raises:
            ValueError: 试卷不存在或试卷中没有题目
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        question_count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count()
        if question_count == 0:
            raise ValueError("试卷中没有题目，无法启用")

        exam.is_active = True
        exam.question_count = question_count
        db.commit()
        db.refresh(exam)
        return exam

    @staticmethod
    def deactivate_exam(db: Session, exam_id: int) -> Exam:
        """停用试卷

        Raises:
            ValueError: 试卷不存在
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        exam.is_active = False
        db.commit()
        db.refresh(exam)
        return exam

    @staticmethod
    def toggle_exam_status(db: Session, exam_id: int) -> Exam:
        """切换试卷启用/停用状态

        Raises:
            ValueError: 试卷不存在
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        if exam.is_active:
            exam.is_active = False
        else:
            # 启用前检查是否有题目
            question_count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count()
            if question_count == 0:
                raise ValueError("试卷中没有题目，无法启用")
            exam.question_count = question_count
            exam.is_active = True

        db.commit()
        db.refresh(exam)
        return exam

    @staticmethod
    def refresh_question_count(db: Session, exam_id: int) -> int:
        """重新计算并更新试卷的题目数量

        Returns:
            更新后的题目数量
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        count = db.query(ExamQuestion).filter(ExamQuestion.exam_id == exam_id).count()
        exam.question_count = count
        db.commit()
        return count
