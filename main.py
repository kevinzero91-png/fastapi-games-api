from fastapi import FastAPI, Path, Query, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.security import HTTPBearer
from fastapi.encoders import jsonable_encoder
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional
import jwt

from user_jwt import createToken, validateToken
from bd.database import Session, engine, Base
from models.game import Game as ModelGame

app = FastAPI(
    title='API de Videojuegos',
    description='API REST para gestionar un catálogo de videojuegos con FastAPI, JWT y SQLAlchemy',
    version='1.0.0'
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

class BearerJWT(HTTPBearer):
    async def __call__(self, request: Request):
        auth = await super().__call__(request)
        try:
            data = validateToken(auth.credentials)
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=403, detail='Token inválido o alterado')
        if data.get('email') != 'kevinzero91@gmail.com':
            raise HTTPException(status_code=403, detail='Credenciales incorrectas')

class User(BaseModel):
    email: str
    password: str

class Game(BaseModel):
    id: Optional[int] = None
    title: str = Field(default='Nombre del videojuego', min_length=3, max_length=60)
    description: str = Field(default='Descripción breve del videojuego', min_length=15, max_length=120)
    release_year: int = Field(default=2024, ge=1970, le=2030)
    rating: float = Field(default=9.0, ge=1, le=10)
    genre: str = Field(default='Acción', min_length=3, max_length=25)
    platform: str = Field(default='PC', min_length=2, max_length=30)
    image_url: Optional[str] = Field(default='', max_length=500)

@app.post('/login', tags=['authentication'])
def login(user: User):
    if user.email == 'kevinzero91@gmail.com' and user.password == '123':
        token: str = createToken(user.model_dump())
        return JSONResponse(status_code=200, content=token)
    raise HTTPException(status_code=401, detail='Credenciales inválidas')

@app.get("/", tags=['inicio'])
def read_root():
    return HTMLResponse('<h2>API de Videojuegos activa!</h2>')

@app.get('/games', tags=['Games'], status_code=200, dependencies=[Depends(BearerJWT())])
def get_games():
    db = Session()
    try:
        data = db.query(ModelGame).all()
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()

@app.get('/games/{id}', tags=['Games'], status_code=200)
def get_game(id: int = Path(ge=1, le=1000)):
    db = Session()
    try:
        data = db.query(ModelGame).filter(ModelGame.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Videojuego no encontrado'})
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()

@app.get('/games/', tags=['Games'], status_code=200)
def get_games_by_genre(genre: str = Query(min_length=3, max_length=25)):
    db = Session()
    try:
        data = db.query(ModelGame).filter(ModelGame.genre.ilike(genre)).all()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'No se encontraron videojuegos en este género'})
        return JSONResponse(status_code=200, content=jsonable_encoder(data))
    finally:
        db.close()

@app.post('/games', tags=['Games'], status_code=201)
def create_game(game: Game):
    db = Session()
    try:
        new_game = ModelGame(**game.model_dump())
        db.add(new_game)
        db.commit()
        db.refresh(new_game)
        return JSONResponse(
            status_code=201,
            content={'message': 'Se ha registrado un nuevo videojuego', 'game': jsonable_encoder(new_game)}
        )
    finally:
        db.close()

@app.put('/games/{id}', tags=['Games'], status_code=200)
def update_game(id: int, game: Game):
    db = Session()
    try:
        data = db.query(ModelGame).filter(ModelGame.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Videojuego no encontrado'})
        data.title = game.title
        data.description = game.description
        data.release_year = game.release_year
        data.rating = game.rating
        data.genre = game.genre
        data.platform = game.platform
        data.image_url = game.image_url
        db.commit()
        return JSONResponse(status_code=200, content={'message': 'Se ha modificado el videojuego'})
    finally:
        db.close()

@app.delete('/games/{id}', tags=['Games'], status_code=200)
def delete_game(id: int):
    db = Session()
    try:
        data = db.query(ModelGame).filter(ModelGame.id == id).first()
        if not data:
            return JSONResponse(status_code=404, content={'message': 'Videojuego no encontrado'})
        db.delete(data)
        db.commit()
        return JSONResponse(status_code=200, content={'message': 'Se ha eliminado el videojuego'})
    finally:
        db.close()