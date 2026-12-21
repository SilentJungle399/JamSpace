import os
import random
import aiohttp
import re
import urllib.parse
import time
import motor.motor_asyncio
from aiohttp import web
import json
from ytmusicapi import YTMusic

from dotenv import load_dotenv

load_dotenv()

ytmusic = YTMusic()
mongo_uri = os.environ.get('MONGODB_URI')
if not mongo_uri:
	 raise RuntimeError('MONGODB_URI must be set in the environment')
mongo_client = motor.motor_asyncio.AsyncIOMotorClient(mongo_uri)
db = mongo_client.jamspace

app = web.Application()
route = web.RouteTableDef()

def format_result(song):
	return {
		"title": song['title'],
		"artist": song['artists'][0]['name'],
		"thumbnail": song['thumbnails'][0]['url'],
		"url": "https://youtube.com/watch?v=" + song['videoId'],
		"duration": song['duration'],
		"views": 0,
		"id": song['videoId'],
		"category": song['category'],
		"type": song['resultType'],
		"explicit": song.get("isExplicit", False)
	}

@route.get('/search')
async def search(request: web.Request):
	if os.getenv("PY_ENV") != "development":
		auth = request.headers.get('Authorization')
		if not auth:
			return web.Response(status=401, text='Missing Authorization header')
		elif auth != os.environ.get('YTMUSIC_SECRET'):
			return web.Response(status=403, text='Invalid Authorization header')

	query = request.query.get('q')
	if not query:
		return web.Response(status=400, text='Missing query parameter: q')

	results = ytmusic.search(query)
	if len(results) == 0:
		return web.Response(status=404, text='No results found')

	ret = list(map(format_result, filter(lambda x: x['resultType'] in ['song', 'video'] and len(x['artists']) > 0 and x.get("duration"), results)))

	return web.Response(status=200, text=json.dumps(ret), content_type='application/json')

@route.get('/suggestion')
async def suggestion(request: web.Request):
	if os.getenv("PY_ENV") != "development":
		auth = request.headers.get('Authorization')
		if not auth:
			return web.Response(status=401, text='Missing Authorization header')
		elif auth != os.environ.get('YTMUSIC_SECRET'):
			return web.Response(status=403, text='Invalid Authorization header')

	query = request.query.get('id')
	if not query:
		return web.Response(status=400, text='Missing query parameter: id')

	result = random.choice(list(filter(lambda x: x['videoId'] != query, ytmusic.get_watch_playlist(query)['tracks']))[:5])

	return web.Response(status=200, text=json.dumps({
		"title": result['title'],
		"artist": result['artists'][0]['name'],
		"thumbnail": result['thumbnail'][0]['url'],
		"url": "https://youtube.com/watch?v=" + result['videoId'],
		"duration": result['length'],
		"views": 0,
		"id": result['videoId'],
	}), content_type='application/json')


app.add_routes(route)
web.run_app(app, port = 8080 if os.getenv("PY_ENV") == "development" else 25690)
