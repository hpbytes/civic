from datetime import datetime
import random
import string


def generate_ticket_id() -> str:
    year = datetime.now().year
    suffix = "".join(random.choices(string.digits, k=4))
    return f"CB-{year}-{suffix}"
