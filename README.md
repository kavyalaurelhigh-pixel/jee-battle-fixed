# JEE Battle — fixed deployment version

Challenge a friend on the same 10 questions. Physics and Chemistry: 30 minutes; Maths: 45 minutes. The higher score wins (time breaks ties). Ratings and leaderboards are saved in the database.

This version preserves the original interface, 1,461 practice questions and all 60 chapters. All chapters have at least 10 questions.

## Option A: Publish on Vercel (recommended for the existing deployment workflow)

You need GitHub, Vercel and a PostgreSQL database. The following uses Neon. A free plan is available, subject to its usage limits.

### 1. Extract and upload

- Double-click the ZIP on your Mac. Open the extracted JEE_Battle_Fixed folder.
- Go to https://github.com/new and create a new repository, e.g. jee-battle-fixed. You can make it private. Do not initialize it with a README.
- Click **uploading an existing file** or **Add file → Upload files**.
- Drag the *contents* of JEE_Battle_Fixed into the upload page, including the `templates`, `public`, and `tests` folders. Do not upload the ZIP or a second enclosing folder.
- Commit the files. Verify `app.py`, `database.py`, and `requirements.txt` are at the repository root.
- The ZIP includes a hidden `.gitignore` file. In Finder, press Command+Shift+. to show hidden files if required. Never upload your database passwords, secret key, virtual environment, or the local instance folder.

### 2. Create a persistent online database

- Open https://neon.com/ and sign in.
- Create a separate new project (e.g. JEE Battle) with the Free plan if it fits your needs.
- On its dashboard, click **Connect**. Choose the default database and an owner role that has permission to create tables. Enable connection pooling.
- Copy the complete PostgreSQL connection URL, beginning with `postgresql://`, including the password and any SSL parameters. If it shows a psql command, copy only the URL inside the quotes. Keep this private.

### 3. Create the Vercel project

- Open https://vercel.com/dashboard → Add New → Project.
- Import the new GitHub repository. Grant access to the new repository if prompted.
- Select the Flask framework preset (or allow Vercel to detect Flask automatically).
- Root Directory: repository root, shown as `./`.
- Leave Build Command, Output Directory and Install Command at their defaults; do not enter `python app.py` as a build command.
- Expand Environment Variables before deploying and add the following two entries:

| Name | Value |
| --- | --- |
| DATABASE_URL | Paste the complete private Neon connection URL. |
| SECRET_KEY | A random secret generated on your Mac with the command below. |

Generate the secret in Terminal:
```sh
python3 -c "import secrets; print(secrets.token_hex(32))"
```
Copy the printed value into Vercel. Do not put these values in GitHub. Apply variables to Production (and Preview only if you intentionally want previews to use this database).

- Click **Deploy**. The first request creates the database tables and seeds the bank automatically. There is no manual SQL import or database file upload.
- If you deployed before adding the environment variables, add them in Project Settings → Environment Variables and redeploy the latest deployment. Existing deployments do not receive changed environment variables.

### 4. Check that it works

- Visit your Vercel project's domain followed by `/health`.
- Expected JSON: `{"questions":1461,"status":"ok"}`.
- Go back to the homepage, create a new account (password must have at least 8 characters), log in, start a battle, and open the challenge link as a second account in a private browser window.
- If the health page says setup required, check the spelling of both environment-variable names and redeploy.
- If it says database setup failed, open deployment/runtime logs and verify the full Neon URL, that the project is running, and the role has permission to create tables. Do not share your connection string or secret key in screenshots.

Vercel references:
- https://vercel.com/docs/frameworks/backend/flask
- https://vercel.com/docs/environment-variables/managing-environment-variables
- https://vercel.com/docs/postgres

## Option B: Run on your Mac without an online database

Open the extracted folder in Finder. Open Terminal at that folder (or type `cd `, drag the folder into Terminal, and press Return).

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Visit http://127.0.0.1:5001. The local database and secret are created in the ignored instance folder. Stop the local server with Control+C. To run it again, activate the virtual environment and run `python app.py`. Your local accounts and online accounts are separate.

Use a recent Python 3.10+ (3.12 recommended). To test locally:
```sh
python tests/smoke_test.py
python question_count.py
```

## Changes and limitations

- No SQLite file writes in the Vercel app bundle. PostgreSQL stores accounts, attempts, challenges and Elo ratings persistently. A local SQLite database is used only when running outside Vercel without DATABASE_URL.
- Secrets are environment variables on the hosting service; local SQLite mode creates a private key file.
- A missing deployment setting or initialization failure has a readable setup error. /health checks database connectivity.
- Fixed template/static directory layout, duplicate attempts, repeated submissions, concurrent accepts, expired challenges, unauthorized battle results, and form-CSRF issues.
- The original battle.db contained an account and previous battle history. For privacy the new ZIP deliberately excludes that file; it starts with an empty user/battle database while recreating all question data. Keep the old file privately if you need its history.
- The SQLite smoke test passed. A live PostgreSQL connection could not be tested in the execution environment (local socket creation is restricted). The Neon/Vercel integration still needs the /health and two-account check after deployment.
- All 1,461 question records passed basic structural checks; their academic correctness was not independently audited.
- This is a small personal project, not a production-scale service; production use should add login rate limiting and monitoring.

## Project files

- app.py: Flask routes, login, battle mechanics, scoring and Elo.
- database.py: SQLite / PostgreSQL connection and transaction layer.
- data.py, generator.py, questions.csv: original question bank sources.
- templates/: original Jinja HTML pages.
- public/assets/style.css: stylesheet served by Vercel and Flask.
- tests/smoke_test.py: isolated two-player integration test.
- requirements.txt: dependencies.

## Adding questions

Add original questions in questions.csv in the existing column format. On the next deployment, new question texts are seeded automatically; existing rows remain unchanged to preserve past battle outcomes. To change an existing question or answer, give the corrected question new text or explicitly migrate the database. Do not upload copyrighted question papers to a public site without permission.
