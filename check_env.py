import os
from dotenv import load_dotenv

load_dotenv()

password = os.getenv("DB_PASSWORD")

if password:
    print("Password loaded successfully!")
else:
    print("Password NOT loaded!")