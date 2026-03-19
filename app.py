from functools import wraps
from datetime import datetime

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
import mysql.connector


app = Flask(__name__)
app.secret_key = "replace_with_a_secure_secret_key"


DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "movie_booking_db",
}

DEFAULT_ADMIN = {
    "full_name": "System Admin",
    "email": "san1@gmail.com",
    "password": "123456",
}


def get_db_connection():
    return mysql.connector.connect(**DB_CONFIG)


def run_query(query, params=None, fetchone=False, fetchall=False, commit=False):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    result = None

    try:
        cursor.execute(query, params or ())

        if fetchone:
            result = cursor.fetchone()
        elif fetchall:
            result = cursor.fetchall()

        if commit:
            connection.commit()

        return result
    finally:
        cursor.close()
        connection.close()


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped_view


def admin_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to continue.", "warning")
            return redirect(url_for("login"))

        if not g.user or not g.user.get("is_admin"):
            flash("Admin access required.", "danger")
            return redirect(url_for("home"))

        return view_func(*args, **kwargs)

    return wrapped_view


def create_default_seats(movie_id, rows=5, columns=8):
    connection = get_db_connection()
    cursor = connection.cursor()
    try:
        seat_values = []
        for row_index in range(rows):
            row_label = chr(65 + row_index)
            for column in range(1, columns + 1):
                seat_values.append((movie_id, f"{row_label}{column}"))

        cursor.executemany(
            "INSERT INTO seats (movie_id, seat_number) VALUES (%s, %s)",
            seat_values,
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()


def ensure_default_admin_user():
    admin_email = DEFAULT_ADMIN["email"].strip().lower()
    admin_name = DEFAULT_ADMIN["full_name"].strip()
    password_hash = generate_password_hash(DEFAULT_ADMIN["password"])

    existing_admin = run_query(
        "SELECT id FROM users WHERE email = %s", (admin_email,), fetchone=True
    )

    if existing_admin:
        run_query(
            """
            UPDATE users
            SET full_name = %s,
                password_hash = %s,
                is_admin = 1
            WHERE email = %s
            """,
            (admin_name, password_hash, admin_email),
            commit=True,
        )
        return

    run_query(
        """
        INSERT INTO users (full_name, email, password_hash, is_admin)
        VALUES (%s, %s, %s, 1)
        """,
        (admin_name, admin_email, password_hash),
        commit=True,
    )


@app.before_request
def load_logged_in_user():
    g.user = None
    user_id = session.get("user_id")
    if user_id:
        g.user = run_query(
            "SELECT id, full_name, email, is_admin FROM users WHERE id = %s",
            (user_id,),
            fetchone=True,
        )


@app.context_processor
def inject_common_data():
    return {"current_year": datetime.now().year}


@app.route("/")
def home():
    now_showing = run_query(
        """
        SELECT m.id, m.title, m.poster_url, m.genre, m.language, m.show_time,
               COUNT(CASE WHEN s.is_booked = 0 THEN 1 END) AS available_seats
        FROM movies m
        LEFT JOIN seats s ON s.movie_id = m.id
        GROUP BY m.id
        ORDER BY m.show_time ASC
        LIMIT 3
        """,
        fetchall=True,
    )
    return render_template("home.html", now_showing=now_showing)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not full_name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "danger")
            return render_template("register.html")

        existing_user = run_query(
            "SELECT id FROM users WHERE email = %s", (email,), fetchone=True
        )
        if existing_user:
            flash("Email is already registered. Please login.", "warning")
            return redirect(url_for("login"))

        run_query(
            "INSERT INTO users (full_name, email, password_hash) VALUES (%s, %s, %s)",
            (full_name, email, generate_password_hash(password)),
            commit=True,
        )
        flash("Registration successful. Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter email and password.", "danger")
            return render_template("login.html")

        user = run_query("SELECT * FROM users WHERE email = %s", (email,), fetchone=True)

        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password.", "danger")
            return render_template("login.html")

        session.clear()
        session["user_id"] = user["id"]
        session["user_name"] = user["full_name"]
        session["is_admin"] = bool(user.get("is_admin"))
        flash("Welcome back!", "success")
        if user.get("is_admin"):
            return redirect(url_for("admin_movies"))
        return redirect(url_for("movies"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("home"))


@app.route("/movies")
def movies():
    movie_list = run_query(
        """
        SELECT m.*, COUNT(CASE WHEN s.is_booked = 0 THEN 1 END) AS available_seats
        FROM movies m
        LEFT JOIN seats s ON s.movie_id = m.id
        GROUP BY m.id
        ORDER BY m.show_time ASC
        """,
        fetchall=True,
    )
    return render_template("movies.html", movies=movie_list)


@app.route("/movies/<int:movie_id>")
def movie_details(movie_id):
    movie = run_query(
        """
        SELECT m.*, COUNT(CASE WHEN s.is_booked = 0 THEN 1 END) AS available_seats
        FROM movies m
        LEFT JOIN seats s ON s.movie_id = m.id
        WHERE m.id = %s
        GROUP BY m.id
        """,
        (movie_id,),
        fetchone=True,
    )

    if not movie:
        flash("Movie not found.", "danger")
        return redirect(url_for("movies"))

    return render_template("movie_details.html", movie=movie)


@app.route("/movies/<int:movie_id>/book", methods=["GET", "POST"])
@login_required
def book_movie(movie_id):
    movie = run_query("SELECT * FROM movies WHERE id = %s", (movie_id,), fetchone=True)
    if not movie:
        flash("Movie not found.", "danger")
        return redirect(url_for("movies"))

    if request.method == "POST":
        selected_seat_ids = request.form.getlist("seat_ids")

        if not selected_seat_ids:
            flash("Please select at least one seat.", "warning")
            return redirect(url_for("book_movie", movie_id=movie_id))

        placeholders = ", ".join(["%s"] * len(selected_seat_ids))
        seat_query = f"""
            SELECT id, seat_number
            FROM seats
            WHERE movie_id = %s AND is_booked = 0 AND id IN ({placeholders})
            ORDER BY seat_number
        """
        seat_params = [movie_id, *selected_seat_ids]

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)
        try:
            cursor.execute(seat_query, seat_params)
            available_selected_seats = cursor.fetchall()

            if len(available_selected_seats) != len(selected_seat_ids):
                flash(
                    "Some selected seats were just booked by another user. Please try again.",
                    "danger",
                )
                return redirect(url_for("book_movie", movie_id=movie_id))

            seat_numbers = ", ".join([seat["seat_number"] for seat in available_selected_seats])
            seat_count = len(available_selected_seats)
            total_amount = seat_count * float(movie["ticket_price"])

            cursor.execute(
                """
                INSERT INTO bookings (user_id, movie_id, seat_numbers, seats_count, total_amount)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (session["user_id"], movie_id, seat_numbers, seat_count, total_amount),
            )
            booking_id = cursor.lastrowid

            update_query = f"""
                UPDATE seats
                SET is_booked = 1, booking_id = %s
                WHERE movie_id = %s AND id IN ({placeholders})
            """
            cursor.execute(update_query, [booking_id, movie_id, *selected_seat_ids])

            connection.commit()
            flash("Booking confirmed successfully!", "success")
            return redirect(url_for("booking_confirmation", booking_id=booking_id))
        except mysql.connector.Error:
            connection.rollback()
            flash("Something went wrong while booking seats.", "danger")
            return redirect(url_for("book_movie", movie_id=movie_id))
        finally:
            cursor.close()
            connection.close()

    seats = run_query(
        "SELECT id, seat_number, is_booked FROM seats WHERE movie_id = %s ORDER BY seat_number",
        (movie_id,),
        fetchall=True,
    )
    return render_template("booking.html", movie=movie, seats=seats)


@app.route("/booking/<int:booking_id>/confirmation")
@login_required
def booking_confirmation(booking_id):
    booking = run_query(
        """
        SELECT b.*, m.title, m.poster_url, m.show_time, m.theater_name
        FROM bookings b
        JOIN movies m ON b.movie_id = m.id
        WHERE b.id = %s AND b.user_id = %s
        """,
        (booking_id, session["user_id"]),
        fetchone=True,
    )

    if not booking:
        flash("Booking not found.", "danger")
        return redirect(url_for("dashboard"))

    return render_template("booking_confirmation.html", booking=booking)


@app.route("/dashboard")
@login_required
def dashboard():
    booking_list = run_query(
        """
        SELECT b.id, b.seat_numbers, b.seats_count, b.total_amount, b.created_at,
               m.title, m.show_time, m.theater_name
        FROM bookings b
        JOIN movies m ON b.movie_id = m.id
        WHERE b.user_id = %s
        ORDER BY b.created_at DESC
        """,
        (session["user_id"],),
        fetchall=True,
    )
    return render_template("dashboard.html", bookings=booking_list)


@app.route("/admin/movies")
@admin_required
def admin_movies():
    movie_list = run_query(
        """
        SELECT m.*, COUNT(CASE WHEN s.is_booked = 0 THEN 1 END) AS available_seats,
               COUNT(s.id) AS total_seats
        FROM movies m
        LEFT JOIN seats s ON s.movie_id = m.id
        GROUP BY m.id
        ORDER BY m.show_time ASC
        """,
        fetchall=True,
    )
    return render_template("admin_movies.html", movies=movie_list)


@app.route("/admin/movies/add", methods=["GET", "POST"])
@admin_required
def admin_add_movie():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        genre = request.form.get("genre", "").strip()
        language = request.form.get("language", "").strip()
        duration_minutes = request.form.get("duration_minutes", "").strip()
        theater_name = request.form.get("theater_name", "").strip()
        show_time = request.form.get("show_time", "").strip()
        ticket_price = request.form.get("ticket_price", "").strip()
        poster_url = request.form.get("poster_url", "").strip()

        if not all(
            [
                title,
                description,
                genre,
                language,
                duration_minutes,
                theater_name,
                show_time,
                ticket_price,
                poster_url,
            ]
        ):
            flash("Please fill in all fields.", "danger")
            return render_template("admin_movie_form.html", movie=None)

        try:
            duration_minutes = int(duration_minutes)
            ticket_price = float(ticket_price)
            datetime.strptime(show_time, "%Y-%m-%dT%H:%M")
        except ValueError:
            flash("Please enter valid duration, show time, and ticket price.", "danger")
            return render_template("admin_movie_form.html", movie=None)

        connection = get_db_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                """
                INSERT INTO movies
                    (title, description, genre, language, duration_minutes, theater_name, show_time, ticket_price, poster_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    title,
                    description,
                    genre,
                    language,
                    duration_minutes,
                    theater_name,
                    show_time,
                    ticket_price,
                    poster_url,
                ),
            )
            new_movie_id = cursor.lastrowid
            connection.commit()
        except mysql.connector.Error:
            connection.rollback()
            flash("Unable to add movie right now.", "danger")
            return render_template("admin_movie_form.html", movie=None)
        finally:
            cursor.close()
            connection.close()

        create_default_seats(new_movie_id)
        flash("Movie added successfully.", "success")
        return redirect(url_for("admin_movies"))

    return render_template("admin_movie_form.html", movie=None)


@app.route("/admin/movies/<int:movie_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_edit_movie(movie_id):
    movie = run_query("SELECT * FROM movies WHERE id = %s", (movie_id,), fetchone=True)
    if not movie:
        flash("Movie not found.", "danger")
        return redirect(url_for("admin_movies"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        genre = request.form.get("genre", "").strip()
        language = request.form.get("language", "").strip()
        duration_minutes = request.form.get("duration_minutes", "").strip()
        theater_name = request.form.get("theater_name", "").strip()
        show_time = request.form.get("show_time", "").strip()
        ticket_price = request.form.get("ticket_price", "").strip()
        poster_url = request.form.get("poster_url", "").strip()

        if not all(
            [
                title,
                description,
                genre,
                language,
                duration_minutes,
                theater_name,
                show_time,
                ticket_price,
                poster_url,
            ]
        ):
            flash("Please fill in all fields.", "danger")
            return render_template("admin_movie_form.html", movie=movie)

        try:
            duration_minutes = int(duration_minutes)
            ticket_price = float(ticket_price)
            datetime.strptime(show_time, "%Y-%m-%dT%H:%M")
        except ValueError:
            flash("Please enter valid duration, show time, and ticket price.", "danger")
            return render_template("admin_movie_form.html", movie=movie)

        run_query(
            """
            UPDATE movies
            SET title = %s,
                description = %s,
                genre = %s,
                language = %s,
                duration_minutes = %s,
                theater_name = %s,
                show_time = %s,
                ticket_price = %s,
                poster_url = %s
            WHERE id = %s
            """,
            (
                title,
                description,
                genre,
                language,
                duration_minutes,
                theater_name,
                show_time,
                ticket_price,
                poster_url,
                movie_id,
            ),
            commit=True,
        )
        flash("Movie updated successfully.", "success")
        return redirect(url_for("admin_movies"))

    return render_template("admin_movie_form.html", movie=movie)


@app.route("/admin/movies/<int:movie_id>/delete", methods=["POST"])
@admin_required
def admin_delete_movie(movie_id):
    movie = run_query("SELECT id, title FROM movies WHERE id = %s", (movie_id,), fetchone=True)
    if not movie:
        flash("Movie not found.", "danger")
        return redirect(url_for("admin_movies"))

    run_query("DELETE FROM movies WHERE id = %s", (movie_id,), commit=True)
    flash(f"Movie '{movie['title']}' deleted.", "info")
    return redirect(url_for("admin_movies"))


if __name__ == "__main__":
    ensure_default_admin_user()
    app.run(debug=True)