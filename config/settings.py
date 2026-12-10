import os
from dotenv import load_dotenv
import json

load_dotenv()

_RDS_CONFIG = json.loads(os.environ.get("RDS_CONFIG", "{}"))
SQLALCHEMY_DATABASE_URI = "mysql+pymysql://{username}:{password}@{host}:{port}/{dbname}?charset=utf8mb4".format(
    **_RDS_CONFIG
)
SQLALCHEMY_TRACK_MODIFICATIONS = False
