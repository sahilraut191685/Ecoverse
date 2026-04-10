"""
EcoVerse - Lesson Routes
List lessons, get lesson details, update progress.
"""
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.auth import get_current_user
from app.models.models import User, Lesson, LessonProgress
from app.schemas import LessonResponse, LessonProgressUpdate
from app.eco_points import award_points, update_streak, check_and_award_badges

router = APIRouter(prefix="/api/lessons", tags=["Lessons"])


@router.get("/", response_model=list[LessonResponse])
def list_lessons(
    class_grade: Optional[int] = None,
    topic: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Lesson)
    if class_grade:
        query = query.filter(Lesson.class_grade == class_grade)
    elif current_user.class_grade:
        query = query.filter(Lesson.class_grade == current_user.class_grade)
    if topic:
        query = query.filter(Lesson.topic.ilike(f"%{topic}%"))

    lessons = query.order_by(Lesson.order_index).all()

    # Attach completion status
    progress_map = {}
    user_progress = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id
    ).all()
    for p in user_progress:
        progress_map[p.lesson_id] = p.completed

    result = []
    for lesson in lessons:
        lr = LessonResponse.model_validate(lesson)
        lr.is_completed = progress_map.get(lesson.id, False)
        result.append(lr)

    return result


@router.get("/{lesson_id}", response_model=LessonResponse)
def get_lesson(lesson_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    progress = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id,
        LessonProgress.lesson_id == lesson_id,
    ).first()

    lr = LessonResponse.model_validate(lesson)
    lr.is_completed = progress.completed if progress else False
    return lr


@router.post("/{lesson_id}/progress")
def update_lesson_progress(
    lesson_id: int,
    data: LessonProgressUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    lesson = db.query(Lesson).filter(Lesson.id == lesson_id).first()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    progress = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id,
        LessonProgress.lesson_id == lesson_id,
    ).first()

    was_already_complete = progress.completed if progress else False

    if progress:
        progress.completed = data.completed
        if data.checklist_state:
            progress.checklist_state = data.checklist_state
        if data.completed and not was_already_complete:
            progress.completed_at = datetime.now(timezone.utc)
    else:
        progress = LessonProgress(
            user_id=current_user.id,
            lesson_id=lesson_id,
            completed=data.completed,
            checklist_state=data.checklist_state or {},
            completed_at=datetime.now(timezone.utc) if data.completed else None,
        )
        db.add(progress)

    db.commit()

    # Award points if newly completed
    result = {"status": "updated"}
    if data.completed and not was_already_complete:
        update_streak(db, current_user)
        points_result = award_points(db, current_user, lesson.points_reward)
        new_badges = check_and_award_badges(db, current_user)
        result.update(points_result)
        result["new_badges"] = [{"name": b.name, "icon": b.icon} for b in new_badges]

    return result
