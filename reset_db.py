import sys
sys.path.append("backend")
from database import init_db
init_db(reset=True)
