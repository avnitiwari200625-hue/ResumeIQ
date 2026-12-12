# Google sign-in setup (about 10 minutes)

ResumeIQ uses Streamlit's built-in OpenID Connect login. Without this setup the sign-in page still works:
the Google button is greyed out and **Continue as guest** lets you use the whole app.

Google's website changes its menu names from time to time. If a label differs slightly, look for the closest match.

## 1. Create a Google Cloud project
1. Go to https://console.cloud.google.com and sign in with your Google account.
2. Click the project picker at the top > **New project** > name it `ResumeIQ` > **Create**.

## 2. Configure the consent screen
1. Open **APIs & Services > OAuth consent screen** (newer UI: **Google Auth Platform**).
2. App name: `ResumeIQ`. User support email: your email. Audience / user type: **External**.
3. Add your own Gmail address (and any friend who will test it) under **Test users**.
   While the app is in "Testing" mode only these people can sign in. That is fine for a college demo.

## 3. Create the OAuth client
1. Open **APIs & Services > Credentials > Create credentials > OAuth client ID**.
2. Application type: **Web application**.
3. Under **Authorised redirect URIs** add exactly:
   `http://localhost:8501/oauth2callback`
4. Click **Create** and copy the **Client ID** and **Client secret**.

## 4. Add the secrets to the project
1. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`
   (in PowerShell: `copy .streamlit\secrets.toml.example .streamlit\secrets.toml`).
2. Open `.streamlit/secrets.toml` and fill in:
   * `client_id` and `client_secret` from step 3;
   * `cookie_secret`: any long random text. Generate one with
     `python -c "import secrets; print(secrets.token_hex(32))"`.
3. Make sure `Authlib` is installed: `pip install -r requirements.txt`.

## 5. Run
```
streamlit run app.py
```
Open http://localhost:8501 (use `localhost`, not the Network URL) and click **Continue with Google**.

## Troubleshooting
| Problem | Fix |
|---|---|
| `redirect_uri_mismatch` | The URI in Google Cloud must be exactly `http://localhost:8501/oauth2callback`. |
| "Access blocked: app has not completed verification" | Add your Gmail as a **Test user** (step 2). |
| Button is greyed out | `.streamlit/secrets.toml` is missing, has placeholder values, or is in the wrong folder (it must be inside `.streamlit` next to `config.toml`). |
| Error about Authlib | `pip install Authlib` |

## Security notes
* `secrets.toml` is in `.gitignore`. **Never** commit or screenshot your client secret.
* The app only reads your name, e-mail and picture to show them in the sidebar. Nothing is stored,
  and Google details are never written to the Power BI CSV files.
* For a deployed (non-localhost) version you would add its URL as another redirect URI.
