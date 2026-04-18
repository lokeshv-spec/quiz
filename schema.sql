CREATE DATABASE IF NOT EXISTS online_quiz;
USE online_quiz;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(120) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS quizzes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    time_limit_minutes INT NOT NULL DEFAULT 10
);

CREATE TABLE IF NOT EXISTS quiz_questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    quiz_id INT NOT NULL,
    question_text TEXT NOT NULL,
    option_a VARCHAR(255) NOT NULL,
    option_b VARCHAR(255) NOT NULL,
    option_c VARCHAR(255) NOT NULL,
    option_d VARCHAR(255) NOT NULL,
    correct_option CHAR(1) NOT NULL,
    CONSTRAINT fk_quiz_questions_quiz
        FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
        ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    quiz_id INT NOT NULL,
    score INT NOT NULL,
    total_questions INT NOT NULL,
    completed_at DATETIME NOT NULL,
    CONSTRAINT fk_quiz_attempts_user
        FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_quiz_attempts_quiz
        FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
        ON DELETE CASCADE
);

INSERT INTO quizzes (title, description, time_limit_minutes)
SELECT * FROM (
    SELECT 'Python Basics', 'Test your core Python knowledge with beginner-friendly questions.', 10
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quizzes WHERE title = 'Python Basics');

INSERT INTO quizzes (title, description, time_limit_minutes)
SELECT * FROM (
    SELECT 'Web Development', 'Questions covering HTML, CSS, JavaScript, and Flask fundamentals.', 12
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quizzes WHERE title = 'Web Development');

INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
SELECT * FROM (
    SELECT 1, 'Which keyword is used to define a function in Python?', 'func', 'define', 'def', 'function', 'C'
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quiz_questions WHERE question_text = 'Which keyword is used to define a function in Python?');

INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
SELECT * FROM (
    SELECT 1, 'Which data type stores True or False values?', 'int', 'bool', 'float', 'list', 'B'
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quiz_questions WHERE question_text = 'Which data type stores True or False values?');

INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
SELECT * FROM (
    SELECT 1, 'Which loop is commonly used to iterate over a sequence?', 'repeat', 'for', 'iterate', 'switch', 'B'
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quiz_questions WHERE question_text = 'Which loop is commonly used to iterate over a sequence?');

INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
SELECT * FROM (
    SELECT 2, 'Which HTML tag is used for the largest heading?', '<heading>', '<h6>', '<head>', '<h1>', 'D'
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quiz_questions WHERE question_text = 'Which HTML tag is used for the largest heading?');

INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
SELECT * FROM (
    SELECT 2, 'Which CSS property changes text color?', 'font-style', 'text-color', 'color', 'background-color', 'C'
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quiz_questions WHERE question_text = 'Which CSS property changes text color?');

INSERT INTO quiz_questions (quiz_id, question_text, option_a, option_b, option_c, option_d, correct_option)
SELECT * FROM (
    SELECT 2, 'Which JavaScript method selects an element by its id?', 'getElementById()', 'querySelectorAll()', 'getElement()', 'selectId()', 'A'
) AS seed
WHERE NOT EXISTS (SELECT 1 FROM quiz_questions WHERE question_text = 'Which JavaScript method selects an element by its id?');
