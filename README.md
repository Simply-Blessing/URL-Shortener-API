# URL Shortening API

A simple RESTful API built with Flask that allows users to shorten long URLs.  
The API provides endpoints to **create, retrieve, update, and delete short URLs**, as well as **view statistics** on the number of times a short URL has been accessed.

---

## Features

- **Create a short URL** (`POST /shorten`)
- **Retrieve original URL** (`GET /shorten/<short_code>`)
- **Update a short URL** (`PUT /shorten/<short_code>`)
- **Delete a short URL** (`DELETE /shorten/<short_code>`)
- **Redirect to original URL** (`GET /<short_code>`)
- **View access statistics** (`GET /shorten/<short_code>/stats`)
- JSON responses are **pretty-printed** for readability
- URLs are stored in **SQLite** (`data.db`)
- Logging of actions and errors in `app.log`

---

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Simply-Blessing/URL-Shortener-API.git
cd URL-Shortener-API
```

2. Create a virtual environment:

```bash
python -m venv .venv
```

3. Activate the virtual environment:

```bash
# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

### Running the API

- Set environment variables:

```bash
export FLASK_APP=main.py
export FLASK_ENV=deployment
flask run
```

---

## API Endpoints

- Create a Short URL

```bash
curl -X POST http://127.0.0.1:5000/shorten \
     -H "Content-Type: application/json" \
     -d '{"original_url":"https://www.example.com"}
```

- Retrieve Original URL

```bash
curl http://127.0.0.1:5000/shorten/ABC123
```

- Update Short URL

```bash
curl -X PUT http://127.0.0.1:5000/shorten/ABC123 \
     -H "Content-Type: application/json" \
     -d '{"original_url":"https://www.new-url.com"}'

```

- Delete Short URL

```bash
curl -X DELETE http://127.0.0.1:5000/shorten/ABC123
```

- Redirect to Original URl

```bash
curl -v http://127.0.0.1:5000/ABC123
```

- View Access Statistics

```bash
curl http://127.0.0.1:5000/shorten/ABC123/stats
```

---

## ⚙️ Notes

- All URLs are validated for correct format before shortening.
- SQLite database: data.db.
- Logging: info and errors are saved in app.log and printed to console.
- Short codes are automatically generated (6 alphanumeric characters).

---

## Project Inspiration

[URL Shortening Service](https://roadmap.sh/projects/url-shortening-service)
