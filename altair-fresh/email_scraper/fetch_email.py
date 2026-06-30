# =============================================================
# fetch_email.py
# Connects to the shared Office 365 inbox using secure IMAP.
# Scans for UNREAD emails and downloads any .xlsx attachments.
# Emails already read are automatically skipped.
# =============================================================

import imaplib
import email
import os
import sys

# Add the project root to Python path so config can be imported
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config.settings import EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASS, DOWNLOAD_FOLDER


def fetch_latest_excel():
    # Create the downloads folder if it does not exist yet
    os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

    saved_files = []

    try:
        # Open a secure SSL connection to the Office 365 email server
        print("[EMAIL] Connecting to " + EMAIL_HOST + "...")
        mail = imaplib.IMAP4_SSL(EMAIL_HOST, EMAIL_PORT)

        # Log in with the shared account credentials from settings.py
        mail.login(EMAIL_USER, EMAIL_PASS)
        print("[EMAIL] Login successful.")

        # Open the inbox folder
        mail.select("inbox")

        # Search only UNREAD emails so we never re-process old files
        status, msg_ids = mail.search(None, "UNSEEN")
        all_ids = msg_ids[0].split()
        print("[EMAIL] Found " + str(len(all_ids)) + " unread email(s).")

        for msg_id in all_ids:
            # Download the full email content
            status, msg_data = mail.fetch(msg_id, "(RFC822)")
            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            # Loop through every part of the email (body, attachments, etc.)
            for part in msg.walk():
                filename = part.get_filename()

                # Only save parts that are .xlsx file attachments
                if filename and filename.lower().endswith(".xlsx"):
                    filepath = os.path.join(DOWNLOAD_FOLDER, filename)

                    # Write the attachment bytes to the downloads folder
                    with open(filepath, "wb") as f:
                        f.write(part.get_payload(decode=True))

                    print("[EMAIL] Downloaded: " + filename)
                    saved_files.append(filepath)

        # Close the connection cleanly
        mail.logout()
        print("[EMAIL] Done. " + str(len(saved_files)) + " file(s) saved.")

    except imaplib.IMAP4.error as e:
        # Login failed or IMAP command was rejected
        print("[EMAIL ERROR] IMAP error: " + str(e))
    except Exception as e:
        # Any other unexpected error
        print("[EMAIL ERROR] " + str(e))

    return saved_files


# Run this file directly to test the email connection:
# python email_scraper/fetch_email.py
if __name__ == "__main__":
    result = fetch_latest_excel()
    print("Files downloaded: " + str(result))
