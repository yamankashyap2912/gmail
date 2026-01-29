import os
import base64
import mimetypes
import customtkinter as ctk
from tkinter import filedialog, messagebox
from email.message import EmailMessage
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# --- Configuration ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# We use 'modify' scope to allow sending and saving drafts
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


class PyMailElite(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PyMail Elite Pro v4.0")
        self.geometry("1100x750")

        # State Management
        self.attachment_paths = []
        self.gmail_service = None

        # --- UI Structure ---
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 1. Sidebar Navigation
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")

        self.brand = ctk.CTkLabel(
            self.sidebar, text="✉️ PyMail", font=("Inter", 28, "bold")
        )
        self.brand.pack(pady=40)

        self.btn_compose = ctk.CTkButton(
            self.sidebar, text="Compose", fg_color="#1F6AA5", corner_radius=8
        )
        self.btn_compose.pack(pady=10, padx=20)

        self.status_box = ctk.CTkTextbox(
            self.sidebar, height=150, width=180, font=("Consolas", 10), state="disabled"
        )
        self.status_box.pack(pady=20, padx=10)
        self.log_status("System Ready")

        # 2. Main Compose Area
        self.editor_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.editor_frame.grid(row=0, column=1, padx=30, pady=20, sticky="nsew")

        # Header
        self.header = ctk.CTkLabel(
            self.editor_frame, text="New Message", font=("Inter", 24, "bold")
        )
        self.header.pack(anchor="w", pady=(0, 20))

        # Inputs
        self.to_entry = self.create_field("To:", "recipient@example.com")
        self.cc_entry = self.create_field("Cc:", "carboncopy@example.com")
        self.bcc_entry = self.create_field("Bcc:", "blindcopy@example.com")
        self.subject_entry = self.create_field("Subject:", "Enter subject line...")

        # Message Body
        self.body_input = ctk.CTkTextbox(
            self.editor_frame,
            height=350,
            corner_radius=12,
            border_width=1,
            font=("Inter", 13),
        )
        self.body_input.pack(fill="x", pady=15)

        # Attachment Display
        self.attach_chips_frame = ctk.CTkFrame(
            self.editor_frame, fg_color="transparent"
        )
        self.attach_chips_frame.pack(fill="x")
        self.attach_label = ctk.CTkLabel(
            self.attach_chips_frame, text="No attachments selected", text_color="gray"
        )
        self.attach_label.pack(side="left")

        # 3. Bottom Toolbar
        self.toolbar = ctk.CTkFrame(self, height=100, fg_color="transparent")
        self.toolbar.grid(row=1, column=1, sticky="ew", padx=30, pady=20)

        self.btn_attach = ctk.CTkButton(
            self.toolbar,
            text="📎 Attach Files",
            fg_color="#3E3E3E",
            hover_color="#505050",
            command=self.upload_files,
        )
        self.btn_attach.pack(side="left", padx=5)

        self.btn_send = ctk.CTkButton(
            self.toolbar,
            text="Send Message 🚀",
            font=("Inter", 14, "bold"),
            width=220,
            height=45,
            command=self.handle_send,
        )
        self.btn_send.pack(side="right", padx=5)

    # --- UI Helpers ---
    def create_field(self, label_text, placeholder):
        f = ctk.CTkFrame(self.editor_frame, fg_color="transparent")
        f.pack(fill="x", pady=4)
        ctk.CTkLabel(
            f, text=label_text, width=70, anchor="w", font=("Inter", 13, "bold")
        ).pack(side="left")
        e = ctk.CTkEntry(
            f, placeholder_text=placeholder, height=38, corner_radius=8, border_width=1
        )
        e.pack(side="left", fill="x", expand=True, padx=(10, 0))
        return e

    def log_status(self, text):
        self.status_box.configure(state="normal")
        self.status_box.insert("end", f"> {text}\n")
        self.status_box.see("end")
        self.status_box.configure(state="disabled")

    def upload_files(self):
        files = filedialog.askopenfilenames()
        if files:
            self.attachment_paths.extend(files)
            names = [os.path.basename(p) for p in self.attachment_paths]
            self.attach_label.configure(
                text=f"📎 {len(names)} File(s): "
                + ", ".join(names[:2])
                + ("..." if len(names) > 2 else ""),
                text_color="#3498DB",
            )
            self.log_status(f"Attached {len(files)} files")

    # --- Google API Core ---
    def authenticate(self):
        if self.gmail_service:
            return self.gmail_service

        creds = None
        if os.path.exists("token.json"):
            creds = Credentials.from_authorized_user_file("token.json", SCOPES)

        if not creds or not creds.valid:
            self.log_status("Requesting Auth...")
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
            with open("token.json", "w") as token:
                token.write(creds.to_json())

        self.gmail_service = build("gmail", "v1", credentials=creds)
        return self.gmail_service

    def handle_send(self):
        # Validation
        to = self.to_entry.get()
        subject = self.subject_entry.get()
        if not to or "@" not in to:
            messagebox.showerror("Error", "Please enter a valid recipient email.")
            return

        self.btn_send.configure(state="disabled", text="Sending...")
        self.log_status("Encoding message...")

        try:
            service = self.authenticate()

            # 1. Create MIME Container
            msg = EmailMessage()
            msg["To"] = to
            if self.cc_entry.get():
                msg["Cc"] = self.cc_entry.get()
            if self.bcc_entry.get():
                msg["Bcc"] = self.bcc_entry.get()
            msg["Subject"] = subject
            msg.set_content(self.body_input.get("1.0", "end"))

            # 2. Process Attachments
            for path in self.attachment_paths:
                ctype, encoding = mimetypes.guess_type(path)
                if ctype is None or encoding is not None:
                    ctype = "application/octet-stream"
                maintype, subtype = ctype.split("/", 1)

                with open(path, "rb") as f:
                    msg.add_attachment(
                        f.read(),
                        maintype=maintype,
                        subtype=subtype,
                        filename=os.path.basename(path),
                    )

            # 3. Encode to Base64 URL Safe
            raw_msg = base64.urlsafe_b64encode(msg.as_bytes()).decode()

            # 4. Push to Gmail
            service.users().messages().send(
                userId="me", body={"raw": raw_msg}
            ).execute()

            self.log_status("Message Sent!")
            messagebox.showinfo("Success", "Email has been sent successfully!")
            self.reset_form()

        except Exception as e:
            self.log_status(f"ERROR: {str(e)[:20]}")
            messagebox.showerror("API Error", f"Failed to send email:\n{e}")
        finally:
            self.btn_send.configure(state="normal", text="Send Message 🚀")

    def reset_form(self):
        self.to_entry.delete(0, "end")
        self.cc_entry.delete(0, "end")
        self.bcc_entry.delete(0, "end")
        self.subject_entry.delete(0, "end")
        self.body_input.delete("1.0", "end")
        self.attachment_paths = []
        self.attach_label.configure(text="No attachments selected", text_color="gray")


if __name__ == "__main__":
    app = PyMailElite()
    app.mainloop()
