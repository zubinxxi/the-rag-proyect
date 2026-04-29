from database import get_all_users
try:
    print(get_all_users())
except Exception as e:
    import traceback
    traceback.print_exc()
