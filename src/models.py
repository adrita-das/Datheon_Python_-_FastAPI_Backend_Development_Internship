from sqlalchemy import ForeignKey, String
from src.database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship



class User(Base):
    
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(primary_key= True)
    username: Mapped[str] = mapped_column(String(50), unique= True , index = True )
    hashed_pwd: Mapped[str] = mapped_column(String(255))
    role: Mapped[str]= mapped_column(String(10), default= "user")
    books: Mapped[list["Book"]] = relationship(back_populates="owner")
    
    
class Book(Base):
    
    __tablename__ = "books"
    
    id: Mapped[int] = mapped_column(primary_key= True)
    book_title : Mapped[str] = mapped_column(String(200))
    quantity: Mapped[int]
    price: Mapped[float]
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    owner : Mapped["User"] = relationship(back_populates="books")
       
    