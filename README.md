# 📝 Blogosphere — Full-Stack Blogging Platform

A complete blogging web application built with Python Flask.
Supports **text posts**, **video**, **audio**, **image** uploads, and **comments** — all protected behind user authentication.

---

## 🚀 Features

- 🔐 **User Authentication** — Register, Login, Logout
- 📝 **Text Blogs** — Rich content text posts
- 🎥 **Video Posts** — Upload & stream MP4, WebM, MOV
- 🎵 **Audio Posts** — Upload & play MP3, WAV, AAC, OGG
- 🖼️ **Image Posts** — Upload & display photo stories
- 💬 **Comments** — Comment on any post (login required)
- ❤️ **Likes** — Like any post
- 📊 **Dashboard** — Personal stats, post management
- 🔍 **Explore** — Search & filter posts by type
- 👤 **Profiles** — Public author profile pages
- 📁 **Draft Support** — Save posts as drafts

---

## 📦 Project Structure

```
blogging_app/
├── app.py                  # Main Flask application
├── requirements.txt        # Python dependencies
├── static/
│   └── uploads/
│       ├── images/         # Uploaded images
│       ├── videos/         # Uploaded videos
│       └── audios/         # Uploaded audio files
└── templates/
    ├── base.html           # Base layout with nav
    ├── index.html          # Home page
    ├── login.html          # Login page
    ├── register.html       # Register page
    ├── dashboard.html      # User dashboard
    ├── create_post.html    # Create/edit post form
    ├── view_post.html      # Single post view
    ├── explore.html        # Explore/search posts
    └── profile.html        # Author profile page
```

---

## ⚙️ Execution Steps

### Step 1 — Prerequisites
Make sure you have **Python 3.8+** installed.

```bash
python --version
```

### Step 2 — Navigate to Project Folder

```bash
cd blogging_app
```

### Step 3 — Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 4 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 5 — Run the Application

```bash
python app.py
```

You will see:
```
✅ Demo user created: username=demo, password=demo123
🚀 Blogosphere running at http://127.0.0.1:5000
```

### Step 6 — Open in Browser

Visit: **http://127.0.0.1:5000**

---

## 🔑 Demo Credentials

| Username | Password |
|----------|----------|
| `demo`   | `demo123` |

Or **register** a new account from the homepage.

---

## 📸 How to Use

1. **Register** or **Login** using the navbar
2. Click **New Post** to create a post
3. Select the **Post Type**: Text, Video, Audio, or Image
4. Fill in the title, content, tags and upload media
5. Click **Publish**
6. View your posts on the **Dashboard**
7. Click any post to view it, like it, or comment on it
8. Use **Explore** to browse and search all public posts

---

## 🗄️ Database

The app uses **SQLite** (file-based, no setup needed).
The database file `blog.db` is auto-created on first run inside the `instance/` folder.

---

## 📤 File Upload Limits

| Type  | Formats              | Max Size |
|-------|----------------------|----------|
| Image | PNG, JPG, GIF, WebP  | 100 MB   |
| Video | MP4, WebM, OGG, MOV  | 100 MB   |
| Audio | MP3, WAV, OGG, AAC   | 100 MB   |
