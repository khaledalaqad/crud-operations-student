
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from .models import Student

async def create_student(db: AsyncSession, name: str, grade: int):
    new_student = Student(name=name, grade=grade)
    db.add(new_student)
    await db.commit()
    await db.refresh(new_student)
    return new_student

async def get_all_students(db: AsyncSession):
    result = await db.execute(select(Student))
    return result.scalars().all()

async def update_student(db: AsyncSession, student_id: int, name: str, grade: int):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if student:
        student.name = name
        student.grade = grade
        await db.commit()
        await db.refresh(student)
        return student
    return None

async def delete_student(db: AsyncSession, student_id: int):
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if student:
        await db.delete(student)
        await db.commit()
        return True
    return False
