from fastapi import Depends, FastAPI,HTTPException, Query
from src.auth.routes import router as auth_router
from src.auth.security import get_current_user, require_admin, seed_admin
from pydantic import BaseModel,Field
from typing import List
from contextlib import asynccontextmanager
from src.database import Base, engine
import src.models

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_admin()
    yield
        
app = FastAPI(lifespan= lifespan)
app.include_router(auth_router)

class Book(BaseModel):
    book_title:str = Field(min_length =1, max_length=200)
    quantity:int = Field(ge =0, le =1000)
    price:float = Field(gt = 0)
    
class BookStore(Book):
    id : int    
    
books: List[BookStore] = []
next_id = 1

def find_book(book_id:int) -> int:
    for index, book in enumerate(books):
        if book.id == book_id:
            return index
    raise HTTPException(status_code= 404, detail = "Book not Found") 


# ------------------ get the app ----------------------------# 

@app.get("/")
async def read():
    return {"message" : "BookStore"}

# ------------------- get all books ---------------------------#

@app.get("/books" , response_model= List[BookStore])
async def get_books(
    title : str | None = None,
    max_price: float | None = Query(None , gt =0),
):
    result = books
    if title:
        result = [b for b in result if title.lower() in b.book_title.lower()]
        
    if max_price is not None:
        result =[b for b in result if b.price<= max_price] 
    
    return result


@app.get("/books/{book_id}", response_model = BookStore)
async def get_book(book_id: int):
    return books[find_book(book_id)]    


# ------------------ add a new book --------------------------#   

@app.post("/books", response_model=BookStore, status_code=201,
          dependencies=[Depends(get_current_user)])
async def add_book(book: Book):
    global next_id
    new_book = BookStore(id = next_id , **book.model_dump())
    books.append(new_book)
    next_id +=1 
    return new_book

#------------------ update/ replace a book -------------------#
@app.put("/books/{book_id}", response_model=BookStore,
         dependencies=[Depends(require_admin)])
async def update_book(book_id:int, updated_book : Book):
    index = find_book(book_id)
    books[index]= BookStore(id=book_id, **updated_book.model_dump())
    return books[index]


#--------------------- delete a book ------------------------# 

@app.delete("/books/{book_id}", status_code=204,
            dependencies=[Depends(require_admin)])
async def delete_book(book_id : int):
    books.pop(find_book(book_id))
    
    
   
    