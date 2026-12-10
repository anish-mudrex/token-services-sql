from flask_migrate import Migrate
from app.factory import create_app
from app.extensions import db

# This import is to ensure all models are imported
from app.models import *

####################
# FOR PRODUCTION
####################
app = create_app(app_name="sql")
migrate = Migrate(app, db)

####################
# FOR TESTING
####################
if __name__ == "__main__":
    app.run()
