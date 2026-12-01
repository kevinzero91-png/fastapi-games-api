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

def seed_games():
    db = Session()
    try:
        if db.query(ModelGame).count() == 0:
            initial_games = [
                ModelGame(
                    title="Sekiro: Shadows Die Twice",
                    description="Combate con katana y sigilo en el Japón feudal durante el periodo Sengoku.",
                    release_year=2019,
                    rating=9.5,
                    genre="Action RPG",
                    platform="PC / Consolas",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/814380/header.jpg"
                ),
                ModelGame(
                    title="Dark Souls III",
                    description="Enfrenta jefes colosales en un mundo decadente de fantasía oscura.",
                    release_year=2016,
                    rating=9.3,
                    genre="Action RPG",
                    platform="PC / Consolas",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/374320/header.jpg"
                ),
                ModelGame(
                    title="Baldur's Gate 3",
                    description="RPG por turnos basado en Dungeons & Dragons con decisiones profundas.",
                    release_year=2023,
                    rating=9.8,
                    genre="RPG",
                    platform="PC / Consolas",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1086940/header.jpg"
                ),
                ModelGame(
                    title="Resident Evil 4",
                    description="Leon S. Kennedy viaja a un remoto pueblo europeo en una misión de rescate.",
                    release_year=2023,
                    rating=9.4,
                    genre="Survival Horror",
                    platform="Multiplataforma",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/2050650/header.jpg"
                ),
                ModelGame(
                    title="God of War",
                    description="Kratos y su hijo Atreus emprenden un viaje por los reinos de la mitología nórdica.",
                    release_year=2018,
                    rating=9.6,
                    genre="Acción y Aventura",
                    platform="PC / PlayStation",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1593500/header.jpg"
                ),
                ModelGame(
                    title="Stardew Valley",
                    description="Restaura la granja de tu abuelo, cultiva y forma parte de un pueblo tranquilo.",
                    release_year=2016,
                    rating=9.7,
                    genre="Simulación",
                    platform="Multiplataforma",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/413150/header.jpg"
                ),
                ModelGame(
                    title="DOOM Eternal",
                    description="Acción frenética en primera persona contra hordas demoníacas por toda la Tierra.",
                    release_year=2020,
                    rating=9.1,
                    genre="Shooter",
                    platform="Multiplataforma",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/782330/header.jpg"
                ),
                ModelGame(
                    title="Persona 5 Royal",
                    description="Estudiantes de Tokio lideran a los Ladrones Fantasma en combates por turnos.",
                    release_year=2020,
                    rating=9.6,
                    genre="JRPG",
                    platform="Multiplataforma",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/1687950/header.jpg"
                ),
                ModelGame(
                    title="Celeste",
                    description="Plataformas de precisión donde acompañas a Madeline a escalar una montaña.",
                    release_year=2018,
                    rating=9.4,
                    genre="Plataformas",
                    platform="Multiplataforma",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/504230/header.jpg"
                ),
                ModelGame(
                    title="Monster Hunter: World",
                    description="Rastrea y caza monstruos gigantescos en ecosistemas vivos solo o en cooperativo.",
                    release_year=2018,
                    rating=9.0,
                    genre="Action RPG",
                    platform="PC / Consolas",
                    image_url="https://shared.akamai.steamstatic.com/store_item_assets/steam/apps/582010/header.jpg"
                ),
            ]
            db.add_all(initial_games)
            db.commit()
    finally:
        db.close()

seed_games()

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