# Student Platform — Multi-Screen Kivy Application

A multi-screen desktop application built with Kivy, designed as a platform for student profiles and university/major information. It includes user authentication, content sharing, and real-time chat, all backed by a local SQLite database.

## Features

- **User Authentication** — login and sign-up flow for individual users
- **University & Major Directory** — displays information about universities, majors, and instructors
- **Post Sharing** — users can upload images and publish posts
- **Comments** — users can write and view comments on posts
- **Real-Time Chat** — live messaging between users via a dedicated chat server
- **Local Data Storage** — all user data, posts, and comments are persisted in a local SQLite database

## Project Structure

| File | Purpose |
|---|---|
| `final.py` | Main application entry point — screen management and core app logic |
| `ke2.kv` | Kivy language file defining the UI layout and styling for all screens |
| `chat_server.py` | Handles real-time chat functionality between connected users |
| `database.db` | SQLite database storing users, posts, comments, and related data |

## Tech Stack

- **Python 3**
- **Kivy** — cross-platform GUI framework for the multi-screen interface
- **SQLite** — local relational database for persistent storage
- **Sockets** (via `chat_server.py`) — real-time communication between clients

## Running the Project

Make sure Kivy is installed:
```bash
pip install kivy
```

Start the chat server first (in one terminal):
```bash
python chat_server.py
```

Then, in a separate terminal, run the main application:
```bash
python final.py
```

## Notes

This was built as a university course project to practice multi-screen GUI design, local database integration, and basic client-server communication in Python.
