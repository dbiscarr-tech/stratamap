CREATE TABLE reader (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT NOT NULL
);

CREATE TABLE book (
    id SERIAL PRIMARY KEY,
    title TEXT NOT NULL
);

CREATE TABLE loan (
    id SERIAL PRIMARY KEY,
    reader_id INT NOT NULL REFERENCES reader (id),
    book_id INT NOT NULL REFERENCES book (id),
    due_on DATE NOT NULL,
    returned_on DATE
);
