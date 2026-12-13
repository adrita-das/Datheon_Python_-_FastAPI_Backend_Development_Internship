from contextlib import asynccontextmanager
from typing import Annotated
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from src.auth.routes import router as auth_router
from src.auth.security import get_current_user, require_admin, seed_admin
from src.database import Base, engine, get_db
from src.models import Book, User
from src.auth.schemas import BookCreate, BookOut, BookDetail
from fastapi import BackgroundTasks
from src.notify import notify_new_book
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from slowapi.errors import RateLimitExceeded
from src.limit import limiter


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_admin()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(auth_router)


async def rate_limit_handler(request: Request , exc: Exception) -> JSONResponse:
    return JSONResponse(
        status_code = 429,
        content={"detail": "Too many requests. Please try again later."},
    )

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_handler)


async def get_book_or_404(db: AsyncSession, book_id: int) -> Book:
    result = await db.execute(
        select(Book).options(selectinload(Book.owner)).where(Book.id == book_id)
    )
    book = result.scalar_one_or_none()
    if book is None:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.get("/")
async def read():
    return {"message": "BookStore"}


@app.get("/books", response_model=list[BookDetail])
async def get_books(
    db: Annotated[AsyncSession, Depends(get_db)],
    title: str | None = None,
    max_price: float | None = Query(None, gt=0),
):
    query = select(Book).options(selectinload(Book.owner))
    if title:
        query = query.where(Book.book_title.ilike(f"%{title}%"))
    if max_price is not None:
        query = query.where(Book.price <= max_price)
    result = await db.execute(query)
    return result.scalars().all()


@app.get("/books/{book_id}", response_model=BookDetail)
async def get_book(book_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    return await get_book_or_404(db, book_id)


@app.post("/books", response_model=BookOut, status_code=201)
async def add_book(
    data: BookCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_user)],
    background_task : BackgroundTasks,
):
    book = Book(**data.model_dump(), owner_id=current_user.id)
    db.add(book)
    await db.commit()
    await db.refresh(book)
    background_task.add_task(notify_new_book, book.book_title, current_user.username)
    return book


@app.put("/books/{book_id}", response_model=BookOut,
         dependencies=[Depends(require_admin)])
async def update_book(
    book_id: int,
    data: BookCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    book = await get_book_or_404(db, book_id)
    book.book_title = data.book_title
    book.quantity = data.quantity
    book.price = data.price
    await db.commit()
    await db.refresh(book)
    return book


@app.delete("/books/{book_id}", status_code=204,
            dependencies=[Depends(require_admin)])
async def delete_book(book_id: int, db: Annotated[AsyncSession, Depends(get_db)]):
    book = await get_book_or_404(db, book_id)
    await db.delete(book)
    await db.commit()      
   
    