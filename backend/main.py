import os
import secrets
import traceback
from services.gmail_service import fetch_gmail_messages
from fastapi import Request
from fastapi.responses import RedirectResponse
from starlette.middleware.sessions import SessionMiddleware
from services.gmail_service import send_gmail_message
from services.gmail_service import (
    create_oauth_flow,
    save_credentials,
    get_gmail_profile,
)
from graph.workflow import email_graph
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from uuid import UUID
from pydantic import BaseModel
from typing import Literal
from fastapi.middleware.cors import CORSMiddleware

from models.email import Email
from models.email_db import EmailDB
from database.connection import get_db

app = FastAPI(
    title="Support Mail Orchestrator",
    description="AI-powered email triage and response system",
    version="1.0.0"
)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET"),
    same_site="lax",
    https_only=False,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class StatusUpdate(BaseModel):
    status: str

class ReviewDecision(BaseModel):
    decision: Literal["approve", "reject"]


@app.get("/")
async def root():
    return {
        "application": "Support Mail Orchestrator",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.post("/emails")
async def receive_email(email: Email, db: Session = Depends(get_db)):

    db_email = EmailDB(**email.model_dump())

    db.add(db_email)
    db.commit()
    db.refresh(db_email)

    return {
        "message": "Email received successfully",
        "email": db_email
    }


@app.get("/emails")
async def get_emails(db: Session = Depends(get_db)):

    emails = (
        db.query(EmailDB)
        .order_by(
            EmailDB.received_at.desc(),
            EmailDB.id.desc()
        )
        .all()
    )

    return {
        "total": len(emails),
        "emails": emails
    }


@app.get("/emails/{email_id}")
async def get_email(email_id: UUID, db: Session = Depends(get_db)):

    email = db.query(EmailDB).filter(
        EmailDB.id == email_id
    ).first()

    if email is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    return email


@app.patch("/emails/{email_id}/status")
async def update_email_status(
    email_id: UUID,
    update: StatusUpdate,
    db: Session = Depends(get_db)
):

    email = db.query(EmailDB).filter(
        EmailDB.id == email_id
    ).first()

    if email is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    email.status = update.status

    db.commit()
    db.refresh(email)

    return {
        "message": "Status updated",
        "email": email
    }



@app.post("/emails/{email_id}/process")
def process_email(
    email_id: UUID,
    db: Session = Depends(get_db)
):
    # Find the email in PostgreSQL
    email = db.query(EmailDB).filter(
        EmailDB.id == email_id
    ).first()

    if email is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found"
        )

    try:
        # Prepare input for LangGraph
        initial_state = {
            "email_id": str(email.id),
            "sender": email.sender,
            "recipient": email.recipient,
            "subject": email.subject,
            "body": email.body,

            "category": None,
            "priority": None,
            "sentiment": None,
            "reasoning": None,

            "rag_queries": None,
            "retrieved_documents": None,
            "knowledge_collection": None,

            "draft_subject": None,
            "generated_email": None,

            "writer_messages": [],
            "proofreader_feedback": None,
            "sendable": None,

            "trials": 0,
            "requires_human_review": None
        }

        # Execute LangGraph workflow
        result = email_graph.invoke(initial_state)

        # Save AI results to PostgreSQL
        email.category = result.get("category")
        email.priority = result.get("priority")
        email.sentiment = result.get("sentiment")

        email.draft_subject = result.get("draft_subject")
        email.generated_email = result.get("generated_email")
        email.proofreader_feedback = result.get("proofreader_feedback")

        email.trials = result.get("trials", 0)
        email.sendable = result.get("sendable")
        email.requires_human_review = result.get("requires_human_review")
        email.retrieved_documents = result.get("retrieved_documents")

        # No automatic sending
        if email.requires_human_review:
            email.status = "pending_review"
        else:
            email.status = "ignored"

        db.commit()
        db.refresh(email)

        return {
            "message": "Email processed successfully",
            "email": email
        }

    except Exception as e:
        db.rollback()
        import traceback
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Email processing failed: {str(e)}"
        )
        


@app.patch("/emails/{email_id}/review")
def review_email(
    email_id: UUID,
    review: ReviewDecision,
    db: Session = Depends(get_db)
):
    email = db.query(EmailDB).filter(
        EmailDB.id == email_id
    ).first()

    if email is None:
        raise HTTPException(status_code=404, detail="Email not found")

    if email.status != "pending_review":
        raise HTTPException(
            status_code=400,
            detail="Email is not awaiting human review"
        )

    if review.decision == "reject":
        email.status = "rejected"
        email.requires_human_review = False
        db.commit()
        db.refresh(email)

        return {
            "message": "Email rejected successfully",
            "email": email
        }

    if not email.generated_email or not email.recipient:
        raise HTTPException(
            status_code=400,
            detail="Email draft or recipient is missing"
        )

    try:
        send_gmail_message(
            to=email.sender,
            subject=email.draft_subject or email.subject,
            body=email.generated_email
        )

        email.status = "sent"
        email.requires_human_review = False

        db.commit()
        db.refresh(email)

        return {
            "message": "Email approved and sent successfully",
            "email": email
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Email sending failed: {str(e)}"
        )


@app.delete("/emails/{email_id}")
def delete_email(email_id: UUID, db: Session = Depends(get_db)):
    email = db.query(EmailDB).filter(EmailDB.id == email_id).first()

    if email is None:
        raise HTTPException(status_code=404, detail="Email not found")

    db.delete(email)
    db.commit()

    return {
        "message": "Email deleted successfully",
        "id": str(email_id)
    }


@app.get("/auth/google")
def google_auth(request: Request):
    flow = create_oauth_flow()

    state = secrets.token_urlsafe(32)
    request.session["oauth_state"] = state

    authorization_url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
        state=state,
    )

    request.session["code_verifier"] = flow.code_verifier

    return RedirectResponse(authorization_url)


@app.get("/auth/google/callback")
def google_callback(request: Request):
    returned_state = request.query_params.get("state")
    saved_state = request.session.pop("oauth_state", None)
    code_verifier = request.session.pop("code_verifier", None)

    if not saved_state or returned_state != saved_state:
        raise HTTPException(
            status_code=400,
            detail="Invalid OAuth state. Please reconnect Gmail."
        )

    if request.query_params.get("error"):
        raise HTTPException(
            status_code=400,
            detail="Google authorization was denied."
        )

    try:
        flow = create_oauth_flow()
        flow.code_verifier = code_verifier

        flow.fetch_token(
            authorization_response=str(request.url)
        )

        save_credentials(flow.credentials)

        profile = get_gmail_profile()

        return {
            "message": "Gmail connected successfully",
            "email": profile.get("emailAddress"),
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Gmail authorization failed: {str(e)}"
        )

@app.get("/gmail/status")
def gmail_status():
    token_file = os.path.join(
        os.path.dirname(__file__),
        "token.json"
    )

    if not os.path.exists(token_file):
        return {
            "connected": False,
            "email": None
        }

    try:
        profile = get_gmail_profile()

        return {
            "connected": True,
            "email": profile.get("emailAddress")
        }

    except Exception:
        return {
            "connected": False,
            "email": None
        }


@app.post("/gmail/sync")
def sync_gmail(db: Session = Depends(get_db)):
    try:
        messages = fetch_gmail_messages(max_results=20)

        imported = 0
        skipped = 0

        for message in messages:
            existing = db.query(EmailDB).filter(
                EmailDB.gmail_message_id == message["gmail_message_id"]
            ).first()

            if existing:
             if not existing.body and message["body"]:
                existing.body = message["body"]
                imported += 1
             else:
                skipped += 1

             continue

            email = EmailDB(**message)
            db.add(email)
            imported += 1

        db.commit()

        return {
            "message": "Gmail sync completed",
            "imported": imported,
            "skipped_duplicates": skipped
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Gmail sync failed: {str(e)}"
        )