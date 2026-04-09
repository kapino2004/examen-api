from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import SQLModel, Field, Session, create_engine, select
from pydantic import BaseModel

# 1)Conexión a la base de datos (SQLite)
engine = create_engine("sqlite:///./database.db", connect_args={"check_same_thread": False})

# 2)Modelo de la tabla usuarios
class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    username: str = Field(unique=True)
    password: str
    email: str | None = None
    is_active: bool = True

#Modelos auxiliares para recibir datos sin exponer el ID
class LoginData(BaseModel):
    username: str
    password: str

class UpdateData(BaseModel):
    username: str | None = None
    email: str | None = None
    is_active: bool | None = None

app = FastAPI()

# 3)Cree la base de datos y el usuario de prueba para empezar
@app.on_event("startup")
def iniciar_db():
    SQLModel.metadata.create_all(engine)
    with Session(engine) as db:
        admin = db.exec(select(User).where(User.username == "admin")).first()
        if not admin:
            # Clave de 3 letras para probar el ataque rápido
            nuevo = User(username="admin", password="eco", email="admin@uide.edu.ec")
            db.add(nuevo)
            db.commit()

def get_db():
    with Session(engine) as db:
        yield db

# --- ENDPOINTS CRUD ---

@app.post("/users")
def crear_usuario(user: User, db: Session = Depends(get_db)):
    # Validamos que el usuario no exista
    existente = db.exec(select(User).where(User.username == user.username)).first()
    if existente:
        raise HTTPException(status_code=400, detail="El usuario ya existe")
    
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"mensaje": "Usuario creado", "datos": user}

@app.get("/users")
def listar_usuarios(db: Session = Depends(get_db)):
    return db.exec(select(User)).all()

@app.get("/users/{id}")
def obtener_usuario(id: int, db: Session = Depends(get_db)):
    usuario = db.get(User, id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuario

@app.put("/users/{id}")
def actualizar_usuario(id: int, datos: UpdateData, db: Session = Depends(get_db)):
    usuario = db.get(User, id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    if datos.username is not None:
        usuario.username = datos.username
    if datos.email is not None:
        usuario.email = datos.email
    if datos.is_active is not None:
        usuario.is_active = datos.is_active
        
    db.commit()
    db.refresh(usuario)
    return {"mensaje": "Actualizado", "datos": usuario}

@app.delete("/users/{id}")
def borrar_usuario(id: int, db: Session = Depends(get_db)):
    usuario = db.get(User, id)
    if not usuario:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    db.delete(usuario)
    db.commit()
    return {"mensaje": "Usuario eliminado"}

# --- ENDPOINT DE LOGIN (OBJETIVO DEL ATAQUE) ---

@app.post("/login")
def login(datos: LoginData, db: Session = Depends(get_db)):
    usuario = db.exec(select(User).where(User.username == datos.username)).first()
    
    if not usuario or usuario.password != datos.password:
        raise HTTPException(status_code=401, detail="Login fallido")
        
    return {"mensaje": "Login exitoso"}