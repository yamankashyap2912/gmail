import customtkinter as ctk
import smtplib
import os
import threading
from dotenv import load_dotenv
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from tkinter import messagebox

# Load environment variables
load_dotenv()

# --- THEME SETTINGS ---
ctk.set_appearance_mode("Dark")  # Force Dark mode for the base
ctk.set_default_color_theme(
    "dark-blue"
)  # Standard base, but we will override colors manually


class EmailSenderApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window setup
        self.title("B&W Email Client")
        self.geometry("600x650")
        self.minsize(500, 600)

        # Force Black Background
        self.configure(fg_color="#000000")

        # Grid Configuration for Responsiveness
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)  # The message body expands

        self.setup_ui()
        self.load_env_email()

    def setup_ui(self):
        # --- Header ---
        self.header = ctk.CTkLabel(
            self, text="COMPOSE EMAIL", font=("Arial", 24, "bold"), text_color="#FFFFFF"
        )
        self.header.grid(row=0, column=0, padx=30, pady=(30, 20), sticky="w")

        # --- Sender Info (Password Hidden) ---
        self.sender_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.sender_frame.grid(row=1, column=0, padx=30, pady=10, sticky="ew")
        self.sender_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            self.sender_frame,
            text="FROM:",
            font=("Arial", 14, "bold"),
            text_color="#FFFFFF",
        ).grid(row=0, column=0, padx=0, pady=10, sticky="w")

        # White input, Black text
        self.entry_sender = ctk.CTkEntry(
            self.sender_frame,
            placeholder_text="sender@gmail.com",
            fg_color="#FFFFFF",  # White background
            text_color="#000000",  # Black text
            border_color="#FFFFFF",
            height=35,
        )
        self.entry_sender.grid(row=0, column=1, padx=(20, 0), pady=10, sticky="ew")

        # --- Receiver Info ---
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.grid(row=2, column=0, padx=30, pady=0, sticky="ew")
        self.info_frame.grid_columnconfigure(1, weight=1)

        # To
        ctk.CTkLabel(
            self.info_frame,
            text="TO:",
            font=("Arial", 14, "bold"),
            text_color="#FFFFFF",
        ).grid(row=0, column=0, padx=0, pady=5, sticky="w")
        self.entry_receiver = ctk.CTkEntry(
            self.info_frame,
            placeholder_text="receiver@example.com",
            fg_color="#FFFFFF",
            text_color="#000000",
            border_color="#FFFFFF",
            height=35,
        )
        self.entry_receiver.grid(
            row=0, column=1, padx=(42, 0), pady=5, sticky="ew"
        )  # Padding adjusts alignment

        # Subject
        ctk.CTkLabel(
            self.info_frame,
            text="SUBJECT:",
            font=("Arial", 14, "bold"),
            text_color="#FFFFFF",
        ).grid(row=1, column=0, padx=0, pady=5, sticky="w")
        self.entry_subject = ctk.CTkEntry(
            self.info_frame,
            placeholder_text="Enter subject...",
            fg_color="#FFFFFF",
            text_color="#000000",
            border_color="#FFFFFF",
            height=35,
        )
        self.entry_subject.grid(row=1, column=1, padx=(42, 0), pady=5, sticky="ew")

        # --- Message Body ---
        ctk.CTkLabel(
            self, text="MESSAGE:", font=("Arial", 14, "bold"), text_color="#FFFFFF"
        ).grid(row=3, column=0, padx=30, pady=(20, 0), sticky="w")

        self.textbox_msg = ctk.CTkTextbox(
            self,
            fg_color="#1A1A1A",  # Very dark gray (almost black)
            text_color="#FFFFFF",  # White text
            border_color="#FFFFFF",
            border_width=2,
            corner_radius=0,
        )
        self.textbox_msg.grid(row=4, column=0, padx=30, pady=(10, 20), sticky="nsew")

        # --- Footer / Buttons ---
        self.btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.btn_frame.grid(row=5, column=0, padx=30, pady=20, sticky="ew")

        self.status_label = ctk.CTkLabel(
            self.btn_frame, text="Ready", text_color="#AAAAAA"
        )
        self.status_label.pack(side="left")

        # High Contrast Button (White Block, Black Text)
        self.btn_send = ctk.CTkButton(
            self.btn_frame,
            text="SEND EMAIL",
            font=("Arial", 14, "bold"),
            fg_color="#FFFFFF",
            text_color="#000000",
            hover_color="#CCCCCC",
            command=self.start_send_thread,
            height=45,
            corner_radius=0,
        )
        self.btn_send.pack(side="right")

    def load_env_email(self):
        """Autofill Sender Email only."""
        env_email = os.getenv("sender_email")
        if env_email:
            self.entry_sender.insert(0, env_email)

    def start_send_thread(self):
        # 1. Get inputs
        sender = self.entry_sender.get()
        receiver = self.entry_receiver.get()
        subject = self.entry_subject.get()
        body = self.textbox_msg.get("1.0", "end-1c")

        # 2. Get Password Hiddenly from ENV
        password = os.getenv("password")

        # 3. Validation
        if not sender or not receiver:
            messagebox.showerror(
                "Missing Info", "Sender and Receiver emails are required."
            )
            return

        if not password:
            messagebox.showerror(
                "Configuration Error",
                "Password not found in .env file!\nPlease set the 'password' environment variable.",
            )
            return

        # 4. Lock UI
        self.btn_send.configure(state="disabled", text="SENDING...")
        self.status_label.configure(text="Connecting...", text_color="#FFFFFF")

        # 5. Threading
        threading.Thread(
            target=self.send_email_logic,
            args=(sender, password, receiver, subject, body),
        ).start()

    def send_email_logic(self, sender, password, receiver, subject, body):
        try:
            msg = MIMEMultipart()
            msg["From"] = sender
            msg["To"] = receiver
            msg["Subject"] = subject
            msg.attach(MIMEText(body, "plain"))

            server = smtplib.SMTP_SSL("smtp.gmail.com", 465)
            server.login(sender, password)
            server.sendmail(sender, receiver, msg.as_string())
            server.close()

            self.after(0, self.on_success)
        except Exception as e:
            self.after(0, lambda: self.on_error(str(e)))

    def on_success(self):
        self.btn_send.configure(state="normal", text="SEND EMAIL")
        self.status_label.configure(text="Sent Successfully", text_color="#FFFFFF")
        messagebox.showinfo("Success", "Email sent successfully!")

    def on_error(self, error_msg):
        self.btn_send.configure(state="normal", text="SEND EMAIL")
        self.status_label.configure(text="Failed", text_color="#FFFFFF")
        messagebox.showerror("Error", f"Error:\n{error_msg}")


if __name__ == "__main__":
    app = EmailSenderApp()
    app.mainloop()
