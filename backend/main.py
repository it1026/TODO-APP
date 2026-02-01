# backend/main.py
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db
from models import Tasks
from pydantic import BaseModel
from datetime import datetime

app = FastAPI()

# Vueの開発サーバーアクセス許可
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# タスク全件取得API
@app.get("/getTasks")
def read_tasks(db: Session = Depends(get_db)):
    tasks = db.query(Tasks).all()
    return tasks
              
# タスク登録API
class SetTask(BaseModel):
    task: str
    taskLimit: datetime

@app.post("/setTask")
def create_task(setTask: SetTask, db: Session = Depends(get_db)):
    # 現在時刻について他と平仄をあわせるためYYYY-MM-DD HH:MM:SS形式にフォーマット変換を行う
    new_task = Tasks(task=setTask.task, task_limit=setTask.taskLimit, create_date=datetime.now().strftime("%Y-%m-%d %H:%M"))
    db.add(new_task)
    db.commit()
    db.refresh(new_task)

# タスク削除API
class DeleteTask(BaseModel):
    task_id: int

@app.delete("/deleteTask/{task_id}")
def delete_task(task_id: int, db: Session = Depends(get_db)):
    target_task = db.query(Tasks).filter(Tasks.task_id == task_id).first()
    if target_task is None:
        raise HTTPException(status_code=404, detail="タスクが見つかりません")
    
    db.delete(target_task)
    db.commit()
    return {"message": "タスク削除が完了しました"}

# タスク完了日更新API
class UpdateCompleteDate(BaseModel):
    complete_date: datetime | None = None

@app.patch("/updateCompleteDate/{task_id}")
def update_complete_date(task_id: int, updateCompleteDate: UpdateCompleteDate, db: Session = Depends(get_db)):
    target = db.query(Tasks).filter(Tasks.task_id == task_id).first()
    if not target:
        raise HTTPException(status_code=404)
    
    if updateCompleteDate.complete_date is not None:
        target.complete_date = updateCompleteDate.complete_date.strftime("%Y-%m-%d %H:%M")
    else:
        target.complete_date = updateCompleteDate.complete_date
    db.commit()
    return {"message": "タスク完了日の更新が完了しました"}