# X KNOWLEDGE INTELLIGENCE CLUSTER

An intelligent cluster of knowledge for an specific topic(s)

## HOW TO RUN

- Use the environment

- Set these properties in your .env file at the root path
'''
X_USERNAME=username
X_PASSWORD=password
X_EMAIL=email
TARGET_USERNAME=account
'''



### Local dev workflow (unchanged):

python -m scheduler.save_session   # log in manually → saves x_session.json
python -m scheduler.scraper        # uses session automatically


### When the session expires in production:

1. Run locally to capture a fresh session and push it remotely in one shot
python -m scheduler.save_session --push https://your-app.com

Or push an existing file manually
curl -X POST https://your-app.com/session/refresh \
     -H "X-API-Key: $ADMIN_API_KEY" \
     -F "file=@scheduler/x_session.json"

Check session status
curl https://your-app.com/session/status -H "X-API-Key: $ADMIN_API_KEY"


### Run the admin API:

uvicorn scheduler.admin:app --host 0.0.0.0 --port 8004

### Production env vars to add (.env / K8s Secret):

SESSION_STORAGE_PATH=/data/x_session.json   # path on the PVC
ADMIN_API_KEY=a-strong-random-key           # protect the endpoint
