# Aku Telegram Bot — Railway deployment

## Included commands
- `/start`, `/help`, `/ping`
- `/myid`, `/id`
- `/font1 TEXT` through `/font4 TEXT`

This is a safe utility-only rebuild. It does not include mass messaging, spam/flood loops,
targeted reply loops, multi-account token pools, flood-limit bypasses, or automatic
group moderation actions.

## Deploy to Railway
1. Create a new Railway project and choose **Deploy from GitHub**.
2. Upload these files to a GitHub repository: `aku18.py`, `requirements.txt`, and `Procfile`.
3. In Railway, open your service → **Variables** and add:
   - `BOT_TOKEN` = a fresh token from @BotFather
   - `OWNER_ID` = your Telegram numeric user ID (optional; not required by these commands)
4. Deploy/redeploy. Check **Deployments → View Logs** for `Bot is starting with polling`.

Never put bot tokens in source code or commit them to GitHub. Since tokens were exposed
in the earlier uploaded script, revoke/regenerate those tokens in @BotFather before use.
