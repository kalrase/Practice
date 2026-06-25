"""AnswerService - 答题服务

提供开始答题、答题过程保存、提交答卷（计算分数/判断正误）、
自动交卷（超时处理）、获取答题结果等功能。
"""

from datetime import datetime
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from app.models import Exam, ExamQuestion, Question, UserAnswer, UserAnswerDetail


class AnswerService:
    """答题服务"""

    # ==================================================================
    # 开始答题
    # ==================================================================
    @staticmethod
    def start_exam(db: Session, user_id: int, exam_id: int, question_count: Optional[int] = None) -> UserAnswer:
        """开始答题，记录开始时间

        根据试卷的 question_count 设置，如果指定了 question_count 则从题库中
        随机抽取指定数量的题目，否则使用试卷中的所有题目。

        Args:
            db: 数据库会话
            user_id: 用户 ID
            exam_id: 试卷 ID
            question_count: 本次抽题数量（None 则使用试卷全部题目）

        Returns:
            创建的 UserAnswer 对象

        Raises:
            ValueError: 试卷不存在/未启用，或试卷中没有题目
        """
        exam = db.query(Exam).filter(Exam.id == exam_id, Exam.is_active == True).first()
        if not exam:
            raise ValueError("试卷不存在或未启用")

        # 获取试卷题目
        all_questions = (
            db.query(Question)
            .join(ExamQuestion, ExamQuestion.question_id == Question.id)
            .filter(ExamQuestion.exam_id == exam_id)
            .all()
        )
        if not all_questions:
            raise ValueError("试卷中没有题目")

        # 如果指定了抽题数量且小于总题目数，则随机抽取
        import random
        if question_count and question_count < len(all_questions):
            selected_questions = random.sample(all_questions, question_count)
        else:
            selected_questions = all_questions

        total_score = sum(q.score for q in selected_questions)

        user_answer = UserAnswer(
            user_id=user_id,
            exam_id=exam_id,
            start_time=datetime.now(),
            total_score=total_score,
        )
        db.add(user_answer)
        db.commit()
        db.refresh(user_answer)
        return user_answer

    # ==================================================================
    # 答题过程保存（暂存答案）
    # ==================================================================
    @staticmethod
    def save_progress(db: Session, user_answer_id: int, user_id: int, answers: Dict[str, str]) -> UserAnswer:
        """保存答题进度（暂存答案，不计算分数）

        将用户当前的答案写入 UserAnswerDetail 表，如果已存在则更新。

        Args:
            db: 数据库会话
            user_answer_id: 答题记录 ID
            user_id: 用户 ID（用于权限校验）
            answers: 答案字典，格式 {question_id_str: "A"} 或 {question_id_str: "AC"}

        Returns:
            UserAnswer 对象

        Raises:
            ValueError: 答题记录不存在、无权限、或答卷已提交
        """
        user_answer = db.query(UserAnswer).filter(
            UserAnswer.id == user_answer_id, UserAnswer.user_id == user_id
        ).first()
        if not user_answer:
            raise ValueError("答题记录不存在")
        if user_answer.is_completed:
            raise ValueError("答卷已提交，无法修改")

        for q_id_str, user_ans in answers.items():
            q_id = int(q_id_str)
            # 查找已有的 detail 记录
            detail = db.query(UserAnswerDetail).filter(
                UserAnswerDetail.user_answer_id == user_answer_id,
                UserAnswerDetail.question_id == q_id,
            ).first()

            if detail:
                detail.user_answer = user_ans.strip().upper() if user_ans else None
            else:
                detail = UserAnswerDetail(
                    user_answer_id=user_answer_id,
                    question_id=q_id,
                    user_answer=user_ans.strip().upper() if user_ans else None,
                    is_correct=False,  # 暂存时不判断正误
                )
                db.add(detail)

        db.commit()
        db.refresh(user_answer)
        return user_answer

    # ==================================================================
    # 提交答卷
    # ==================================================================
    @staticmethod
    def submit_answer(db: Session, user_answer_id: int, user_id: int, answers: Dict[str, str]) -> UserAnswer:
        """提交答卷，计算分数并判断正误

        Args:
            db: 数据库会话
            user_answer_id: 答题记录 ID
            user_id: 用户 ID
            answers: 答案字典，格式 {question_id_str: "A"}

        Returns:
            更新后的 UserAnswer 对象（包含分数和详情）

        Raises:
            ValueError: 答题记录不存在、无权限、或答卷已提交
        """
        user_answer = db.query(UserAnswer).filter(
            UserAnswer.id == user_answer_id, UserAnswer.user_id == user_id
        ).first()
        if not user_answer:
            raise ValueError("答题记录不存在")
        if user_answer.is_completed:
            raise ValueError("答卷已提交")

        # 获取该试卷的所有题目
        exam_questions = (
            db.query(Question)
            .join(ExamQuestion, ExamQuestion.question_id == Question.id)
            .filter(ExamQuestion.exam_id == user_answer.exam_id)
            .all()
        )

        score = 0.0
        for q in exam_questions:
            user_ans = answers.get(str(q.id), "").strip().upper()
            is_correct = (user_ans == q.answer.strip().upper()) if user_ans else False
            if is_correct:
                score += q.score

            # 查找已有的 detail（可能通过 save_progress 创建过）
            detail = db.query(UserAnswerDetail).filter(
                UserAnswerDetail.user_answer_id == user_answer.id,
                UserAnswerDetail.question_id == q.id,
            ).first()

            if detail:
                detail.user_answer = user_ans or None
                detail.is_correct = is_correct
            else:
                detail = UserAnswerDetail(
                    user_answer_id=user_answer.id,
                    question_id=q.id,
                    user_answer=user_ans or None,
                    is_correct=is_correct,
                )
                db.add(detail)

        user_answer.score = score
        user_answer.end_time = datetime.now()
        user_answer.is_completed = True
        db.commit()
        db.refresh(user_answer)
        return user_answer

    # ==================================================================
    # 自动交卷（超时处理）
    # ==================================================================
    @staticmethod
    def auto_submit(db: Session, user_answer_id: int) -> Optional[UserAnswer]:
        """超时自动交卷

        检查答题记录是否超时，如果超时则使用已暂存的答案自动提交。
        如果没有暂存答案，则以 0 分提交。

        Args:
            db: 数据库会话
            user_answer_id: 答题记录 ID

        Returns:
            如果超时并自动提交，返回更新后的 UserAnswer；
            如果未超时或已提交，返回 None

        Raises:
            ValueError: 答题记录不存在
        """
        user_answer = (
            db.query(UserAnswer)
            .options(joinedload(UserAnswer.exam))
            .filter(UserAnswer.id == user_answer_id)
            .first()
        )
        if not user_answer:
            raise ValueError("答题记录不存在")

        # 已提交则跳过
        if user_answer.is_completed:
            return None

        # 检查是否超时
        if not user_answer.start_time or not user_answer.exam:
            return None

        elapsed_minutes = (datetime.now() - user_answer.start_time).total_seconds() / 60
        if elapsed_minutes < user_answer.exam.duration:
            return None  # 未超时

        # 超时，使用已暂存的答案自动提交
        saved_details = db.query(UserAnswerDetail).filter(
            UserAnswerDetail.user_answer_id == user_answer.id
        ).all()

        # 获取试卷题目
        exam_questions = (
            db.query(Question)
            .join(ExamQuestion, ExamQuestion.question_id == Question.id)
            .filter(ExamQuestion.exam_id == user_answer.exam_id)
            .all()
        )

        # 构建已暂存答案的映射
        saved_answers = {d.question_id: d.user_answer for d in saved_details}

        score = 0.0
        for q in exam_questions:
            user_ans = saved_answers.get(q.id)
            is_correct = (user_ans == q.answer.strip().upper()) if user_ans else False
            if is_correct:
                score += q.score

            # 更新或创建 detail
            detail = next((d for d in saved_details if d.question_id == q.id), None)
            if detail:
                detail.is_correct = is_correct
            else:
                db.add(UserAnswerDetail(
                    user_answer_id=user_answer.id,
                    question_id=q.id,
                    user_answer=None,
                    is_correct=False,
                ))

        user_answer.score = score
        user_answer.end_time = datetime.now()
        user_answer.is_completed = True
        db.commit()
        db.refresh(user_answer)
        return user_answer

    @staticmethod
    def check_and_auto_submit_all(db: Session) -> int:
        """检查所有未完成的答题记录，对超时的进行自动交卷

        Returns:
            自动提交的数量
        """
        # 查找所有未完成的答题记录
        pending_answers = (
            db.query(UserAnswer)
            .options(joinedload(UserAnswer.exam))
            .filter(UserAnswer.is_completed == False, UserAnswer.start_time.isnot(None))
            .all()
        )

        auto_submitted = 0
        for ua in pending_answers:
            if not ua.exam:
                continue
            elapsed_minutes = (datetime.now() - ua.start_time).total_seconds() / 60
            if elapsed_minutes >= ua.exam.duration:
                result = AnswerService.auto_submit(db, ua.id)
                if result:
                    auto_submitted += 1

        return auto_submitted

    # ==================================================================
    # 获取答题结果
    # ==================================================================
    @staticmethod
    def get_answer_result(db: Session, user_answer_id: int, user_id: int) -> UserAnswer:
        """获取答题结果（含详情）

        Args:
            db: 数据库会话
            user_answer_id: 答题记录 ID
            user_id: 用户 ID

        Returns:
            UserAnswer 对象（含 details 关联数据）

        Raises:
            ValueError: 答题记录不存在
        """
        user_answer = (
            db.query(UserAnswer)
            .options(joinedload(UserAnswer.details))
            .filter(UserAnswer.id == user_answer_id, UserAnswer.user_id == user_id)
            .first()
        )
        if not user_answer:
            raise ValueError("答题记录不存在")
        return user_answer

    @staticmethod
    def get_user_answer_history(db: Session, user_id: int, exam_id: Optional[int] = None) -> List[UserAnswer]:
        """获取用户的答题历史

        Args:
            db: 数据库会话
            user_id: 用户 ID
            exam_id: 试卷 ID（可选，用于筛选特定试卷）

        Returns:
            UserAnswer 列表
        """
        query = db.query(UserAnswer).filter(UserAnswer.user_id == user_id)
        if exam_id is not None:
            query = query.filter(UserAnswer.exam_id == exam_id)
        return query.order_by(UserAnswer.id.desc()).all()

    @staticmethod
    def get_exam_answer_records(db: Session, exam_id: int, completed_only: bool = True) -> List[UserAnswer]:
        """获取某试卷的所有答题记录

        Args:
            db: 数据库会话
            exam_id: 试卷 ID
            completed_only: 是否只返回已完成的记录

        Returns:
            UserAnswer 列表
        """
        query = db.query(UserAnswer).filter(UserAnswer.exam_id == exam_id)
        if completed_only:
            query = query.filter(UserAnswer.is_completed == True)
        return query.order_by(UserAnswer.score.desc(), UserAnswer.end_time.asc()).all()
