CREATE DATABASE movie_lab CHARACTER SET utf8mb4;

CREATE TABLE movie_lab.movies (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(50) NOT NULL,
    release_year SMALLINT UNSIGNED NOT NULL,
    duration_minutes SMALLINT UNSIGNED NOT NULL
) ENGINE=InnoDB;

GRANT ALL PRIVILEGES ON movie_lab.movies TO 'generator'@'%';
