"""
EcoVerse - Eco-Points Calculation Engine
Handles point calculation, level progression, streak tracking, and badge awarding.
"""
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.models.models import (
    User, Badge, UserBadge, TaskSubmission, QuizAttempt, LessonProgress
)


# ─── Level Thresholds ────────────────────────────────────
LEVEL_THRESHOLDS = {
    1: 0,
    2: 100,
    3: 300,
    4: 600,
    5: 1000,
    6: 1500,
    7: 2200,
    8: 3000,
    9: 4000,
    10: 5000,
}

DIFFICULTY_MULTIPLIERS = {
    "easy": 1.0,
    "medium": 1.5,
    "hard": 2.0,
}


def calculate_task_points(base_points: int, difficulty: str, is_ngo_verified: bool, streak_days: int) -> int:
    """Calculate eco-points for a task submission."""
    multiplier = DIFFICULTY_MULTIPLIERS.get(difficulty, 1.0)
    points = base_points * multiplier

    # NGO-verified tasks get 2x points
    if is_ngo_verified:
        points *= 2

    # Streak bonus
    if streak_days >= 30:
        points += 15
    elif streak_days >= 7:
        points += 5

    return int(round(points))


def calculate_quiz_points(score: int, total_questions: int, base_points: int = 10) -> int:
    """Calculate points earned from a quiz based on score percentage."""
    if total_questions == 0:
        return 0
    percentage = score / total_questions
    return int(round(base_points * percentage))


def get_level_for_points(total_points: int) -> int:
    """Determine level based on total eco-points."""
    current_level = 1
    for level, threshold in sorted(LEVEL_THRESHOLDS.items()):
        if total_points >= threshold:
            current_level = level
    return current_level


def get_next_level_progress(total_points: int) -> dict:
    """Get progress towards next level."""
    current_level = get_level_for_points(total_points)
    next_level = current_level + 1

    if next_level not in LEVEL_THRESHOLDS:
        return {"current_level": current_level, "progress": 100, "points_to_next": 0, "max_level": True}

    current_threshold = LEVEL_THRESHOLDS[current_level]
    next_threshold = LEVEL_THRESHOLDS[next_level]
    points_in_level = total_points - current_threshold
    points_needed = next_threshold - current_threshold

    return {
        "current_level": current_level,
        "next_level": next_level,
        "progress": int((points_in_level / points_needed) * 100),
        "points_to_next": next_threshold - total_points,
        "max_level": False,
    }


def update_streak(db: Session, user: User) -> int:
    """Update user's streak days. Returns new streak count."""
    now = datetime.now(timezone.utc)
    if user.last_active:
        delta = now - user.last_active
        if delta.days == 1:
            user.streak_days += 1
        elif delta.days > 1:
            user.streak_days = 1
        # Same day: no change
    else:
        user.streak_days = 1

    user.last_active = now
    db.commit()
    return user.streak_days


def award_points(db: Session, user: User, points: int) -> dict:
    """Award eco-points to a user and check for level-up."""
    old_level = user.level
    user.eco_points += points
    new_level = get_level_for_points(user.eco_points)
    user.level = new_level

    db.commit()
    db.refresh(user)

    leveled_up = new_level > old_level
    return {
        "points_awarded": points,
        "total_points": user.eco_points,
        "level": new_level,
        "leveled_up": leveled_up,
        "level_progress": get_next_level_progress(user.eco_points),
    }


def check_and_award_badges(db: Session, user: User) -> list:
    """Check if user has earned any new badges and award them."""
    new_badges = []
    all_badges = db.query(Badge).all()
    existing_badge_ids = {ub.badge_id for ub in user.badges}

    # Count user stats
    tasks_completed = db.query(TaskSubmission).filter(
        TaskSubmission.user_id == user.id,
        TaskSubmission.status == "approved"
    ).count()

    ngo_verified = db.query(TaskSubmission).filter(
        TaskSubmission.user_id == user.id,
        TaskSubmission.is_ngo_verified == True
    ).count()

    quizzes_completed = db.query(QuizAttempt).filter(
        QuizAttempt.user_id == user.id
    ).count()

    lessons_completed = db.query(LessonProgress).filter(
        LessonProgress.user_id == user.id,
        LessonProgress.completed == True
    ).count()

    for badge in all_badges:
        if badge.id in existing_badge_ids:
            continue

        earned = False
        if badge.requirement_type == "points" and user.eco_points >= badge.requirement_value:
            earned = True
        elif badge.requirement_type == "tasks" and tasks_completed >= badge.requirement_value:
            earned = True
        elif badge.requirement_type == "streak" and user.streak_days >= badge.requirement_value:
            earned = True
        elif badge.requirement_type == "ngo_verified" and ngo_verified >= badge.requirement_value:
            earned = True
        elif badge.requirement_type == "quizzes" and quizzes_completed >= badge.requirement_value:
            earned = True
        elif badge.requirement_type == "lessons" and lessons_completed >= badge.requirement_value:
            earned = True

        if earned:
            user_badge = UserBadge(user_id=user.id, badge_id=badge.id)
            db.add(user_badge)
            new_badges.append(badge)

    if new_badges:
        db.commit()

    return new_badges


def get_ripple_effect_stats(db: Session) -> dict:
    """Calculate collective platform impact for the Ripple Effect counter."""
    total_students = db.query(User).filter(User.role == "student").count()
    total_points = db.query(User).filter(User.role == "student").with_entities(
        User.eco_points
    ).all()
    sum_points = sum(p[0] for p in total_points)

    total_tasks = db.query(TaskSubmission).filter(
        TaskSubmission.status == "approved"
    ).count()

    total_ngo = db.query(TaskSubmission).filter(
        TaskSubmission.is_ngo_verified == True
    ).count()

    # Creative impact calculations
    trees_saved = total_tasks * 0.5
    water_saved_liters = total_tasks * 15
    plastic_kg = total_tasks * 0.3

    impact_parts = []
    if trees_saved > 0:
        impact_parts.append(f"🌳 {trees_saved:.0f} trees equivalent planted")
    if water_saved_liters > 0:
        impact_parts.append(f"💧 {water_saved_liters:.0f}L water saved")
    if plastic_kg > 0:
        impact_parts.append(f"♻️ {plastic_kg:.1f}kg plastic reduced")

    return {
        "total_students": total_students,
        "total_eco_points": sum_points,
        "total_tasks_completed": total_tasks,
        "total_ngo_verifications": total_ngo,
        "impact_description": " | ".join(impact_parts) if impact_parts else "Start your eco-journey today!",
    }
