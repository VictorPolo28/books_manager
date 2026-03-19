from sqlalchemy import create_engine, Column, String, Integer
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import SQLAlchemyError
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


Base = declarative_base()


class Book(Base):
   
    __tablename__ = 'books'
    

    id = Column(Integer, primary_key=True)
    
    title = Column(String, nullable=False)
    
    author = Column(String, nullable=False)
    
   
    year = Column(Integer, nullable=False)
    
    def __repr__(self):
       
        return f"<Book(title='{self.title}', author='{self.author}', year={self.year})>"


class BookManager:
 
    
    def __init__(self, db_url='sqlite:///:memory:'):
   
        try:
          
            self.engine = create_engine(db_url)
            
            
            Base.metadata.create_all(self.engine)
            
           
            Session = sessionmaker(bind=self.engine)
            
         
            self.session = Session()
            
            logger.info(f"Conexión establecida con BD: {db_url}")
            
        except SQLAlchemyError as e:
            logger.error(f"Error al conectar con BD: {e}")
            raise
    
    def add_book(self, title, author, year):
      
        if not title or not isinstance(title, str):
            raise ValueError("El título debe ser un string no vacío")
        if not author or not isinstance(author, str):
            raise ValueError("El autor debe ser un string no vacío")
        if not isinstance(year, int) or year < 0 or year > 2100:
            raise ValueError("El año debe ser un número entre 0 y 2100")
        
        try:
       
            new_book = Book(title=title, author=author, year=year)
            
      
            self.session.add(new_book)
            
            
            self.session.commit()
            
            logger.info(f"Libro agregado: {new_book}")
            return new_book
            
        except SQLAlchemyError as e:

            self.session.rollback()
            logger.error(f"Error al agregar libro: {e}")
            raise
    
    def get_all_books(self):
      
        try:
            books = self.session.query(Book).all()
            logger.info(f"Obtenidos {len(books)} libros")
            return books
        except SQLAlchemyError as e:
            logger.error(f"Error al obtener libros: {e}")
            raise
    
    def find_book(self, query):
      
        if not query or not isinstance(query, str):
            raise ValueError("La búsqueda debe ser un string no vacío")
        
        try:
            results = self.session.query(Book).filter(
                (Book.title.contains(query)) | 
                (Book.author.contains(query))
            ).all()
            
            logger.info(f"Búsqueda '{query}' encontró {len(results)} resultados")
            return results
            
        except SQLAlchemyError as e:
            logger.error(f"Error en búsqueda: {e}")
            raise
    
    def delete_book(self, book_id):
     
        if not isinstance(book_id, int) or book_id <= 0:
            raise ValueError("El ID debe ser un número positivo")
        
        try:
            
            book = self.session.query(Book).get(book_id)
            
            if book:
                
                self.session.delete(book)
                
                self.session.commit()
                logger.info(f"Libro eliminado: {book}")
            else:
                raise ValueError(f"No existe libro con ID {book_id}")
                
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error al eliminar libro: {e}")
            raise
    
    def add_books_batch(self, books_list):
       
        try:
            for title, author, year in books_list:
                book = Book(title=title, author=author, year=year)
                self.session.add(book)
            
            self.session.commit()
            logger.info(f"Agregados {len(books_list)} libros en lote")
            
        except SQLAlchemyError as e:
            self.session.rollback()
            logger.error(f"Error en inserción por lote: {e}")
            raise
    
    def close(self):
     
        if self.session:
            self.session.close()
        if self.engine:
            self.engine.dispose()
        logger.info("Conexión a BD cerrada")
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()