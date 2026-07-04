import json
from datetime import datetime


class Book:
    def __init__(self, title, author, isbn, copies):
        self.__title = title
        self.__author = author
        self.__isbn = isbn
        self.__copies = copies

    @property
    def title(self):
        return self.__title

    @property
    def author(self):
        return self.__author

    @property
    def isbn(self):
        return self.__isbn

    @property
    def copies(self):
        return self.__copies

    @copies.setter
    def copies(self, value):
        if value < 0:
            raise ValueError("Copies cannot be negative")
        self._copies = value

    @staticmethod
    def validate_isbn(isbn):
        return isbn.isdigit() and len(isbn) >= 10

    def borrow(self):
        if self.available_copies > 0:
            self.available_copies -= 1
            return True
        return False

    def return_book(self):
        if self.available_copies < self.copies:
            self.available_copies += 1

    def is_available(self):
        return self.available_copies > 0

    def __str__(self):
        return f"{self.title} by {self.author} | {self.available_copies}/{self.copies} available"

    def __repr__(self):
        return f'Book("{self.title}", "{self.author}", "{self.isbn}")'

class FictionBook(Book):
    def __init__(self, title, author, isbn, copies):
        super().__init__(title, author, isbn, copies)
        self.genre = "Fiction"

    def __str__(self):
        return f"[Fiction] {super().__str__()}"


class NonFictionBook(Book):
    def __init__(self, title, author, isbn, copies):
        super().__init__(title, author, isbn, copies)
        self.genre = "Non-Fiction"

    def __str__(self):
        return f"[Non-Fiction] {super().__str__()}"


class Member:
    MAX_BOOKS = 3

    def __init__(self, name, member_id):
        if not Book.validate_text(name):
            raise ValueError("Invalid member name")

        self._name = name
        self._member_id = member_id
        self._borrowed_books = []
        self._history = []

    @property
    def member_id(self):
        return self._member_id

    @property
    def borrowed_books(self):
        return self._borrowed_books.copy()

    @property
    def name(self):
        return self._name

    def borrow_book(self, isbn):
        self._borrowed_books.append(isbn)

        self._history.append(
            f"Borrowed {isbn} on "
            f"{datetime.now().strftime('%Y-%m-%d')}"
        )

    def return_book(self, isbn):
        if isbn in self._borrowed_books:
            self._borrowed_books.remove(isbn)

            self._history.append(
                f"Returned {isbn} on "
                f"{datetime.now().strftime('%Y-%m-%d')}"
            )

    def show_history(self):
        if not self._history:
            print("No history.")
            return

        for item in self._history:
            print(item)

    def __str__(self):
        return f"Member: {self.name} | ID: {self.member_id}"

    def __repr__(self):
        return f"Member('{self.name}', '{self.member_id}')"


class Library:
    total_books = 0
    total_members = 0

    def __init__(self):
        self.books = []
        self.members = []

    @classmethod
    def statistics(cls):
        print("\n=== Statistics ===")
        print(f"Total Books: {cls.total_books}")
        print(f"Total Members: {cls.total_members}")

    @classmethod
    def from_data(cls, books, members):
        lib = cls()
        lib.books = books
        lib.members = members
        return lib

    def find_book(self, isbn):
        for book in self.books:
            if book.isbn == isbn:
                return book
        return None

    def find_member(self, member_id):
        for member in self.members:
            if member.member_id == member_id:
                return member
        return None

    def add_book(self, book):
        if self.find_book(book.isbn):
            print("Book with this ISBN already exists.")
            return

        self.books.append(book)
        Library.total_books += book.copies

        print("Book added successfully.")

    def add_member(self, member):
        if self.find_member(member.member_id):
            print("Member ID already exists.")
            return

        self.members.append(member)
        Library.total_members += 1

        print("Member added successfully.")

    def display_books(self):
        available = False

        for book in self.books:
            if book.is_available():
                print(book)
                available = True

        if not available:
            print("No available books.")

    def search_books(self, keyword):
        found = False

        for book in self.books:
            if (
                keyword.lower() in book.title.lower()
                or keyword.lower() in book.author.lower()
            ):
                print(book)
                found = True

        if not found:
            print("No matching books found.")

    def borrow_book(self, member_id, isbn):
        member = self.find_member(member_id)
        book = self.find_book(isbn)

        if not member:
            print("Member not found.")
            return

        if not book:
            print("Book not found.")
            return

        if isbn in member.borrowed_books:
            print("Member already borrowed this book.")
            return

        if len(member.borrowed_books) >= Member.MAX_BOOKS:
            print("Borrow limit reached.")
            return

        if not book.is_available():
            print("Book is unavailable.")
            return

        book.copies -= 1
        member.borrow_book(isbn)

        print("Book borrowed successfully.")

    def return_book(self, member_id, isbn):
        member = self.find_member(member_id)
        book = self.find_book(isbn)

        if not member:
            print("Member not found.")
            return

        if not book:
            print("Book not found.")
            return

        if isbn not in member.borrowed_books:
            print("This member did not borrow this book.")
            return

        book.copies += 1
        member.return_book(isbn)

        print("Book returned successfully.")

    def save_data(self, filename):
        data = {
            "books": [
                {
                    "title": b.title,
                    "author": b.author,
                    "isbn": b.isbn,
                    "copies": b.copies,
                    "type": b.__class__.__name__
                }
                for b in self.books
            ],
            "members": [
                {
                    "name": m.name,
                    "member_id": m.member_id,
                    "borrowed_books": m.borrowed_books
                }
                for m in self.members
            ]
        }

        with open(filename, "w") as file:
            json.dump(data, file, indent=4)

        print("Data saved successfully.")

    def load_data(self, filename):
        try:
            with open(filename, "r") as file:
                data = json.load(file)

            self.books.clear()
            self.members.clear()

            Library.total_books = 0
            Library.total_members = 0

            for b in data.get("books", []):

                if b["type"] == "FictionBook":
                    book = FictionBook(
                        b["title"],
                        b["author"],
                        b["isbn"],
                        b["copies"]
                    )
                else:
                    book = NonFictionBook(
                        b["title"],
                        b["author"],
                        b["isbn"],
                        b["copies"]
                    )

                self.books.append(book)
                Library.total_books += book.copies

            for m in data.get("members", []):

                member = Member(
                    m["name"],
                    m["member_id"]
                )

                member._borrowed_books = m.get(
                    "borrowed_books",
                    []
                )

                self.members.append(member)
                Library.total_members += 1

            print("Data loaded successfully.")

        except FileNotFoundError:
            print("File not found.")

        except json.JSONDecodeError:
            print("Invalid JSON file.")


library = Library()

while True:

    print("\n=== Library Menu ===")
    print("1. Add Book")
    print("2. Display Available Books")
    print("3. Add Member")
    print("4. Borrow Book")
    print("5. Return Book")
    print("6. Search Book")
    print("7. Statistics")
    print("8. Save Data")
    print("9. Load Data")
    print("0. Exit")

    choice = input("Choose option: ")

    try:

        if choice == "1":

            title = input("Title: ")
            author = input("Author: ")
            isbn = input("ISBN: ")
            copies = int(input("Copies: "))

            book_type = input(
                "Type (F = Fiction, N = Non-Fiction): "
            ).upper()

            if book_type == "F":
                book = FictionBook(
                    title,
                    author,
                    isbn,
                    copies
                )
            else:
                book = NonFictionBook(
                    title,
                    author,
                    isbn,
                    copies
                )

            library.add_book(book)

        elif choice == "2":
            library.display_books()

        elif choice == "3":

            name = input("Member Name: ")
            member_id = input("Member ID: ")

            library.add_member(
                Member(name, member_id)
            )

        elif choice == "4":

            member_id = input("Member ID: ")
            isbn = input("ISBN: ")

            library.borrow_book(
                member_id,
                isbn
            )

        elif choice == "5":

            member_id = input("Member ID: ")
            isbn = input("ISBN: ")

            library.return_book(
                member_id,
                isbn
            )

        elif choice == "6":

            keyword = input("Keyword: ")

            library.search_books(keyword)

        elif choice == "7":
            Library.statistics()

        elif choice == "8":
            library.save_data("library.json")

        elif choice == "9":
            library.load_data("library.json")

        elif choice == "0":
            print("Goodbye!")
            break

        else:
            print("Invalid option.")

    except ValueError as e:
        print("Input Error:", e)

    except Exception as e:
        print("Unexpected Error:", e)
