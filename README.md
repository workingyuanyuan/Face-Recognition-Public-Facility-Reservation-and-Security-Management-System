# Face Recognition Public Facility Reservation and Security Management System

A public facility reservation and security management system for residential or community buildings. The project combines face recognition, facility reservation records, MySQL logging, and an administrator desktop interface to help manage access to shared facilities.

The system has two parts:

- A Python desktop management application for face data registration, model training, camera monitoring, access logging, reservation lookup, and user list management.
- A PHP web reservation module for user login, reservation creation, reservation deletion, and feedback submission.

No personal names, school names, or private report metadata are required to understand or run this project, so they are intentionally omitted from this README.

## Security notice

This is a student project kept for reference. It is not safe to deploy on a real network or to use with real residents' faces as it stands:

- The PHP pages and `sqls.py` build SQL queries by inserting user input into the query string, so they are open to SQL injection.
- Passwords are stored in plain text, and the setup creates a default `admin` / `admin` account.
- The database connection uses `root` with an empty password.
- `reserve/res_upload.php` writes uploaded data to disk without checking it.

The repository ships with no trained model and no face data. `model/` and `data/` start empty; the desktop app creates `model/model.yml` when you capture samples and train. Trained models and face images are biometric data: keep them out of version control (`.gitignore` already excludes them).

## Features

- Real-time camera capture and display.
- Face detection with OpenCV Haar Cascade classifiers.
- Face recognition with OpenCV LBPH face recognizer.
- Administrator workflow for capturing face samples and training the model.
- Face data deletion and full data reset tools.
- Access log creation after successful recognition.
- Reservation-aware access state: `Open` when the recognized user has a matching reservation, otherwise `Closed`.
- Unknown-face warning flow that records `Warning` events and saves snapshots.
- Web login and public facility reservation management.
- Administrator views for recognition logs, reservation records, and registered users.

## Tech Stack

- Python 3.8
- PySide2 / Qt Designer
- OpenCV / opencv-contrib-python
- NumPy
- Pillow
- PyMySQL
- MySQL or MariaDB
- PHP with mysqli
- Apache, XAMPP, WAMP, or another PHP-capable web server

## Project Structure

```text
.
|-- main.py                 # PySide2 desktop management application
|-- sqls.py                 # MySQL helper functions used by the Python app
|-- *.ui                    # Qt Designer UI files
|-- haarcascades/           # OpenCV Haar Cascade classifiers
|-- model/                  # LBPH face model, created by training (not committed)
|-- data/                   # Captured face images and unknown snapshots
|-- config/                 # Face ID and user mapping files
|-- icon/                   # UI icons and alert audio
`-- reserve/                # PHP reservation and login pages
```

## System Requirements

- Windows is recommended because the desktop app uses the Python `winsound` module.
- A webcam or compatible camera device.
- MySQL or MariaDB server.
- PHP-capable local web server if the reservation website is used.
- Python 3.8 virtual environment.

## Python Dependencies

Install the Python packages in a clean virtual environment:

```bash
pip install numpy pillow pymysql PySide2 opencv-contrib-python
```

`opencv-contrib-python` is required because the project calls `cv2.face.LBPHFaceRecognizer_create()`. Installing only `opencv-python` may leave the `cv2.face` module unavailable.

## PHP and Web Dependencies

- PHP with the `mysqli` extension enabled.
- A web server configured to serve the `reserve/` directory.
- MySQL connection settings used by the current code:

```text
host: localhost
user: root
password: empty
database: face
```

Update these values in `sqls.py` and the PHP files before using a different database account or deployment environment.

## Database Setup

Create a database named `face` and define the required tables:

```sql
CREATE DATABASE IF NOT EXISTS face
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE face;

CREATE TABLE IF NOT EXISTS login (
  username VARCHAR(100) PRIMARY KEY,
  password VARCHAR(255) NOT NULL
);

CREATE TABLE IF NOT EXISTS log (
  name VARCHAR(100) NOT NULL,
  place VARCHAR(100) NOT NULL,
  state VARCHAR(20) NOT NULL,
  time DATETIME NOT NULL
);

CREATE TABLE IF NOT EXISTS reserve (
  name VARCHAR(100) NOT NULL,
  place VARCHAR(100) NOT NULL,
  start DATETIME NOT NULL,
  end DATETIME NOT NULL
);

INSERT IGNORE INTO login (username, password)
VALUES ('admin', 'admin');
```

The current login flow stores passwords as plain text for compatibility with the existing code. For real deployment, replace this with password hashing and parameterized SQL queries.

## Installation

1. Create and activate a Python 3.8 virtual environment.

```bash
python -m venv venv
venv\Scripts\activate
```

2. Install Python dependencies.

```bash
pip install numpy pillow pymysql PySide2 opencv-contrib-python
```

3. Start MySQL or MariaDB and create the `face` database with the schema above.

4. Confirm these project state files and folders exist:

```text
config/totalUser.txt
config/idlists.txt
config/userdic.txt
haarcascades/haarcascade_frontalface_alt2.xml
model/
data/
```

5. If using the web reservation module, place or map the `reserve/` directory under your PHP web server document root.

## Usage

### Start the Desktop Management App

```bash
python main.py
```

Main desktop functions:

- `Face management`: capture face samples, train the model, register users, delete face data.
- `Open Webcam1` / `Open Webcam2`: start camera recognition for configured locations.
- `Close Webcam`: stop active camera usage.
- `Log`: query recognition and access status logs.
- `Reservation`: query or clear reservation records.
- `User List`: display registered users and sample images.

### Use the Reservation Website

Open the PHP login page from your local web server, for example:

```text
http://localhost/reserve/index.php
```

Users registered from the desktop app can log in, create reservations, delete reservations, and submit feedback through the contact page.

## Recognition Flow

1. The administrator captures face samples through the desktop app.
2. The app detects faces with Haar Cascade and stores cropped grayscale samples.
3. The app trains an LBPH face recognition model and writes it to `model/model.yml`.
4. During camera monitoring, the app predicts detected faces against the trained model.
5. If a recognized user has a matching reservation for the location and time, the log state is saved as `Open`.
6. If the recognized user has no matching reservation, the log state is saved as `Closed`.
7. Repeated unknown detections trigger a warning record and save a snapshot under `data/Unknown/`.

## Notes and Limitations

- Recognition quality depends on sample quantity, lighting, camera angle, and whether the face is clearly visible.
- The default training workflow captures a small number of images per user.
- The project uses local files in `config/`, `data/`, and `model/` as part of the recognition state.
- SQL queries are currently built with string interpolation. Use parameterized queries before real deployment.
- Default database credentials and demo accounts should be changed before any non-local use.
- The PHP pages reference remote background assets, so network access may be needed for those images to load.
- The current virtual environment in this project may point to an old local Python path. Recreating the virtual environment is recommended.

## Development Notes

- UI layouts are stored as `.ui` files and loaded at runtime with `QUiLoader`.
- Camera location labels are set in `main.py`.
- Database behavior for the Python app is centralized in `sqls.py`.
- Reservation web pages are located in `reserve/` and use PHP sessions plus MySQL `mysqli`.

