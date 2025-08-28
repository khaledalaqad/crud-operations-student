
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db, Base, engine
from app import crud

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class StudentSchema(BaseModel):
    name: str
    grade: int

class StudentOut(StudentSchema):
    id: int
    class Config:
        orm_mode = True

@app.on_event("startup")
async def startup():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

@app.get("/students", response_model=list[StudentOut])
async def read_students(db: AsyncSession = Depends(get_db)):
    return await crud.get_all_students(db)

@app.post("/students", response_model=StudentOut)
async def create_student(student: StudentSchema, db: AsyncSession = Depends(get_db)):
    return await crud.create_student(db, student.name, student.grade)

@app.put("/students/{student_id}", response_model=StudentOut)
async def update_student(student_id: int, student: StudentSchema, db: AsyncSession = Depends(get_db)):
    updated = await crud.update_student(db, student_id, student.name, student.grade)
    if not updated:
        raise HTTPException(status_code=404, detail="Student not found")
    return updated

@app.delete("/students/{student_id}")
async def delete_student(student_id: int, db: AsyncSession = Depends(get_db)):
    deleted = await crud.delete_student(db, student_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted"}
