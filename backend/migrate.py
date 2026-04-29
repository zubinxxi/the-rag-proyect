from database import init_db
import os
import shutil

if os.path.exists('backend/db/chat_history.db'):
    shutil.copy('backend/db/chat_history.db', 'backend/db/chat_history.db.bak')
init_db(reset=True)
