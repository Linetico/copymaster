from fastapi import FastAPI, Request, Depends, HTTPException, status, Form, Cookie
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import models, crud, schemas, auth, ai_client
from database import SessionLocal, engine
from dotenv import load_dotenv
load_dotenv()
models.Base.metadata.create_all(bind=engine)
app = FastAPI(title='CopyMaster')
templates = Jinja2Templates(directory='copymaster/templates')
app.mount('/static', StaticFiles(directory='copymaster/static'), name='static')
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
@app.get('/', response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse('index.html', {'request': request})
@app.get('/register', response_class=HTMLResponse)
def register_page(request: Request):
    return templates.TemplateResponse('register.html', {'request': request})
@app.post('/register')
def register(username: str = Form(...), email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=email)
    if user:
        raise HTTPException(status_code=400, detail='Email já cadastrado')
    new_user = crud.create_user(db, username=username, email=email, password=password)
    response = RedirectResponse(url='/login', status_code=status.HTTP_302_FOUND)
    return response
@app.get('/login', response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse('login.html', {'request': request})
@app.post('/login')
def login(request: Request, email: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = crud.authenticate_user(db, email=email, password=password)
    if not user:
        return templates.TemplateResponse('login.html', {'request': request, 'error': 'Credenciais inválidas'})
    token = auth.create_access_token({'sub': str(user.id)})
    redirect = RedirectResponse(url='/dashboard', status_code=status.HTTP_302_FOUND)
    redirect.set_cookie('Authorization', f'Bearer {token}', httponly=True)
    return redirect
def get_current_user_from_cookie(Authorization: str = Cookie(None), db: Session = Depends(get_db)):
    if not Authorization:
        raise HTTPException(status_code=401, detail='Não autenticado')
    scheme, _, token = Authorization.partition(' ')
    if not token:
        raise HTTPException(status_code=401, detail='Token ausente')
    payload = auth.verify_token(token)
    user = crud.get_user(db, int(payload.get('sub')))
    if not user:
        raise HTTPException(status_code=401, detail='Usuário não encontrado')
    return user
@app.get('/dashboard', response_class=HTMLResponse)
def dashboard(request: Request, user: models.User = Depends(get_current_user_from_cookie), db: Session = Depends(get_db)):
    copies = crud.get_copies_by_user(db, user.id)
    return templates.TemplateResponse('dashboard.html', {'request': request, 'user': user, 'copies': copies})
@app.post('/api/generate', response_model=schemas.CopyOut)
def generate_copy(payload: schemas.GenerateRequest, user: models.User = Depends(get_current_user_from_cookie), db: Session = Depends(get_db)):
    prompt_text = ai_client.build_prompt(payload)
    generated = ai_client.generate_copy(prompt_text)
    copy_obj = crud.create_copy(db, user_id=user.id, prompt=payload.dict(), result=generated, type=payload.type)
    crud.log_usage(db, user.id, 'generate_copy', {'length': payload.length})
    return copy_obj
@app.get('/logout')
def logout():
    response = RedirectResponse(url='/', status_code=status.HTTP_302_FOUND)
    response.delete_cookie('Authorization')
    return response
