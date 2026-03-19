CREATE DATABASE IF NOT EXISTS movie_booking_db;
USE movie_booking_db;

DROP TABLE IF EXISTS seats;
DROP TABLE IF EXISTS bookings;
DROP TABLE IF EXISTS movies;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE movies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(150) NOT NULL,
    description TEXT NOT NULL,
    genre VARCHAR(80) NOT NULL,
    language VARCHAR(50) NOT NULL,
    duration_minutes INT NOT NULL,
    theater_name VARCHAR(120) NOT NULL,
    show_time DATETIME NOT NULL,
    ticket_price DECIMAL(10, 2) NOT NULL,
    poster_url VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    movie_id INT NOT NULL,
    seat_numbers VARCHAR(255) NOT NULL,
    seats_count INT NOT NULL,
    total_amount DECIMAL(10, 2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE
);

CREATE TABLE seats (
    id INT AUTO_INCREMENT PRIMARY KEY,
    movie_id INT NOT NULL,
    seat_number VARCHAR(10) NOT NULL,
    is_booked BOOLEAN NOT NULL DEFAULT 0,
    booking_id INT NULL,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE,
    FOREIGN KEY (booking_id) REFERENCES bookings(id) ON DELETE SET NULL,
    UNIQUE KEY unique_movie_seat (movie_id, seat_number)
);

INSERT INTO movies
    (title, description, genre, language, duration_minutes, theater_name, show_time, ticket_price, poster_url)
VALUES
    (
        'Interstellar Re-Release',
        'A team of explorers travel through a wormhole in space to ensure humanity survives.',
        'Sci-Fi, Adventure',
        'English',
        169,
        'PVR Nexus Mall',
        '2026-04-10 19:30:00',
        320.00,
        'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=800&q=80'
    ),
    (
        'The Silent Heist',
        'A thriller about a master planner attempting the most secure museum robbery.',
        'Thriller, Crime',
        'English',
        132,
        'INOX City Center',
        '2026-04-11 21:15:00',
        260.00,
        'https://images.unsplash.com/photo-1517604931442-7e0c8ed2963c?auto=format&fit=crop&w=800&q=80'
    ),
    (
        'Rangmanch',
        'An emotional musical drama around a theater group preparing for one final show.',
        'Drama, Musical',
        'Hindi',
        148,
        'Cinepolis Orion',
        '2026-04-12 18:45:00',
        240.00,
        'https://images.unsplash.com/photo-1478720568477-152d9b164e26?auto=format&fit=crop&w=800&q=80'
    );

INSERT INTO seats (movie_id, seat_number)
SELECT m.id, CONCAT(r.row_label, n.seat_num)
FROM movies m
CROSS JOIN (
    SELECT 'A' AS row_label UNION ALL
    SELECT 'B' UNION ALL
    SELECT 'C' UNION ALL
    SELECT 'D' UNION ALL
    SELECT 'E'
) r
CROSS JOIN (
    SELECT 1 AS seat_num UNION ALL
    SELECT 2 UNION ALL
    SELECT 3 UNION ALL
    SELECT 4 UNION ALL
    SELECT 5 UNION ALL
    SELECT 6 UNION ALL
    SELECT 7 UNION ALL
    SELECT 8
) n;

-- After registering a user from the app, make that user an admin with:
-- UPDATE users SET is_admin = 1 WHERE email = 'your_admin_email@example.com';