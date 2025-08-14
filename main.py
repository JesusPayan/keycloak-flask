from flask import Flask, render_template

from src.config.appConfig import loadAppConfig
from src.routeControllers.oauth import init_oauth_client
from src.security.decorators import login_required
from src.routeControllers.oauth import oauthPage

appConfig = loadAppConfig()

init_oauth_client()

app = Flask(__name__)

app.register_blueprint(oauthPage, url_prefix='/oauth')

app.secret_key = appConfig.flaskSecret

"""
@app.route('/')
def hello_world():
    return 'Hello World'
"""

@app.route('/')
def index():
    return render_template("home.html")

@app.route('/profile')
@login_required
def profile():
    return render_template("profile.html")

@app.route('/admin')
@login_required(roles=["admin"])
def admin():
    return render_template("admin.html")

"""
if __name__ == '__main__':
    app.run(host="0.0.0.0", port=50100, debug=True)
"""


if __name__ == '__main__':
    app.run()