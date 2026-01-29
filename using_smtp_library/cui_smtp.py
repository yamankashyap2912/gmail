import smtplib
import os

from dotenv import load_dotenv

load_dotenv()

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# 0. input from user
# s_e = input("enter your email:\t")
r_e = input("enter receiver email:\t")
sub = input("enter subject: ")
content = input("enter the message:\n")

# 1. setup credentials
sender_email = os.getenv("sender_email")
receiver_email = r_e
password = os.getenv("password")


if sender_email is None or password is None:
    print("ERROR: Environment variables 'sender_email' or 'password' not set!")
    print("Set them using export/setx before running the script.")
    exit(1)

# 2. creating the message
message = MIMEMultipart()
message["From"] = sender_email
message["To"] = receiver_email
message["Subject"] = sub
message.attach(MIMEText(content))

# 3. connect and send
try:
    # connect with gmail smpt server (host= smtp.gmail.com , port=465 for ssl)
    server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
    server.login(sender_email, password)
    server.sendmail(sender_email, receiver_email, message.as_string())
    server.close()
    print("Email sent successfully!")
except Exception as e:
    print(f"Error: {e}")
