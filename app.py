"""JobScout - Flask application entry point."""
from flask import Flask, render_template

import db

app = Flask(__name__)
app.teardown_appcontext(db.close_db)
db.init_db()


@app.route("/")
def index():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
