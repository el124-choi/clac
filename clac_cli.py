import os.path
import argparse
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

def cmd_calendars(args):
    service = get_calendar_service()
    for c in service.calendarList().list().execute().get("items", []):
        print(c.get("summary"))

def cmd_upcoming(args):
    service = get_calendar_service()
    now = datetime.now(timezone.utc).isoformat()
    events = service.events().list(
        calendarId=args.calendar,
        timeMin=now,
        maxResults=args.limit,
        singleEvents=True,
        orderBy="startTime",
    ).execute()
    for event in events.get("items", []):
        start = event["start"].get("dateTime", event["start"].get("date"))
        print(start, event.get("summary", "(no title)"))

def main(): 
    parser = argparse.ArgumentParser(prog="clac", description="Clac - Google Calendar CLI")
    sub = parser.add_subparsers(description="command", required=True) 

    p_cal = sub.add_parser("calendars", help="List calendars") 
    p_cal.set_defaults(func=cmd_calendars)
    p_up = sub.add_parser("upcoming", help="List upcoming events")
    p_up.add_argument("--calendar", default="primary")
    p_up.add_argument("--limit", type=int, default=10)
    p_up.set_defaults(func=cmd_upcoming)

    args = parser.parse_args()
    args.func(args) 

if __name__ == "__main__":
    main() 
