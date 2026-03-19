import pytest
from book_manager import BookManager, Book
from sqlalchemy.exc import SQLAlchemyError

@pytest.fixture
def book_manager():
  
    manager = BookManager()
    yield manager 
    manager.close()

@pytest.fixture
def sample_book_data():
   
    return {
        'title': 'Cien años de soledad',
        'author': 'Gabriel García Márquez',
        'year': 1967
    }


def test_add_book(book_manager, sample_book_data):
  
    book = book_manager.add_book(
        sample_book_data['title'],
        sample_book_data['author'],
        sample_book_data['year']
    )
    
    books = book_manager.get_all_books()
    assert len(books) == 1  # Debe haber exactamente 1 libro
    assert books[0].title == sample_book_data['title']
    assert books[0].author == sample_book_data['author']
    assert books[0].year == sample_book_data['year']
    assert book.id is not None  # Verificar que se asignó ID


def test_get_all_books(book_manager, sample_book_data):
   
    book_manager.add_book('Libro 1', 'Autor 1', 2000)
    book_manager.add_book('Libro 2', 'Autor 2', 2001)

    books = book_manager.get_all_books()

    assert len(books) == 2
    assert isinstance(books, list)
    assert all(isinstance(book, Book) for book in books)

def test_find_book_by_title(book_manager, sample_book_data):
 
    book_manager.add_book(
        sample_book_data['title'],
        sample_book_data['author'],
        sample_book_data['year']
    )
    
    results = book_manager.find_book('Cien años')
    

    assert len(results) == 1
    assert results[0].author == sample_book_data['author']


def test_find_book_by_author(book_manager, sample_book_data):
 
    book_manager.add_book(
        sample_book_data['title'],
        sample_book_data['author'],
        sample_book_data['year']
    )
    

    results = book_manager.find_book('García Márquez')
    
  
    assert len(results) == 1
    assert results[0].title == sample_book_data['title']

def test_find_book_multiple_results(book_manager):
  
    book_manager.add_book('Libro A', 'Autor X', 2000)
    book_manager.add_book('Libro B', 'Autor X', 2001)
    book_manager.add_book('Libro C', 'Autor Y', 2002)
    
    results = book_manager.find_book('Autor X')

    assert len(results) == 2
    assert all(book.author == 'Autor X' for book in results)


def test_delete_book(book_manager, sample_book_data):
  
    book = book_manager.add_book(
        sample_book_data['title'],
        sample_book_data['author'],
        sample_book_data['year']
    )
    book_id = book.id
    
    assert len(book_manager.get_all_books()) == 1
    
    book_manager.delete_book(book_id)
    
    books = book_manager.get_all_books()
    assert len(books) == 0

def test_delete_non_existent_book(book_manager):
   
    with pytest.raises(ValueError, match="No existe libro con ID 999"):
        book_manager.delete_book(999)

def test_add_book_invalid_data(book_manager):

    with pytest.raises(ValueError, match="El título debe ser un string no vacío"):
        book_manager.add_book("", "Autor", 2000)
    
   
    with pytest.raises(ValueError, match="año debe ser un número entre 0 y 2100"):
        book_manager.add_book("Título", "Autor", 3000)

def test_find_book_invalid_query(book_manager):
    
    
    with pytest.raises(ValueError, match="La búsqueda debe ser un string no vacío"):
        book_manager.find_book("")

def test_add_books_batch(book_manager):
    
    books_data = [
        ('Libro 1', 'Autor 1', 2000),
        ('Libro 2', 'Autor 2', 2001),
        ('Libro 3', 'Autor 3', 2002)
    ]
    
    book_manager.add_books_batch(books_data)
    books = book_manager.get_all_books()
    assert len(books) == 3

def test_multiple_operations(book_manager):
    
    book_manager.add_book("Libro 1", "Autor 1", 2000)
    book_manager.add_book("Libro 2", "Autor 2", 2001)
    
    # Buscar
    results = book_manager.find_book("Autor 1")
    assert len(results) == 1
    
    # 
    book_manager.delete_book(results[0].id)
    
   
    books = book_manager.get_all_books()
    assert len(books) == 1
    assert books[0].title == "Libro 2"

def test_context_manager():
  
    with BookManager() as manager:
        manager.add_book("Test", "Author", 2020)
        assert len(manager.get_all_books()) == 1
   