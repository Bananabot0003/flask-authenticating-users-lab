#!/usr/bin/env python3

from flask import Flask, make_response, jsonify, request, session
from flask_migrate import Migrate
from flask_restful import Api, Resource

from models import db, Article, User, ArticlesSchema, UserSchema

app = Flask(__name__)
app.secret_key = b'Y\xf1Xz\x00\xad|eQ\x80t \xca\x1a\x10K'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)

db.init_app(app)

api = Api(app)

class ClearSession(Resource):

    def delete(self):
    
        session['page_views'] = None
        session['user_id'] = None

        return {}, 204

class IndexArticle(Resource):
    
    def get(self):
        articles = [ArticlesSchema().dump(article) for article in Article.query.all()]
        return articles, 200

class ShowArticle(Resource):

    def get(self, id):
        if not session.get('user_id'):
            session['page_views'] = (session.get('page_views') or 0) + 1

            if session['page_views'] > 3:
                return {
                    'error': 'Maximum pageview limit reached',
                    'message': 'Maximum pageview limit reached'
                }, 401

        article = db.session.get(Article, id)

        if article is None:
            return {'error': 'Article not found'}, 404

        return ArticlesSchema().dump(article), 200


class Login(Resource):

    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get('username')

        user = User.query.filter_by(username=username).first()

        if user is None:
            return {'message': 'Invalid username'}, 401

        session['user_id'] = user.id

        return UserSchema().dump(user), 200


class Logout(Resource):

    def delete(self):
        session.pop('user_id', None)

        return {}, 204


class CheckSession(Resource):

    def get(self):
        user_id = session.get('user_id')

        if user_id is not None:
            user = db.session.get(User, user_id)

            if user is not None:
                return UserSchema().dump(user), 200

        return {}, 401


api.add_resource(Login, '/login')
api.add_resource(Logout, '/logout')
api.add_resource(CheckSession, '/check_session')

api.add_resource(ClearSession, '/clear')
api.add_resource(IndexArticle, '/articles')
api.add_resource(ShowArticle, '/articles/<int:id>')

if __name__ == '__main__':
    app.run(port=5555, debug=True)
