CREATE DATABASE mood_journal;

USE mood_journal;

CREATE TABLE journal (
    id INT AUTO_INCREMENT PRIMARY KEY,
    entry TEXT,
    mood VARCHAR(50),
    score FLOAT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
