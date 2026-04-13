import os
from dotenv import load_dotenv
import requests

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")
schema = os.getenv("SUPABASE_SCHEMA", "public")
table = os.getenv("SUPABASE_TABLE", "orders")

print("URL:", url)
print("SCHEMA:", schema)
print("TABLE:", table)
print("KEY PREFIX:", key[:20] if key else None)
print("KEY LEN:", len(key) if key else 0)

resp = requests.get(
    f"{url}/rest/v1/{table}?select=*",
    headers={
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Accept-Profile": schema,
    },
    timeout=20,
)

print("STATUS:", resp.status_code)
print(resp.text)
