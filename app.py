from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    request,
    make_response,
    flash
)

from flask_migrate import Migrate

from config import Config
from models import db, Book
from forms import BookForm

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate = Migrate(app, db)


# ---------------- HOME ---------------- #

@app.route("/")
def home():

    search = request.args.get("search")

    if search:
        books = Book.query.filter(Book.title.contains(search)).all()
    else:
        books = Book.query.all()

    username = request.cookies.get("username")

    return render_template(
        "index.html",
        books=books,
        username=username
    )


# ---------------- ADD BOOK ---------------- #

@app.route("/add", methods=["GET", "POST"])
def add_book():

    form = BookForm()

    if form.validate_on_submit():

        book = Book(
            title=form.title.data,
            author=form.author.data,
            price=form.price.data
        )

        db.session.add(book)
        db.session.commit()

        flash("Book added successfully!", "success")

        return redirect(url_for("home"))

    return render_template("add_book.html", form=form)


# ---------------- EDIT BOOK ---------------- #

@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_book(id):

    book = Book.query.get_or_404(id)

    form = BookForm(obj=book)

    if form.validate_on_submit():

        book.title = form.title.data
        book.author = form.author.data
        book.price = form.price.data

        db.session.commit()

        flash("Book updated successfully!", "success")

        return redirect(url_for("home"))

    return render_template("add_book.html", form=form)


# ---------------- DELETE BOOK ---------------- #

@app.route("/delete/<int:id>")
def delete_book(id):

    book = Book.query.get_or_404(id)

    db.session.delete(book)
    db.session.commit()

    flash("Book deleted successfully!", "danger")

    return redirect(url_for("home"))


# ---------------- COOKIE ---------------- #

@app.route("/setname", methods=["GET", "POST"])
def set_name():

    if request.method == "POST":

        name = request.form["name"]

        response = make_response(
            redirect(url_for("home"))
        )

        response.set_cookie(
            "username",
            name,
            max_age=60 * 60 * 24 * 7
        )

        flash("Username saved successfully!", "success")

        return response

    return render_template("set_name.html")


# ---------------- RUN ---------------- #

if __name__ == "__main__":
    app.run(debug=True)