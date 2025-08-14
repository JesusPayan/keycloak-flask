from urllib.parse import quote_plus, urlencode
from flask import Blueprint, redirect, url_for, current_app, session, abort
from src.config.appConfig import getAppConfig
from src.security.user import createUserSession, clearUserSession, getUserFromSession
from authlib.integrations.flask_client import OAuth
import urllib.parse

oauthPage = Blueprint('oauth', __name__, template_folder='templates')

oauth = None


def init_oauth_client():
    global oauth
    app_config = getAppConfig()
    oauth = OAuth(current_app)
    oauth.register(
        "keycloak",
        client_id=app_config.oauthAppClientId,
        client_secret=app_config.oauthAppClientSecret,
        client_kwargs={
            "scope": "openid profile email roles",
            # 'code_challenge_method': 'S256'  # enable PKCE
        },
        server_metadata_url=app_config.oauthProviderDiscoveryUrl,
    )


@oauthPage.route("/login")
def login():
    # check if session already present
    if "user" in session:
        abort(404)
    return oauth.keycloak.authorize_redirect(redirect_uri=url_for(".callback", _external=True))


@oauthPage.route("/login/callback")
def callback():
    token_response = oauth.keycloak.authorize_access_token()
    print(token_response)
    print(token_response["access_token"])
    id_token = token_response["id_token"]
    user_info = token_response["userinfo"]
    # if roles are not included in id token, call user info endpoint explicitly
    # user_info_v2 = oauth.keycloak.userinfo()
    roles = []
    print(f'oauth.keycloak.client_id: {oauth.keycloak.client_id}')
    print(f'userInfo: {user_info}')
    # print(f'user_Info_v2: {user_info_v2}')
    if oauth.keycloak.client_id in user_info['resource_access']:
        roles = user_info['resource_access'][oauth.keycloak.client_id]["roles"]
    if not (isinstance(roles, list)):
        roles = [roles]
    createUserSession(
        userId=user_info["sub"], userName=user_info["preferred_username"], email=user_info["email"], roles=roles, idToken=id_token)
    return redirect('/')


@oauthPage.route("/logout")
def logout():
    """
    user = getUserFromSession()
    id_token = user["idToken"] if not user is None else None
    print(f"logout: {id_token}")
    clearUserSession()
    keycloak_url = 'http://0.0.0.0:8080'
    realm_name = 'Learning'
    post_logout_redirect_uri = url_for('index', _external=True)
    logout_url = f"{keycloak_url}/realms/{realm_name}/protocol/openid-connect/logout?redirect_uri={post_logout_redirect_uri}"
    return redirect(logout_url)
    """
    user = session.get("user")
    id_token = user.get("idToken") if user else None

    # Limpia la sesión
    session.clear()

    keycloak_url = "http://0.0.0.0:8080"
    realm_name = "Learning"
    post_logout_redirect_uri = url_for("index", _external=True)

    # Construcción segura de la URL
    query_params = {
        "post_logout_redirect_uri": post_logout_redirect_uri
    }

    # Solo añade id_token_hint si lo tienes
    if id_token:
        query_params["id_token_hint"] = id_token

    logout_url = (
        f"{keycloak_url}/realms/{realm_name}/protocol/openid-connect/logout"
        f"?{urllib.parse.urlencode(query_params)}"
    )

    return redirect(logout_url)