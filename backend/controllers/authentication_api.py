from flask_restful import Resource
from flask import make_response, jsonify, request
from flask_security import utils,auth_token_required,roles_required

from controllers.user_datastore import user_datastore
from controllers.database import db

class LoginAPI(Resource):
    def post(self):
        data = request.get_json()

        if not data or 'email' not in data or 'password' not in data or 'role' not in data:
            return make_response(jsonify({'message': 'Email, password, and role are required'}), 400)

        email = data.get('email')
        password = data.get('password')
        role = data.get('role')

        user = user_datastore.find_user(email=email)
        if not user:
            return make_response(jsonify({'message': 'User not found'}), 404)
        if  not utils.verify_password(password, user.password):
            return make_response(jsonify({'message': 'Invalid  password'}), 401)

        if role and role not in [role.name for role in user.roles]:
            return make_response(jsonify({'message': f'User does not have the role: {role}'}), 403)

        # Generate an authentication token
        auth_token = user.get_auth_token()

        utils.login_user(user)  # Log in the user
        result = {
            'message': 'Login successful',
            'auth_token': auth_token,
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'roles': [role.name for role in user.roles]
        }
        return make_response(jsonify(result), 200)

class LogoutAPI(Resource):
    @auth_token_required
    def post(self):
        utils.logout_user()  # Log out the user
        return make_response(jsonify({'message': 'Logout successful'}), 200)

class RegisterAPI(Resource):
    def post(self):
        data = request.get_json()

        if not data or 'username' not in data or 'email' not in data or 'password' not in data or 'roles' not in data:
            return make_response(jsonify({'message': 'Username, email, roles and password are required'}), 400)

        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        roles = data.get('roles')

        # Check if the user already exists
        if user_datastore.find_user(email=email):
            return make_response(jsonify({'message': 'User with this email already exists'}), 409)

        # Create a new user
        user = user_datastore.create_user(
            username=username, 
            email=email, 
            password=utils.hash_password(password),
            roles=[roles]
            )
        db.session.commit()

        result = {
            'message': 'User registered successfully',
            'user_id': user.id,
            'username': user.username,
            'email': user.email,
            'roles': [role.name for role in user.roles]
        }
        return make_response(jsonify(result), 201)

class CheckEmailAPI(Resource):
    def post(self):

        data=request.get_json()
        email=data.get("email",None)

        if not email:
            return make_response(jsonify({"message": "Email is required"}), 400)

        user=user_datastore.find_user(email=email)

        if user:
            return make_response(jsonify({"available": False, "message": "Email already exists"}), 201)
        else:
            return make_response(jsonify({"available": True, "message": "Email is available"}), 200)


class CheckUsernameAPI(Resource):
    def post(self):

        data=request.get_json()
        username=data.get("username",None)

        if not username:
            return make_response(jsonify({"message": "Username is required"}), 400)

        user=user_datastore.find_user(username=username)

        if user:
            return make_response(jsonify({"available": False, "message": "Username already exists"}), 201)
        else:
            return make_response(jsonify({"available": True, "message": "Username is available"}), 200)