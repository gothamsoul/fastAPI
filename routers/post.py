from fastapi import FastAPI, Response, status, HTTPException, Depends, APIRouter
from sqlalchemy.orm import Session
from typing import List

from ..database import get_db
from .. import models, schemas, oauth2

router = APIRouter(prefix="/posts",
                   tags=['Posts'])


# CREATE
@router.post("/", status_code=status.HTTP_201_CREATED, response_model=schemas.PostResponse)
def create_posts(post: schemas.PostCreate, db: Session = Depends(get_db),
                 current_user: int = Depends(oauth2.get_current_user)):
    # print(current_user.email)
    # print(current_user.id)                                                                                                    
    print(post.model_dump())                                                     # BaseModel.dict deprecated
    new_post = models.Post(owner_id=current_user.id, **post.model_dump())
    db.add(new_post)
    db.commit()
    db.refresh(new_post)
    return new_post

# READ {ALL}
@router.get("/", response_model=List[schemas.PostResponse])
def get_post(db: Session = Depends(get_db),
             current_user: int = Depends(oauth2.get_current_user)):
    
    # Social Media Type All Access
    # posts = db.query(models.Post).all()
    
    # Filtered Access
    posts = db.query(models.Post).filter(models.Post.owner_id == current_user.id).all()
    
    return posts

# READ {Specific ID}
@router.get("/{id}", response_model=schemas.PostResponse)
def get_post(id: int, db: Session = Depends(get_db),
            current_user: int = Depends(oauth2.get_current_user)):
    post = db.query(models.Post).filter(models.Post.id == id).first()
    print(post)
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id: {id} not found")
    return post

# UPDATE
@router.put("/{id}", response_model=schemas.PostResponse)
def update_post(id: int, updated_post: schemas.PostCreate, db: Session = Depends(get_db),
                current_user: int = Depends(oauth2.get_current_user)):
              # current_user: models.User = Depends(oauth2.get_current_user)):

    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()

    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"post with id: {id} does not exist")
    
    if int(post.owner_id) != int(current_user.id):                                # Explicit Type Casting
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform restricted action")
    
    post_query.update(updated_post.model_dump(), synchronize_session=False)        # BaseModel.dict deprecated
    db.commit()

    return post_query.first()

# DELETE
@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int, db: Session = Depends(get_db),
                current_user: int = Depends(oauth2.get_current_user)):
              # current_user: models.User = Depends(oauth2.get_current_user)):

    post_query = db.query(models.Post).filter(models.Post.id == id)
    post = post_query.first()

    if post is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail=f"Post with id {id} does not exist")
    
    if int(post.owner_id) != int(current_user.id):                                # Explicit Type Casting
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                            detail="Not authorized to perform restricted action")

    post_query.delete(synchronize_session=False)
    db.commit()
    
    return Response(status_code=status.HTTP_204_NO_CONTENT)


# @router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
# def delete_post(id: int, db: Session = Depends(get_db),
#                 current_user: models.User = Depends(oauth2.get_current_user)):

#     post = db.query(models.Post).filter(models.Post.id == id).first()

#     if post is None:
#         print("Post not found")
#         raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
#                             detail=f"Post with id {id} does not exist")

#     print(f"Post owner_id: {post.owner_id}, Current user id: {current_user.id}")
#     if int(post.owner_id) != int(current_user.id):
#         print("Ownership mismatch — raising 403")
#         raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
#                             detail="Not authorized to perform restricted action")

#     try:
#         print("Attempting delete...")
#         db.delete(post)
#         db.commit()
#         print("Delete committed")
#     except Exception as e:
#         print(f"Delete failed: {e}")
#         raise HTTPException(status_code=500, detail="Internal delete error")

#     return Response(status_code=status.HTTP_204_NO_CONTENT)
