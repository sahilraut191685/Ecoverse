"""
EcoVerse - Quiz Routes
List quizzes, take quiz, submit answers, get results.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user
from app.models.models import User, Quiz, QuizQuestion, QuizAttempt, LessonProgress
from app.schemas import QuizResponse, QuizQuestionResponse, QuizSubmitRequest, QuizResultResponse
from app.eco_points import calculate_quiz_points, award_points, update_streak, check_and_award_badges

router = APIRouter(prefix="/api/quizzes", tags=["Quizzes"])


@router.get("/", response_model=list[QuizResponse])
def list_quizzes(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    quizzes = db.query(Quiz).all()

    # Check which lessons are completed (quiz unlock status)
    completed_lessons = set()
    user_progress = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id,
        LessonProgress.completed == True,
    ).all()
    for p in user_progress:
        completed_lessons.add(p.lesson_id)

    result = []
    for quiz in quizzes:
        qr = QuizResponse(
            id=quiz.id,
            lesson_id=quiz.lesson_id,
            title=quiz.title,
            description=quiz.description,
            time_limit_seconds=quiz.time_limit_seconds,
            points_reward=quiz.points_reward,
            questions=[],  # Don't include questions in listing
            is_unlocked=quiz.lesson_id in completed_lessons,
        )
        result.append(qr)

    return result


@router.get("/{quiz_id}", response_model=QuizResponse)
def get_quiz(quiz_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    # Check if lesson is completed
    progress = db.query(LessonProgress).filter(
        LessonProgress.user_id == current_user.id,
        LessonProgress.lesson_id == quiz.lesson_id,
        LessonProgress.completed == True,
    ).first()

    is_unlocked = progress is not None

    if not is_unlocked:
        raise HTTPException(status_code=403, detail="Complete the lesson first to unlock this quiz")

    questions = [
        QuizQuestionResponse.model_validate(q) for q in quiz.questions
    ]

    return QuizResponse(
        id=quiz.id,
        lesson_id=quiz.lesson_id,
        title=quiz.title,
        description=quiz.description,
        time_limit_seconds=quiz.time_limit_seconds,
        points_reward=quiz.points_reward,
        questions=questions,
        is_unlocked=True,
    )


@router.post("/{quiz_id}/submit", response_model=QuizResultResponse)
def submit_quiz(
    quiz_id: int,
    data: QuizSubmitRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    quiz = db.query(Quiz).filter(Quiz.id == quiz_id).first()
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    # Grade the quiz
    questions = quiz.questions
    correct_answers = {}
    score = 0

    for q in questions:
        correct_answers[str(q.id)] = q.correct_option
        submitted_answer = data.answers.get(str(q.id), "")
        if submitted_answer.lower() == q.correct_option.lower():
            score += 1

    total = len(questions)
    points_earned = calculate_quiz_points(score, total, quiz.points_reward)

    # Save attempt
    attempt = QuizAttempt(
        user_id=current_user.id,
        quiz_id=quiz_id,
        score=score,
        total_questions=total,
        answers=data.answers,
        points_earned=points_earned,
    )
    db.add(attempt)
    db.commit()

    # Award points
    update_streak(db, current_user)
    award_points(db, current_user, points_earned)
    check_and_award_badges(db, current_user)

    return QuizResultResponse(
        score=score,
        total_questions=total,
        points_earned=points_earned,
        correct_answers=correct_answers,
        passed=score >= (total * 0.6),
    )
