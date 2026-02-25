from datetime import datetime

from flask import (
    Flask,
    render_template,
    redirect,
    url_for,
    request,
    flash,
)
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)

from config import Config
from models import db, User, Book, BorrowRecord


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    login_manager = LoginManager(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route("/")
    @login_required
    def index():
        total_books = Book.query.count()
        total_users = User.query.count()
        active_borrows = BorrowRecord.query.filter_by(returned=False).count()
        return render_template(
            "index.html",
            total_books=total_books,
            total_users=total_users,
            active_borrows=active_borrows,
        )

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username")
            password = request.form.get("password")
            user = User.query.filter_by(username=username).first()
            if user and user.check_password(password):
                login_user(user)
                return redirect(url_for("index"))
            flash("用户名或密码错误", "danger")
        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    # --- 书籍管理 ---
    @app.route("/books")
    @login_required
    def books():
        all_books = Book.query.order_by(Book.created_at.desc()).all()
        return render_template("books.html", books=all_books)

    @app.route("/books/add", methods=["POST"])
    @login_required
    def add_book():
        title = request.form.get("title")
        author = request.form.get("author")
        isbn = request.form.get("isbn")
        total_copies = int(request.form.get("total_copies") or 1)

        book = Book(
            title=title,
            author=author,
            isbn=isbn or None,
            total_copies=total_copies,
            available_copies=total_copies,
        )
        db.session.add(book)
        db.session.commit()
        flash("新增图书成功", "success")
        return redirect(url_for("books"))

    @app.route("/books/<int:book_id>/delete", methods=["POST"])
    @login_required
    def delete_book(book_id):
        book = Book.query.get_or_404(book_id)
        if book.borrows.filter_by(returned=False).count() > 0:
            flash("该图书存在未归还记录，无法删除", "danger")
            return redirect(url_for("books"))
        db.session.delete(book)
        db.session.commit()
        flash("删除图书成功", "success")
        return redirect(url_for("books"))

    # --- 用户管理（简单版，只有管理员才可访问） ---
    @app.route("/users")
    @login_required
    def users():
        if not current_user.is_admin:
            flash("只有管理员可以访问用户管理", "danger")
            return redirect(url_for("index"))
        all_users = User.query.order_by(User.created_at.desc()).all()
        return render_template("users.html", users=all_users)

    @app.route("/users/add", methods=["POST"])
    @login_required
    def add_user():
        if not current_user.is_admin:
            flash("只有管理员可以新增用户", "danger")
            return redirect(url_for("index"))
        username = request.form.get("username")
        password = request.form.get("password")
        is_admin = bool(request.form.get("is_admin"))

        if User.query.filter_by(username=username).first():
            flash("该用户名已存在", "danger")
            return redirect(url_for("users"))

        user = User(username=username, is_admin=is_admin)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash("新增用户成功", "success")
        return redirect(url_for("users"))

    # --- 借阅管理 ---
    @app.route("/borrows")
    @login_required
    def borrows():
        records = (
            BorrowRecord.query.order_by(BorrowRecord.borrow_date.desc())
            .join(User)
            .join(Book)
            .all()
        )
        books = Book.query.all()
        users = User.query.all()
        return render_template(
            "borrows.html", records=records, books=books, users=users
        )

    @app.route("/borrows/add", methods=["POST"])
    @login_required
    def add_borrow():
        user_id = int(request.form.get("user_id"))
        book_id = int(request.form.get("book_id"))

        book = Book.query.get_or_404(book_id)
        if book.available_copies <= 0:
            flash("该图书库存不足", "danger")
            return redirect(url_for("borrows"))

        record = BorrowRecord(user_id=user_id, book_id=book_id)
        book.available_copies -= 1

        db.session.add(record)
        db.session.commit()
        flash("借阅登记成功", "success")
        return redirect(url_for("borrows"))

    @app.route("/borrows/<int:record_id>/return", methods=["POST"])
    @login_required
    def return_borrow(record_id):
        record = BorrowRecord.query.get_or_404(record_id)
        if record.returned:
            flash("该记录已归还", "info")
            return redirect(url_for("borrows"))

        record.returned = True
        record.return_date = datetime.utcnow()
        record.book.available_copies += 1
        db.session.commit()
        flash("归还登记成功", "success")
        return redirect(url_for("borrows"))

    return app


if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        db.create_all()
        # 如果没有管理员用户，则创建一个默认管理员
        if not User.query.filter_by(is_admin=True).first():
            admin = User(username="admin", is_admin=True)
            admin.set_password("admin123")
            db.session.add(admin)
            db.session.commit()
    app.run(host="0.0.0.0", port=5000, debug=True)
