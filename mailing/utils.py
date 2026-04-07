from random import randint
from time import sleep

def send_email(email, subject, message):
    sleep(randint(5, 20))
    print(f"Send EMAIL to {email}: subject='{subject}', message='{message}'")