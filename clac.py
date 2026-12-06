import os.path
from datetime import datetime, timezone

from google.auth.transport.requests import Request 
from google.oauth2.credentials import Credentials 
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build #construct a resource for building with an api 



SCOPES = ["https://www.googleapis.com/auth/calendar"] #edit events
CREDENTIALS_FILE = "credentials.json"
TOKEN_FILE = "token.json"

def get_calendar_service(): 
    creds = None 

    #Load saved tokens if they exist 
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    #if no valid credentials, refresh or start OAuth flow 
    if not creds or not creds.valid: 
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request()) 
        else:
            # load credentials.json and starts browser consent flow
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0) # opens browser, receives callback locally

    # save tokens for next runs 
    with open(TOKEN_FILE, "w") as token:
        token.write(creds.to_json())

    return build("calendar", "v3", credentials=creds)

if __name__ == "__main__":
    cal_serve = get_calendar_service() 
    # quick sanity check 
    calendars = cal_serve.calendarList().list().execute() 
    for c in calendars.get("items", []):
        print(c.get("summary"))

now = datetime.now(timezone.utc).isoformat() 
events = cal_serve.events().list(
    calendarId="primary", 
    timeMin=now, 
    maxResults=10,
    singleEvents=True, 
    orderBy="startTime", 
).execute() 

for event in events.get("items", []):
    start = event["start"].get("dateTime", event["start"].get("date"))
    print(start, event.get("summary", "(no title)"))