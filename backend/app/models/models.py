"""
EcoVerse - Database Models
All SQLAlchemy ORM models for the platform.
"""
import enum
from datetime import datetime, timezone
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, Float, DateTime,
    ForeignKey, Enum, JSON, UniqueConstraint
)
from sqlalchemy.orm import relationship
from app.database import Base


# ─── Enums ───────────────────────────────────────────────
class UserRole(str, enum.Enum):
    STUDENT = "student"
    NGO = "ngo"
    ADMIN = "admin"


class TaskDifficulty(str, enum.Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class SubmissionStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class TaskCategory(str, enum.Enum):
    ECO_CHALLENGE = "eco_challenge"
    NGO_EVENT = "ngo_event"


# ─── School ──────────────────────────────────────────────
class School(Base):
    __tablename__ = "schools"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    code = Column(String(20), unique=True, nullable=False, index=True)
    city = Column(String(100), nullable=False)
    state = Column(String(100), nullable=False, default="Maharashtra")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    students = relationship("User", back_populates="school")


# ─── User ────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.STUDENT)
    avatar_url = Column(String(500), nullable=True)

    # Student-specific fields
    school_id = Column(Integer, ForeignKey("schools.id"), nullable=True)
    class_grade = Column(Integer, nullable=True)  # 1–12

    # NGO-specific fields
    organization_name = Column(String(255), nullable=True)
    city = Column(String(100), nullable=True)

    # Gamification
    eco_points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    streak_days = Column(Integer, default=0)
    last_active = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    school = relationship("School", back_populates="students")
    lesson_progress = relationship("LessonProgress", back_populates="user")
    quiz_attempts = relationship("QuizAttempt", back_populates="user")
    submissions = relationship("TaskSubmission", back_populates="user",    foreign_keys="TaskSubmission.user_id"
)
    verified_submissions = relationship("TaskSubmission", foreign_keys="[TaskSubmission.verified_by]")  # NEW
    badges = relationship("UserBadge", back_populates="user")


# ─── Lesson ──────────────────────────────────────────────
class Lesson(Base):
    __tablename__ = "lessons"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    content = Column(Text, nullable=False)
    class_grade = Column(Integer, nullable=False)  # Target class (1–12)
    subject = Column(String(100), nullable=False, default="Environmental Science")
    topic = Column(String(255), nullable=False)
    order_index = Column(Integer, default=0)
    youtube_url = Column(String(500), nullable=True)
    thumbnail_url = Column(String(500), nullable=True)
    points_reward = Column(Integer, default=5)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    progress = relationship("LessonProgress", back_populates="lesson")
    quiz = relationship("Quiz", back_populates="lesson", uselist=False)


class LessonProgress(Base):
    __tablename__ = "lesson_progress"
    __table_args__ = (UniqueConstraint("user_id", "lesson_id"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    completed = Column(Boolean, default=False)
    checklist_state = Column(JSON, default=dict)  # {"step1": true, "step2": false}
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="lesson_progress")
    lesson = relationship("Lesson", back_populates="progress")


# ─── Quiz ────────────────────────────────────────────────
class Quiz(Base):
    __tablename__ = "quizzes"

    id = Column(Integer, primary_key=True, index=True)
    lesson_id = Column(Integer, ForeignKey("lessons.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    time_limit_seconds = Column(Integer, default=300)  # 5 min default
    points_reward = Column(Integer, default=10)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    lesson = relationship("Lesson", back_populates="quiz")
    questions = relationship("QuizQuestion", back_populates="quiz", order_by="QuizQuestion.order_index")
    attempts = relationship("QuizAttempt", back_populates="quiz")


class QuizQuestion(Base):
    __tablename__ = "quiz_questions"

    id = Column(Integer, primary_key=True, index=True)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    option_a = Column(String(500), nullable=False)
    option_b = Column(String(500), nullable=False)
    option_c = Column(String(500), nullable=False)
    option_d = Column(String(500), nullable=False)
    correct_option = Column(String(1), nullable=False)  # 'a', 'b', 'c', 'd'
    explanation = Column(Text, nullable=True)
    order_index = Column(Integer, default=0)

    quiz = relationship("Quiz", back_populates="questions")


class QuizAttempt(Base):
    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    quiz_id = Column(Integer, ForeignKey("quizzes.id"), nullable=False)
    score = Column(Integer, default=0)
    total_questions = Column(Integer, default=0)
    answers = Column(JSON, default=dict)  # {"q1": "a", "q2": "c", ...}
    points_earned = Column(Integer, default=0)
    completed_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="quiz_attempts")
    quiz = relationship("Quiz", back_populates="attempts")


# ─── Task / Eco-Challenge ────────────────────────────────
class Task(Base):
    __tablename__ = "tasks"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    instructions = Column(Text, nullable=True)  # Step-by-step
    materials_needed = Column(JSON, default=list)  # ["Dry flowers", "Turmeric"]
    category = Column(Enum(TaskCategory), nullable=False, default=TaskCategory.ECO_CHALLENGE)
    difficulty = Column(Enum(TaskDifficulty), nullable=False, default=TaskDifficulty.MEDIUM)
    base_points = Column(Integer, default=30)
    emoji_icon = Column(String(10), default="🌱")

    # For NGO events
    ngo_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    city = Column(String(100), nullable=True)  # Geofencing filter
    location = Column(String(500), nullable=True)
    event_date = Column(DateTime, nullable=True)

    deadline = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    is_monthly = Column(Boolean, default=True)  # Monthly eco-challenge
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    submissions = relationship("TaskSubmission", back_populates="task")


class TaskSubmission(Base):
    __tablename__ = "task_submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id"), nullable=False)
    proof_image_url = Column(String(500), nullable=True)
    proof_video_url = Column(String(500), nullable=True)
    description = Column(Text, nullable=True)
    status = Column(Enum(SubmissionStatus), default=SubmissionStatus.PENDING)

    # Verification
    verified_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    verified_at = Column(DateTime, nullable=True)
    verifier_comment = Column(Text, nullable=True)
    is_ngo_verified = Column(Boolean, default=False)
    points_awarded = Column(Integer, default=0)

    submitted_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="submissions", foreign_keys=[user_id])
    verifier = relationship("User",  back_populates="verified_submissions", foreign_keys=[verified_by])
    task = relationship("Task", back_populates="submissions")


# ─── Badge ───────────────────────────────────────────────
class Badge(Base):
    __tablename__ = "badges"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    icon = Column(String(100), nullable=False, default="🏅")
    svg_icon = Column(String(50), nullable=True)  # SVG icon name
    category = Column(String(50), nullable=False, default="general")
    requirement_type = Column(String(50), nullable=False)  # "points", "tasks", "streak", "ngo_verified"
    requirement_value = Column(Integer, default=0)

    user_badges = relationship("UserBadge", back_populates="badge")


class UserBadge(Base):
    __tablename__ = "user_badges"
    __table_args__ = (UniqueConstraint("user_id", "badge_id"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    badge_id = Column(Integer, ForeignKey("badges.id"), nullable=False)
    earned_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="badges")
    badge = relationship("Badge", back_populates="user_badges")
