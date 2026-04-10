"""
EcoVerse - Pydantic Schemas for request/response validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr


# ─── Auth ────────────────────────────────────────────────
class StudentSignup(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    school_code: str
    class_grade: int


class NGOSignup(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    organization_name: str
    city: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"


# ─── User ────────────────────────────────────────────────
class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    avatar_url: Optional[str] = None
    school_id: Optional[int] = None
    class_grade: Optional[int] = None
    organization_name: Optional[str] = None
    city: Optional[str] = None
    eco_points: int = 0
    level: int = 1
    streak_days: int = 0

    model_config = {"from_attributes": True}


class UserProfileResponse(UserResponse):
    badges: List["BadgeResponse"] = []
    lessons_completed: int = 0
    tasks_completed: int = 0
    quizzes_completed: int = 0


# ─── School ──────────────────────────────────────────────
class SchoolResponse(BaseModel):
    id: int
    name: str
    code: str
    city: str
    state: str

    model_config = {"from_attributes": True}


# ─── Lesson ──────────────────────────────────────────────
class LessonResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    content: str
    class_grade: int
    subject: str
    topic: str
    order_index: int
    youtube_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    points_reward: int
    is_completed: bool = False

    model_config = {"from_attributes": True}


class LessonProgressUpdate(BaseModel):
    completed: bool
    checklist_state: Optional[dict] = None


# ─── Quiz ────────────────────────────────────────────────
class QuizQuestionResponse(BaseModel):
    id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    order_index: int

    model_config = {"from_attributes": True}


class QuizResponse(BaseModel):
    id: int
    lesson_id: int
    title: str
    description: Optional[str] = None
    time_limit_seconds: int
    points_reward: int
    questions: List[QuizQuestionResponse] = []
    is_unlocked: bool = False

    model_config = {"from_attributes": True}


class QuizSubmitRequest(BaseModel):
    answers: dict  # {"question_id": "selected_option"}


class QuizResultResponse(BaseModel):
    score: int
    total_questions: int
    points_earned: int
    correct_answers: dict
    passed: bool


# ─── Task ────────────────────────────────────────────────
class TaskResponse(BaseModel):
    id: int
    title: str
    description: str
    instructions: Optional[str] = None
    materials_needed: list = []
    category: str
    difficulty: str
    base_points: int
    emoji_icon: str
    city: Optional[str] = None
    location: Optional[str] = None
    event_date: Optional[datetime] = None
    deadline: Optional[datetime] = None
    is_active: bool
    is_monthly: bool
    ngo_name: Optional[str] = None
    submission_status: Optional[str] = None

    model_config = {"from_attributes": True}


class TaskCreateRequest(BaseModel):
    title: str
    description: str
    instructions: Optional[str] = None
    materials_needed: list = []
    category: str = "eco_challenge"
    difficulty: str = "medium"
    base_points: int = 30
    emoji_icon: str = "🌱"
    city: Optional[str] = None
    location: Optional[str] = None
    event_date: Optional[datetime] = None
    deadline: Optional[datetime] = None


class SubmissionResponse(BaseModel):
    id: int
    user_id: int
    task_id: int
    proof_image_url: Optional[str] = None
    proof_video_url: Optional[str] = None
    description: Optional[str] = None
    status: str
    is_ngo_verified: bool
    points_awarded: int
    submitted_at: datetime
    verifier_comment: Optional[str] = None
    student_name: Optional[str] = None
    task_title: Optional[str] = None

    model_config = {"from_attributes": True}


class VerifySubmissionRequest(BaseModel):
    status: str  # "approved" or "rejected"
    comment: Optional[str] = None


# ─── Badge ───────────────────────────────────────────────
class BadgeResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    icon: str
    category: str
    earned_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ─── Leaderboard ─────────────────────────────────────────
class LeaderboardEntry(BaseModel):
    rank: int
    user_id: int
    full_name: str
    school_name: Optional[str] = None
    eco_points: int
    level: int
    tasks_completed: int = 0
    ngo_verified_tasks: int = 0


class LeaderboardResponse(BaseModel):
    school_name: Optional[str] = None
    entries: List[LeaderboardEntry] = []
    total_students: int = 0
    total_eco_points: int = 0


# ─── Stats ───────────────────────────────────────────────
class RippleEffectResponse(BaseModel):
    total_students: int
    total_eco_points: int
    total_tasks_completed: int
    total_ngo_verifications: int
    impact_description: str  # e.g., "Equivalent to saving 3.2 tons of plastic"


# Forward reference resolution
TokenResponse.model_rebuild()
UserProfileResponse.model_rebuild()
