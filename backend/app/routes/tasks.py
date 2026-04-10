"""
EcoVerse - Task & NGO Integration Hub Routes (CRITICAL)
Eco-challenges, NGO events, proof upload, verification system.
"""
import os
import uuid
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_user, get_current_ngo_or_admin
from app.config import UPLOAD_DIR
from app.models.models import (
    User, Task, TaskSubmission, TaskCategory,
    SubmissionStatus, UserRole,
)
from app.schemas import (
    TaskResponse, TaskCreateRequest, SubmissionResponse, VerifySubmissionRequest,
)
from app.eco_points import (
    calculate_task_points, award_points, update_streak, check_and_award_badges,
)

router = APIRouter(prefix="/api/tasks", tags=["Tasks & NGO Hub"])


# ─── List Tasks ──────────────────────────────────────────
@router.get("/", response_model=list[TaskResponse])
def list_tasks(
    category: Optional[str] = None,
    city: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    query = db.query(Task).filter(Task.is_active == True)

    if category:
        query = query.filter(Task.category == category)
    if city:
        query = query.filter(Task.city.ilike(f"%{city}%"))
    elif current_user.city:
        # Auto-filter by user's city (geofencing) — only for NGO events
        pass  # Show all challenges but filter NGO events by city

    tasks = query.order_by(Task.created_at.desc()).all()

    # Check submission status for current user
    user_submissions = {}
    subs = db.query(TaskSubmission).filter(TaskSubmission.user_id == current_user.id).all()
    for s in subs:
        user_submissions[s.task_id] = s.status.value if hasattr(s.status, "value") else s.status

    result = []
    for task in tasks:
        # Get NGO name if it's an NGO event
        ngo_name = None
        if task.ngo_id:
            ngo = db.query(User).filter(User.id == task.ngo_id).first()
            ngo_name = ngo.organization_name if ngo else None

        tr = TaskResponse(
            id=task.id,
            title=task.title,
            description=task.description,
            instructions=task.instructions,
            materials_needed=task.materials_needed or [],
            category=task.category.value if hasattr(task.category, "value") else task.category,
            difficulty=task.difficulty.value if hasattr(task.difficulty, "value") else task.difficulty,
            base_points=task.base_points,
            emoji_icon=task.emoji_icon,
            city=task.city,
            location=task.location,
            event_date=task.event_date,
            deadline=task.deadline,
            is_active=task.is_active,
            is_monthly=task.is_monthly,
            ngo_name=ngo_name,
            submission_status=user_submissions.get(task.id),
        )
        result.append(tr)

    return result


# ─── Get Task Detail ─────────────────────────────────────
@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    sub = db.query(TaskSubmission).filter(
        TaskSubmission.user_id == current_user.id,
        TaskSubmission.task_id == task_id,
    ).first()

    ngo_name = None
    if task.ngo_id:
        ngo = db.query(User).filter(User.id == task.ngo_id).first()
        ngo_name = ngo.organization_name if ngo else None

    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        instructions=task.instructions,
        materials_needed=task.materials_needed or [],
        category=task.category.value if hasattr(task.category, "value") else task.category,
        difficulty=task.difficulty.value if hasattr(task.difficulty, "value") else task.difficulty,
        base_points=task.base_points,
        emoji_icon=task.emoji_icon,
        city=task.city,
        location=task.location,
        event_date=task.event_date,
        deadline=task.deadline,
        is_active=task.is_active,
        is_monthly=task.is_monthly,
        ngo_name=ngo_name,
        submission_status=sub.status.value if sub and hasattr(sub.status, "value") else (sub.status if sub else None),
    )


# ─── Submit Proof (Image/Video Upload) ───────────────────
@router.post("/{task_id}/submit", response_model=SubmissionResponse)
async def submit_task_proof(
    task_id: int,
    description: str = Form(default=""),
    proof_image: Optional[UploadFile] = File(default=None),
    proof_video: Optional[UploadFile] = File(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    # Check for existing pending submission
    existing = db.query(TaskSubmission).filter(
        TaskSubmission.user_id == current_user.id,
        TaskSubmission.task_id == task_id,
        TaskSubmission.status == SubmissionStatus.PENDING,
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="You already have a pending submission for this task")

    image_url = None
    video_url = None

    # Handle image upload
    if proof_image:
        allowed_image = ["image/jpeg", "image/png", "image/webp"]
        if proof_image.content_type not in allowed_image:
            raise HTTPException(status_code=400, detail="Image must be JPEG, PNG, or WebP")
        ext = proof_image.filename.split(".")[-1] if proof_image.filename else "jpg"
        filename = f"{uuid.uuid4()}.{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        content = await proof_image.read()
        with open(filepath, "wb") as f:
            f.write(content)
        image_url = f"/uploads/{filename}"

    # Handle video upload
    if proof_video:
        allowed_video = ["video/mp4", "video/webm"]
        if proof_video.content_type not in allowed_video:
            raise HTTPException(status_code=400, detail="Video must be MP4 or WebM")
        ext = proof_video.filename.split(".")[-1] if proof_video.filename else "mp4"
        filename = f"{uuid.uuid4()}.{ext}"
        filepath = os.path.join(UPLOAD_DIR, filename)
        content = await proof_video.read()
        with open(filepath, "wb") as f:
            f.write(content)
        video_url = f"/uploads/{filename}"

    if not image_url and not video_url:
        raise HTTPException(status_code=400, detail="Please upload at least one image or video as proof")

    submission = TaskSubmission(
        user_id=current_user.id,
        task_id=task_id,
        proof_image_url=image_url,
        proof_video_url=video_url,
        description=description,
        status=SubmissionStatus.PENDING,
    )
    db.add(submission)
    db.commit()
    db.refresh(submission)

    return SubmissionResponse(
        id=submission.id,
        user_id=submission.user_id,
        task_id=submission.task_id,
        proof_image_url=submission.proof_image_url,
        proof_video_url=submission.proof_video_url,
        description=submission.description,
        status="pending",
        is_ngo_verified=False,
        points_awarded=0,
        submitted_at=submission.submitted_at,
    )


# ─── NGO: Create Task / Push Event ──────────────────────
@router.post("/create", response_model=TaskResponse)
def create_task(
    data: TaskCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ngo_or_admin),
):
    task = Task(
        title=data.title,
        description=data.description,
        instructions=data.instructions,
        materials_needed=data.materials_needed,
        category=data.category,
        difficulty=data.difficulty,
        base_points=data.base_points,
        emoji_icon=data.emoji_icon,
        ngo_id=current_user.id,
        city=data.city or current_user.city,
        location=data.location,
        event_date=data.event_date,
        deadline=data.deadline,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    return TaskResponse(
        id=task.id,
        title=task.title,
        description=task.description,
        instructions=task.instructions,
        materials_needed=task.materials_needed or [],
        category=task.category.value if hasattr(task.category, "value") else task.category,
        difficulty=task.difficulty.value if hasattr(task.difficulty, "value") else task.difficulty,
        base_points=task.base_points,
        emoji_icon=task.emoji_icon,
        city=task.city,
        location=task.location,
        event_date=task.event_date,
        deadline=task.deadline,
        is_active=task.is_active,
        is_monthly=task.is_monthly,
        ngo_name=current_user.organization_name,
    )


# ─── NGO: Get Pending Submissions ───────────────────────
@router.get("/submissions/pending", response_model=list[SubmissionResponse])
def get_pending_submissions(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ngo_or_admin),
):
    query = db.query(TaskSubmission).filter(TaskSubmission.status == SubmissionStatus.PENDING)

    # NGOs only see submissions for their tasks
    if current_user.role == UserRole.NGO:
        ngo_task_ids = [t.id for t in db.query(Task).filter(Task.ngo_id == current_user.id).all()]
        # Also include unassigned eco-challenges
        all_task_ids = ngo_task_ids + [
            t.id for t in db.query(Task).filter(Task.ngo_id == None).all()
        ]
        query = query.filter(TaskSubmission.task_id.in_(all_task_ids))

    submissions = query.order_by(TaskSubmission.submitted_at.desc()).all()

    result = []
    for sub in submissions:
        student = db.query(User).filter(User.id == sub.user_id).first()
        task = db.query(Task).filter(Task.id == sub.task_id).first()
        result.append(SubmissionResponse(
            id=sub.id,
            user_id=sub.user_id,
            task_id=sub.task_id,
            proof_image_url=sub.proof_image_url,
            proof_video_url=sub.proof_video_url,
            description=sub.description,
            status=sub.status.value if hasattr(sub.status, "value") else sub.status,
            is_ngo_verified=sub.is_ngo_verified,
            points_awarded=sub.points_awarded,
            submitted_at=sub.submitted_at,
            student_name=student.full_name if student else None,
            task_title=task.title if task else None,
        ))

    return result


# ─── NGO: Verify Submission ─────────────────────────────
@router.post("/submissions/{submission_id}/verify")
def verify_submission(
    submission_id: int,
    data: VerifySubmissionRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_ngo_or_admin),
):
    submission = db.query(TaskSubmission).filter(TaskSubmission.id == submission_id).first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    if submission.status != SubmissionStatus.PENDING:
        raise HTTPException(status_code=400, detail="This submission has already been reviewed")

    task = db.query(Task).filter(Task.id == submission.task_id).first()
    student = db.query(User).filter(User.id == submission.user_id).first()

    if data.status == "approved":
        submission.status = SubmissionStatus.APPROVED
        submission.is_ngo_verified = True
        submission.verified_by = current_user.id
        submission.verified_at = datetime.now(timezone.utc)
        submission.verifier_comment = data.comment

        # Calculate points with NGO 2x multiplier
        difficulty = task.difficulty.value if hasattr(task.difficulty, "value") else task.difficulty
        points = calculate_task_points(
            base_points=task.base_points,
            difficulty=difficulty,
            is_ngo_verified=True,
            streak_days=student.streak_days,
        )
        submission.points_awarded = points

        db.commit()

        # Award points to student
        update_streak(db, student)
        points_result = award_points(db, student, points)
        new_badges = check_and_award_badges(db, student)

        return {
            "status": "approved",
            "points_awarded": points,
            "student_name": student.full_name,
            "message": f"Submission approved! {student.full_name} earned {points} eco-points (2x NGO bonus).",
            "new_badges": [{"name": b.name, "icon": b.icon} for b in new_badges],
        }

    elif data.status == "rejected":
        submission.status = SubmissionStatus.REJECTED
        submission.verified_by = current_user.id
        submission.verified_at = datetime.now(timezone.utc)
        submission.verifier_comment = data.comment
        db.commit()

        return {
            "status": "rejected",
            "message": f"Submission rejected with feedback: {data.comment or 'No comment'}",
        }

    else:
        raise HTTPException(status_code=400, detail="Status must be 'approved' or 'rejected'")
