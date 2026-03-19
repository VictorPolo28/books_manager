# Manejo de logs
import logging

# SQLAlchemy
from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Configuración de logging
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)

# Base de modelos
Base = declarative_base()


# Modelo de la tabla
class Book(Base):
    __tablename__ = 'books'

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    author = Column(String, nullable=False)
    year = Column(Integer, nullable=False)


class BookManager:
    def __init__(self, db_url='sqlite:///:memory:'):
        # Crear conexión
        self.engine = create_engine(db_url)

        # Crear tablas
        Base.metadata.create_all(self.engine)

        # Crear sesión
        Session = sessionmaker(bind=self.engine)
        self.session = Session()

    def add_book(self, title, author, year):
        """Agregar libro"""
        try:
            # Validaciones
            if not title or not author:
                raise ValueError("Title and author cannot be empty")

            if not isinstance(year, int) or year <= 0:
                raise ValueError("Year must be a positive integer")

            new_book = Book(title=title, author=author, year=year)

            self.session.add(new_book)
            self.session.commit()

            return new_book

        except Exception as e:
            self.session.rollback()
            logger.error(f"Error adding book: {e}")
            raise e

    def get_all_books(self):
        """Obtener todos los libros"""
        return self.session.query(Book).all()

    def find_book(self, query):
        """Buscar por título o autor"""
        return self.session.query(Book).filter(
            (Book.title.contains(query)) | (Book.author.contains(query))
        ).all()

    def update_book(self, book_id, title=None, author=None, year=None):
        """Actualizar libro"""
        try:
            book = self.session.get(Book, book_id)

            if not book:
                raise ValueError(f"Book with id {book_id} does not exist")

            if title:
                book.title = title

            if author:
                book.author = author

            if year:
                if not isinstance(year, int) or year <= 0:
                    raise ValueError("Year must be a positive integer")
                book.year = year

            self.session.commit()
            return book

        except Exception as e:
            self.session.rollback()
            logger.error(f"Error updating book: {e}")
            raise e

    def delete_book(self, book_id):
        """Eliminar libro"""
        try:
            book = self.session.get(Book, book_id)

            if not book:
                raise ValueError(f"Book with id {book_id} does not exist")

            self.session.delete(book)
            self.session.commit()

        except Exception as e:
            self.session.rollback()
            logger.error(f"Error deleting book: {e}")
            raise e