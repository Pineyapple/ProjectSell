import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session, send_from_directory, url_for
from flask_session import Session
from tempfile import mkdtemp
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3
from flask_uploads import IMAGES, UploadSet, configure_uploads
from helpers import apology, login_required, lookup
from PIL import Image

# Configure application
app = Flask(__name__)

# Custom filter


db = SQL("sqlite:///project.db")

# Configure session to use filesystem (instead of signed cookies)                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

photos = UploadSet("photos", IMAGES)
app.config["UPLOADED_PHOTOS_DEST"] = "static/img"
app.config["SECRET_KEY"] = os.urandom(24)
configure_uploads(app, photos)

# Configure CS50 Library to use SQLite database

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/expand", methods=["GET", "POST"])
@login_required
def expand():
    if request.method ==  "POST":
        
        post_id = request.form.get("post_id")
        
        full = db.execute(
        "SELECT class, section, number, price, username, post, id, image, info  FROM addicts WHERE id = ?", post_id)
    
        return render_template("expand.html", amount=full)
    else:
        full = db.execute(
        "SELECT class, section, number, price, username, post, id, image, info  FROM addicts")
        return render_template("expand.html", amount=full)


@app.route('/static/img/<filename>')
def get_file(filename):
    return send_from_directory(app.config["UPLOADED_PHOTOS_DEST"], filename)


@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    
    full = db.execute(
        "SELECT class, section, price, username, post, id, image  FROM addicts")
    
    return render_template("index.html", amount=full)



@app.route("/approve", methods=["GET", "POST"])
@login_required
def approve():
    
    full = db.execute("SELECT * FROM addicts2")
    return render_template("wassup.html", amount=full)

@app.route("/approvef", methods=["GET", "POST"])
@login_required
def approvef():
    if request.method == "POST":
        
        post_id = request.form.get("post_id")
        
        id = db.execute("SELECT user_id FROM addicts2 WHERE id = ?", post_id)[0]["user_id"]
        number = db.execute("SELECT number FROM addicts2 WHERE id = ?", post_id)[0]["number"]
        class2 = db.execute("SELECT class FROM addicts2 WHERE id = ?", post_id)[0]["class"]
        section = db.execute("SELECT section FROM addicts2 WHERE id = ?", post_id)[0]["section"]
        info = db.execute("SELECT info FROM addicts2 WHERE id = ?", post_id)[0]["info"]
        price = db.execute("SELECT price FROM addicts2 WHERE id = ?", post_id)[0]["price"]
        username = db.execute("SELECT username FROM addicts2 WHERE id = ?", post_id)[0]["username"]
        title = db.execute("SELECT post FROM addicts2 WHERE id = ?", post_id)[0]["post"]
        file_url = db.execute("SELECT image FROM addicts2 WHERE id = ?", post_id)[0]["image"]
        
        
        db.execute("DELETE FROM addicts2 WHERE id = ?", post_id)
        db.execute("INSERT INTO addicts (user_id, number, class, section, info, price, username, post, image)  VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)", id, number, class2, section, info, price, username, title, file_url)
        
        return redirect("/approve")
    else:
        return render_template("wassup.html")
    
    
@app.route("/decline", methods=["GET", "POST"])
@login_required
def decline():
    if request.method == "POST":
        
        post_id = request.form.get("post_id")
        
        db.execute("DELETE FROM addicts2 WHERE id = ?", post_id)
        return redirect("/approve")
    else: 
        return render_template("wassup.html")


@app.route("/post", methods=["GET", "POST"])
@login_required
def post():
    if request.method == "POST":
        
        # Preparing variables
        id = session["user_id"]
        number = request.form.get("number")
        class2 = request.form.get("class2")
        section = request.form.get("section")
        info = request.form.get("info")
        price = request.form.get("price")
        username = db.execute("SELECT username FROM users WHERE id = (?)", id)[0]["username"]
        title = request.form.get("title")
        
        filename = photos.save(request.files['photo'])
        
        if not filename:
            return apology("No Image")
        if not info:
            return apology("No Info")
        if not class2:
            return apology("No Class")
        if not section:
            return apology("No Section")
        if not number:
            return apology("No Number")
        if not price:
            return apology("No Price")
        if not title:
            return apology("No Title")
        
        im = Image.open('static/img/'+filename)
        if im.mode in ("RGBA", "P"):
            nim = im.convert('RGB')
            rar = nim.resize((300, 360)) # Resize image
            rar.save('static/img/'+filename, format='JPEG') # Save resized image
        else:
            rar = Image.open('static/img/'+filename) # Open image
            rar = rar.resize((300, 360)) # Resize image
            rar.save('static/img/'+filename, format='JPEG') # Save resized image
        
        file_url = url_for('get_file', filename=filename)

        
        


        db.execute("INSERT INTO addicts2 (user_id, number, class, section, info, price, username, post, image)  VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)", id, number, class2, section, info, price, username, title, file_url)

        return redirect("/")
    else:
        return render_template("post.html")

@app.route("/search", methods=["GET", "POST"])
@login_required
def search():
    if request.method == "POST":
        title = request.form.get("keys")
        
        query = "SELECT class, section, price, username, post, id, image FROM addicts WHERE post LIKE ?"
        params = ('%' + title + '%',)
        full = db.execute(query, params)
        
        return render_template("index.html", amount=full)
    else:
        full = db.execute(
            "SELECT class, section, price, username, post, id, image  FROM addicts")
        return render_template("index.html", amount=full)
    
@app.route("/filter", methods=["GET", "POST"])
@login_required
def filter():
    if request.method == "POST":
        class2 = request.form.get("class")
        section = request.form.get("section")
        
        if not class2:
            full = db.execute("SELECT class, section, price, username, post, id, image FROM addicts WHERE section = ?", section)
        if not section:
            full = db.execute("SELECT class, section, price, username, post, id, image FROM addicts WHERE class = ?", class2)
        if not section and not class2:
            full = db.execute("SELECT class, section, price, username, post, id, image  FROM addicts")
        else:
            full = db.execute("SELECT class, section, price, username, post, id, image FROM addicts WHERE class = ? AND section = ?", class2, section)
            
        return render_template("index.html", amount=full)
    else:
        full = db.execute(
            "SELECT class, section, price, username, post, id, image  FROM addicts")
        return render_template("index.html", amount=full)

@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    
    table = db.execute("SELECT * FROM addicts WHERE user_id = ?", session["user_id"])
    return render_template("history.html", amount=table)


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":

        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute("SELECT * FROM users WHERE username = ?", request.form.get("username"))

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(rows[0]["hash"], request.form.get("password")):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")



@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":
        global password
        username = request.form.get("username")
        password = request.form.get("password")
        cpassword = request.form.get("confirmation")
        
        if not username:
            return apology("No username")
        if not password:
            return apology("No password")
        if not cpassword:
            return apology("No password repeat")

        usernames = db.execute("SELECT username FROM users")
 
        for i in usernames:
            if username == i["username"]:
                return apology("Username is taken")

        if password == cpassword:
            hash = generate_password_hash(password, method='sha256', salt_length=16)
            db.execute("INSERT INTO users (username, hash) VALUES(?, ?)", username, hash)
            return redirect("/login")
        else:
            return apology("Password doesn't match")
    else:
        return render_template("register.html")


@app.route("/remove", methods=["GET", "POST"])
@login_required
def remove():
    """Sell shares of stock"""
    if request.method == "POST":

        title = request.form.get("title")
        id = session["user_id"]

        """ possible errors """
        if not title:
            return apology("No Title Given")

        db.execute("DELETE FROM addicts WHERE post = ? AND user_id = ?", title, id)

        return redirect("/")
    else:
        amount = db.execute("SELECT post FROM addicts WHERE user_id = ?", session["user_id"])
        return render_template("remove.html", amount=amount)



@app.route("/change", methods=["GET", "POST"])
def change():
    """ changing password """
    if request.method == "POST":
        password = request.form.get("new")
        hashed = generate_password_hash(password, method='sha256', salt_length=16)

        db.execute("UPDATE users SET hash = ? WHERE id = ?", hashed, session["user_id"])

        return redirect("/")
    else:
        return render_template("change.html")

