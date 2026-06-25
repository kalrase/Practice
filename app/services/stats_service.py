"""StatsService - 统计服务

提供用户答题统计、试卷统计、排名计算、数据导出等功能。
"""

import io
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Exam, Question, User, UserAnswer, UserAnswerDetail


class StatsService:
    """统计服务"""

    # ==================================================================
    # 用户统计
    # ==================================================================
    @staticmethod
    def get_user_stats(db: Session) -> Dict[str, int]:
        """获取用户总体统计

        Returns:
            {"total_users": int, "active_users": int, "new_users_today": int}
        """
        total_users = db.query(func.count(User.id)).scalar() or 0
        active_users = db.query(func.count(User.id)).filter(User.is_active == True).scalar() or 0
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        new_users_today = db.query(func.count(User.id)).filter(User.created_at >= today_start).scalar() or 0
        return {
            "total_users": total_users,
            "active_users": active_users,
            "new_users_today": new_users_today,
        }

    @staticmethod
    def get_user_detail_stats(db: Session, user_id: int) -> Dict[str, Any]:
        """获取单个用户的详细答题统计

        Returns:
            {
                "user_id": int, "username": str,
                "exams_taken": int, "total_score": float,
                "average_score": float, "best_score": float
            }

        Raises:
            ValueError: 用户不存在
        """
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("用户不存在")

        answers = db.query(UserAnswer).filter(
            UserAnswer.user_id == user_id, UserAnswer.is_completed == True
        ).all()

        exams_taken = len(answers)
        total_score = sum(a.score for a in answers)
        average_score = round(total_score / exams_taken, 2) if exams_taken > 0 else 0.0
        best_score = max((a.score for a in answers), default=0.0)

        return {
            "user_id": user.id,
            "username": user.username,
            "exams_taken": exams_taken,
            "total_score": total_score,
            "average_score": average_score,
            "best_score": best_score,
        }

    # ==================================================================
    # 试卷统计
    # ==================================================================
    @staticmethod
    def get_exam_stats(db: Session) -> Dict[str, int]:
        """获取试卷总体统计

        Returns:
            {"total_exams": int, "active_exams": int, "total_answers": int}
        """
        total_exams = db.query(func.count(Exam.id)).scalar() or 0
        active_exams = db.query(func.count(Exam.id)).filter(Exam.is_active == True).scalar() or 0
        total_answers = db.query(func.count(UserAnswer.id)).scalar() or 0
        return {
            "total_exams": total_exams,
            "active_exams": active_exams,
            "total_answers": total_answers,
        }

    @staticmethod
    def get_exam_detail_stats(db: Session, exam_id: int) -> Dict[str, Any]:
        """获取单个试卷的详细统计

        Returns:
            {
                "exam_id": int, "title": str,
                "total_questions": int, "total_participants": int,
                "completed_count": int, "average_score": float,
                "highest_score": float, "lowest_score": float,
                "pass_rate": float  (假设及格线为60%)
            }

        Raises:
            ValueError: 试卷不存在
        """
        exam = db.query(Exam).filter(Exam.id == exam_id).first()
        if not exam:
            raise ValueError("试卷不存在")

        completed_answers = db.query(UserAnswer).filter(
            UserAnswer.exam_id == exam_id, UserAnswer.is_completed == True
        ).all()

        total_participants = db.query(func.count(UserAnswer.id)).filter(
            UserAnswer.exam_id == exam_id
        ).scalar() or 0

        completed_count = len(completed_answers)

        if completed_count > 0:
            scores = [a.score for a in completed_answers]
            total_score_values = [a.total_score for a in completed_answers]
            average_score = round(sum(scores) / completed_count, 2)
            highest_score = max(scores)
            lowest_score = min(scores)

            # 计算及格率（得分/总分 >= 60%）
            pass_count = sum(
                1 for s, ts in zip(scores, total_score_values)
                if ts > 0 and (s / ts) >= 0.6
            )
            pass_rate = round(pass_count / completed_count * 100, 2)
        else:
            average_score = 0.0
            highest_score = 0.0
            lowest_score = 0.0
            pass_rate = 0.0

        total_questions = db.query(func.count(Question.id)).join(
            UserAnswerDetail, UserAnswerDetail.question_id == Question.id
        ).filter(UserAnswerDetail.user_answer_id.in_(
            db.query(UserAnswer.id).filter(UserAnswer.exam_id == exam_id)
        )).scalar() or exam.question_count

        return {
            "exam_id": exam.id,
            "title": exam.title,
            "total_questions": exam.question_count,
            "total_participants": total_participants,
            "completed_count": completed_count,
            "average_score": average_score,
            "highest_score": highest_score,
            "lowest_score": lowest_score,
            "pass_rate": pass_rate,
        }

    # ==================================================================
    # 排名计算
    # ==================================================================
    @staticmethod
    def get_exam_ranking(db: Session, exam_id: int, limit: int = 100) -> List[Dict[str, Any]]:
        """获取试卷排名

        按分数降序、提交时间升序排列。

        Args:
            db: 数据库会话
            exam_id: 试卷 ID
            limit: 返回条数上限

        Returns:
            排名列表，每项包含:
            {"rank": int, "user_id": int|None, "username": str, "score": float,
             "total_score": float, "submit_time": datetime|None}
        """
        answers = (
            db.query(UserAnswer)
            .filter(UserAnswer.exam_id == exam_id, UserAnswer.is_completed == True)
            .order_by(UserAnswer.score.desc(), UserAnswer.end_time.asc())
            .limit(limit)
            .all()
        )

        rankings = []
        for idx, ans in enumerate(answers, 1):
            user = db.query(User).filter(User.id == ans.user_id).first() if ans.user_id else None
            rankings.append({
                "rank": idx,
                "user_id": ans.user_id,
                "username": user.username if user else "匿名",
                "score": ans.score,
                "total_score": ans.total_score,
                "submit_time": ans.end_time,
            })

        return rankings

    @staticmethod
    def get_user_rank_in_exam(db: Session, exam_id: int, user_id: int) -> Optional[int]:
        """获取用户在某试卷中的排名

        Returns:
            排名（从1开始），未参加或未完成返回 None
        """
        user_answer = db.query(UserAnswer).filter(
            UserAnswer.exam_id == exam_id,
            UserAnswer.user_id == user_id,
            UserAnswer.is_completed == True,
        ).first()
        if not user_answer:
            return None

        # 统计分数比该用户高的人数
        higher_count = db.query(func.count(UserAnswer.id)).filter(
            UserAnswer.exam_id == exam_id,
            UserAnswer.is_completed == True,
            # 分数更高，或分数相同但提交更早
            (UserAnswer.score > user_answer.score) |
            ((UserAnswer.score == user_answer.score) & (UserAnswer.end_time < user_answer.end_time))
        ).scalar() or 0

        return higher_count + 1

    # ==================================================================
    # 数据导出
    # ==================================================================
    @staticmethod
    def export_exam_results_csv(db: Session, exam_id: int) -> str:
        """导出试卷答题结果为 CSV 格式字符串

        列：排名, 用户ID, 用户名, 得分, 总分, 得分率, 提交时间

        Returns:
            CSV 格式字符串（UTF-8 with BOM）
        """
        rankings = StatsService.get_exam_ranking(db, exam_id, limit=10000)

        lines = ["排名,用户ID,用户名,得分,总分,得分率,提交时间"]
        for r in rankings:
            score_rate = f"{(r['score'] / r['total_score'] * 100):.1f}%" if r['total_score'] > 0 else "0%"
            submit_time = r['submit_time'].strftime("%Y-%m-%d %H:%M:%S") if r['submit_time'] else ""
            lines.append(f"{r['rank']},{r['user_id'] or ''},{r['username']},{r['score']},{r['total_score']},{score_rate},{submit_time}")

        # UTF-8 BOM for Excel compatibility
        return "﻿" + "\n".join(lines)

    @staticmethod
    def export_exam_results_excel(db: Session, exam_id: int) -> bytes:
        """导出试卷答题结果为 Excel 格式

        Returns:
            Excel 文件的二进制内容
        """
        import openpyxl

        rankings = StatsService.get_exam_ranking(db, exam_id, limit=10000)

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "答题结果"

        # 表头
        headers = ["排名", "用户ID", "用户名", "得分", "总分", "得分率", "提交时间"]
        ws.append(headers)

        # 数据行
        for r in rankings:
            score_rate = f"{(r['score'] / r['total_score'] * 100):.1f}%" if r['total_score'] > 0 else "0%"
            submit_time = r['submit_time'].strftime("%Y-%m-%d %H:%M:%S") if r['submit_time'] else ""
            ws.append([
                r['rank'],
                r['user_id'] or '',
                r['username'],
                r['score'],
                r['total_score'],
                score_rate,
                submit_time,
            ])

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    @staticmethod
    def export_user_stats_csv(db: Session) -> str:
        """导出所有用户的答题统计为 CSV 格式

        列：用户ID, 用户名, 参加考试次数, 总得分, 平均分, 最高分

        Returns:
            CSV 格式字符串
        """
        users = db.query(User).filter(User.is_active == True).all()

        lines = ["用户ID,用户名,参加考试次数,总得分,平均分,最高分"]
        for user in users:
            answers = db.query(UserAnswer).filter(
                UserAnswer.user_id == user.id, UserAnswer.is_completed == True
            ).all()
            exams_taken = len(answers)
            total_score = sum(a.score for a in answers)
            average_score = round(total_score / exams_taken, 2) if exams_taken > 0 else 0.0
            best_score = max((a.score for a in answers), default=0.0)
            lines.append(f"{user.id},{user.username},{exams_taken},{total_score},{average_score},{best_score}")

        return "﻿" + "\n".join(lines)
