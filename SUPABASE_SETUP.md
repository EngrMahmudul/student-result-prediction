# Free Database Setup — 500 MB Supabase (and 1 GB options)

For a demo, the app already works with no setup: it uses a free
SQLite file (`students.db`) and can hold far more than 1 GB of
student rows locally.

For online persistence on Vercel, use a free Postgres database.
Both options below are free and need no card for the free tier.

## Option A — Supabase, free 500 MB (recommended for this demo)

1. Go to supabase.com, click Start your project, sign in with Google.
2. Create a new project, choose a database password, wait for it to finish.
3. In Supabase, open SQL Editor and run this once:
   CREATE TABLE students (
     id bigint generated always as identity primary key,
     study_hours float, attendance float, midterm float,
     assignment float, final_marks float,
     predicted_marks float, grade text, source text
   );
4. In Vercel, open the project > Settings > Environment Variables,
   add DATABASE_URL with your Supabase Postgres connection string
   (Project Settings > Database > Connection string, URI mode),
   then redeploy.

## Option B — Neon, free tier (about 1 GB total storage across projects)

1. Go to neon.tech, sign up with Google, create a project.
2. Copy the Postgres connection string from the dashboard.
3. Run the same CREATE TABLE statement above in Neon's SQL Editor.
4. Add the same DATABASE_URL variable in Vercel and redeploy.

## Google Drive — how it fits

Google Drive is storage for files, not a database for the app.
Use it like this: upload your CSV to Drive, share it as
"Anyone with the link", paste that link in the Upload page.
The app fetches the file from Drive and predicts from it.
The rows are then saved in the database above.

## What changes when DATABASE_URL is set?

Nothing in the form changes. Uploads are saved in Postgres
instead of the local SQLite file, so they survive redeploys
and can be read from any visit. Without it, uploads still
work in the same visit and are saved locally.
