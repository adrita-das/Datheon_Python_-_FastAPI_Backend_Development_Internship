from fastapi import FastAPI
from pydantic import BaseModel
from typing import List


app = FastAPI()

class BookStore(BaseModel):
    id : int
    book_title:str
    year_published:str
    quantity:int
    price:float
    
books: List[BookStore] = []


@app.get("/")
def read():
    return {"message" : "BookStore"}

@app.get("/book")
def get_books():
    return books

@app.post("/book")
def add_book(book:BookStore):
    books.append(book)
    return books

@app.put("/book/{book_id}")
def update_book(book_id:int, updated_book : BookStore):
    for index,book in enumerate(books):
        if book.id == book_id:
            books[index] = updated_book
            return books
    return {"error" : "Book npt found"}

@app.delete("/book/{book_id}")
def delete_book(book_id : int):
    for index,book in enumerate(books):
        if book.id == book_id:
            deleted = books.pop(index)
            return deleted
        
    return {"error" : "Book not Found"}    
    
    


    
    
   
    