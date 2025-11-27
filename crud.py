from sqlalchemy.orm import Session
import models
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')
def get_user(db: Session, user_id: int):
    return db.query(models.User).filter(models.User.id == user_id).first()
def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()
def create_user(db: Session, username: str, email: str, password: str):
    hashed = pwd_context.hash(password)
    user = models.User(username=username, email=email, hashed_password=hashed)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
def authenticate_user(db: Session, email: str, password: str):
    user = get_user_by_email(db, email=email)
    if not user:
        return None
    if not pwd_context.verify(password, user.hashed_password):
        return None
    return user
def create_copy(db: Session, user_id: int, prompt: dict, result: str, type: str):
    copy = models.Copy(user_id=user_id, prompt=prompt, result=result, type=type)
    db.add(copy)
    db.commit()
    db.refresh(copy)
    return copy
def get_copies_by_user(db: Session, user_id: int):
    return db.query(models.Copy).filter(models.Copy.user_id == user_id).order_by(models.Copy.created_at.desc()).all()
def log_usage(db: Session, user_id: int, action: str, meta: dict = None):
    log = models.UsageLog(user_id=user_id, action=action, meta=meta or {})
    db.add(log)
    db.commit()
