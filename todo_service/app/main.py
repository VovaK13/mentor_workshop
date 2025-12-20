from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
from . import models, database
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="TODO Service", version="1.0.0")

class TodoCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False

class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None

class TodoResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True
        json_encoders = {
            datetime: lambda v: v.isoformat() if v else None
        }

# Создание задачи
@app.post("/items", response_model=TodoResponse)
def create_todo_item(item: TodoCreate, db: Session = Depends(get_db)):
    db_item = models.TodoItem(**item.dict())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    return db_item

# Получение всех задач
@app.get("/items", response_model=List[TodoResponse])
def read_all_todo_items(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    items = db.query(models.TodoItem).offset(skip).limit(limit).all()
    return items

# Получение задачи по ID
@app.get("/items/{item_id}", response_model=TodoResponse)
def read_todo_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

# Обновление задачи
@app.put("/items/{item_id}", response_model=TodoResponse)
def update_todo_item(item_id: int, item_update: TodoUpdate, db: Session = Depends(get_db)):
    db_item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    
    update_data = item_update.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_item, key, value)
    
    db.commit()
    db.refresh(db_item)
    return db_item

# Удаление задачи
@app.delete("/items/{item_id}")
def delete_todo_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(models.TodoItem).filter(models.TodoItem.id == item_id).first()
    if db_item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    
    db.delete(db_item)
    db.commit()
    return {"message": "Item deleted successfully"}