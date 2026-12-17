CREATE DATABASE IF NOT EXISTS studentdb;
USE studentdb;

CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    course VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT IGNORE INTO students (name, email, course) VALUES
('Ayesha Khan', 'ayesha@example.com', 'Computer Science'),
('Hassan Ali', 'hassan@example.com', 'Software Engineering'),
('Fatima Noor', 'fatima@example.com', 'Information Technology');
