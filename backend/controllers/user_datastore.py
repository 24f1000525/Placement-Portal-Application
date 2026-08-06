from flask_security import SQLAlchemyUserDatastore,Security
from controllers.database import db
from controllers.models import User, Role

user_datastore = SQLAlchemyUserDatastore(db, User, Role)