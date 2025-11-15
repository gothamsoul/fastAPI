import psycopg2
import time

from fastapi import FastAPI, Response, status, HTTPException, Depends
from fastapi.params import Body
from psycopg2.extras import RealDictCursor
from pydantic import BaseModel
from random import randrange
from requests import get
from typing import Optional, List

.
from .database import engine, get_db
from .routers import post, user, auth
from . import models, schemas, utils


models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# PERSISTENT DATABASE CONNECTION ATTEMPT
while True:
    try:
        conn = psycopg2.connect(
            host='localhost',
            database='fastAPI',
            user='postgres',
            password='Aless@0529',
            cursor_factory=RealDictCursor
        )
        cursor = conn.cursor()
        print("✅ Database connection was successful!")
        break
    except Exception as error:
        print("❌ Connecting to database failed")
        print("Error:", error)
        time.sleep(2.5)

my_posts = [{"title": "title of test_post 1", "content": "content of test_post 1", "id": 1},
            {"title": "favorite foods", "content": "i like pizza", "id": 2}]

def find_post(id):
    for p in my_posts:
        if p['id'] == id:
            return p
        
def find_index_post(id):
    for i, p in enumerate(my_posts):
        if p['id'] == id:
            return i


app.include_router(post.router)
app.include_router(user.router)
app.include_router(auth.router)


@app.get("/")
def root():
    return {"message": "Hello World"}






































# from sqlalchemy.exc import IntegrityError

# @app.post("/users", status_code=status.HTTP_201_CREATED, response_model=schemas.UserResponse)
# def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
#     new_user = models.User(**user.dict())
#     db.add(new_user)
#     try:
#         db.commit()
#         db.refresh(new_user)
#     except IntegrityError:
#         db.rollback()
#         raise HTTPException(
#             status_code=status.HTTP_400_BAD_REQUEST,
#             detail="Email already registered"
#         )
#     return new_user

    