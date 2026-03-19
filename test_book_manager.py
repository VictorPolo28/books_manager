import pytest
from book_manager import BookManager


@pytest.fixture
def book_manager():
    return BookManager("sqlite:///:memory:")


def test_add_book(book_manager):
    book_manager.add_book("1984", "George Orwell", 1949)
    books = book_manager.get_all_books()

    assert len(books) == 1
    assert books[0].title == "1984"


def test_get_all_books(book_manager):
    book_manager.add_book("Libro1", "Autor1", 2000)
    book_manager.add_book("Libro2", "Autor2", 2001)

    books = book_manager.get_all_books()

    assert len(books) == 2


def test_find_book_by_title(book_manager):
    book_manager.add_book("1984", "George Orwell", 1949)

    result = book_manager.find_book("1984")

    assert len(result) == 1
    assert result[0].author == "George Orwell"


def test_find_book_by_author(book_manager):
    book_manager.add_book("1984", "George Orwell", 1949)

    result = book_manager.find_book("George Orwell")

    assert len(result) == 1
    assert result[0].title == "1984"


def test_update_book(book_manager):
    book_manager.add_book("Old", "Autor", 2000)
    book = book_manager.get_all_books()[0]

    updated = book_manager.update_book(book.id, title="New")

    assert updated.title == "New"


def test_update_non_existent_book(book_manager):
    with pytest.raises(ValueError):
        book_manager.update_book(999, title="Test")


def test_invalid_year(book_manager):
    with pytest.raises(ValueError):
        book_manager.add_book("Test", "Autor", -1)


def test_delete_book(book_manager):
    book_manager.add_book("1984", "George Orwell", 1949)

    books = book_manager.get_all_books()
    book_manager.delete_book(books[0].id)

    books = book_manager.get_all_books()

    assert len(books) == 0


def test_delete_non_existent_book(book_manager):
    with pytest.raises(ValueError):
        book_manager.delete_book(999)