from flask import Flask,request,Response,redirect
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json,logging, random, string
import validators

logging.basicConfig(
    level = logging.INFO,
    format='%(asctime)s %(levelname)s %(message)s',
    handlers=[
        logging.FileHandler("app.log"), # log file 
        logging.StreamHandler()  # console output
    ]
)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///data.db'
db = SQLAlchemy(app)

class URLShort(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    original_url = db.Column(db.String(500), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)
    createdAt = db.Column(db.DateTime, default=datetime.now)
    updatedAt = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now) 
    access_stats = db.Column(db.Integer, default=0)

with app.app_context():
    db.create_all()

def json_response(data,status=200):
    return Response(
        json.dumps(data,indent=4),
        status=status,
        mimetype='application/json'
    )

def generate_short_code():
    characters = string.ascii_letters + string.digits
    while True:
        short_code = ''
        for _ in range(6):
            comp_code = random.choice(characters)
            short_code += comp_code
        exists = URLShort.query.filter_by(short_code=short_code).first()
        if not exists:
            return short_code

@app.route('/shorten',methods=['POST'])
def create_short_url():
    data = request.get_json()
    if data is None or 'original_url' not in data:
        return json_response({
            'error':'original_url is required'
        },status=400)
    else:
        try:
            # extract the url string from input first
            original_url = data['original_url']
            # Validate URL
            if not validators.url(original_url):
                return json_response({
                    'error':'Invalid URL format'
                },status=400)
            if URLShort.query.filter_by(original_url=original_url).first():
                    return json_response({
                        'error':'URL already exists'
                    },status=400)
            new_url = URLShort(
            original_url = data['original_url'],
            short_code = generate_short_code()
            )
            logging.info(f"Creating short URL for {new_url.original_url}")
            db.session.add(new_url)
            db.session.commit()
            output={
                'id': new_url.id,
                'url': new_url.original_url,
                'shortCode': new_url.short_code,
                'createdAt': new_url.createdAt.isoformat(),
                'updatedAt': new_url.updatedAt.isoformat()
            }
            return json_response(output)
        except Exception as e:
            db.session.rollback()
            logging.error(f"Error creating short URL")
            return json_response({
                'error': "Shorten URL could not be created",
                'details': str(e)
            }, status = 500)

@app.route('/shorten/<short_code>',methods=['GET'])
def get_original_url(short_code):
    '''
    Retrieve all original URLs from shorten.
    Optional query parameter 'search' can filter URLs by original URL or short code.
    Example: GET /shorten?search=example
    '''
    query = URLShort.query.filter_by(short_code=short_code).first_or_404()
    db.session.commit()
    output ={
        'id': query.id,
        'url': query.original_url,
        'shortCode': query.short_code,
        'createdAt': query.createdAt.isoformat(),
        'updatedAt': query.updatedAt.isoformat()
        }
    return json_response(output)

@app.route('/shorten/<short_code>',methods=['PUT'])
def update_short_url(short_code):
    shorten_url =  URLShort.query.filter_by(short_code=short_code).first_or_404()
    updated_url = request.get_json()
    if not updated_url:
        return json_response({
            'error':'No data provided for update'
        },status=400)
    try:
        if 'original_url' in updated_url:
            if not validators.url(updated_url['original_url']):
                return json_response({
                    'error':'Invalid URL format'
                },status=400)
            shorten_url.original_url = updated_url['original_url']
        db.session.commit()
        output={
            'id': shorten_url.id,
            'url': shorten_url.original_url,
            'shortCode': shorten_url.short_code,
            'createdAt': shorten_url.createdAt.isoformat(),
            'updatedAt': shorten_url.updatedAt.isoformat()
        }
        return json_response(output)
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error updating short URL")
        return json_response({
            'error': "Shorten URL could not be updated",
            'details': str(e)
        }, status = 500)    
    
@app.route('/shorten/<short_code>',methods=['DELETE'])
def delete_short_url(short_code):
    del_url = URLShort.query.filter_by(short_code=short_code).first_or_404()
    try:
        db.session.delete(del_url)
        db.session.commit()
        return '',204
    except Exception as e:
        db.session.rollback()
        logging.exception(f"Failed to delete url with ID{del_url.id}")
        return json_response({
            'error':'URL could not be deleted',
            'details': str(e)
        },status=500)

@app.route('/<short_code>',methods=['GET'])
def redirect_url(short_code):
    url_entry = URLShort.query.filter_by(short_code=short_code).first_or_404()
    try:
        url_entry.access_stats += 1
        db.session.commit()
        return redirect(url_entry.original_url)
    except Exception as e:
        db.session.rollback()
        logging.error(f"Error during redirection for short code {short_code}")
        return json_response({
            'error':'Redirection failed',
            'details': str(e)
        },status=500)

@app.route('/shorten/<short_code>/stats',methods=['GET'])
def get_short_url_stats(short_code):
    stats_url = URLShort.query.filter_by(short_code=short_code).first_or_404()    
    try:
        output={
            'id': stats_url.id,
            'url': stats_url.original_url,
            'shortCode': stats_url.short_code,
            'createdAt': stats_url.createdAt.isoformat(),
            'updatedAt': stats_url.updatedAt.isoformat(),
            'accessCount': stats_url.access_stats
        }
        return json_response(output)
    except Exception as e:
        logging.error(f"Error retrieving stats for short code {short_code}")
        return json_response({
            'error':'Could not retrieve stats',
            'details': str(e)
        },status=500)