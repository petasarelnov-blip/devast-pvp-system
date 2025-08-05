from app import db
from datetime import datetime
from sqlalchemy import JSON

class Player(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    gid = db.Column(db.Integer, unique=True, nullable=False)  # Game ID from Devast.io
    login = db.Column(db.String(64), nullable=True)
    name = db.Column(db.String(64), nullable=True)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    inventory = db.Column(JSON, nullable=True)
    position_x = db.Column(db.Float, nullable=True)
    position_y = db.Column(db.Float, nullable=True)
    has_sleeping_bag = db.Column(db.Boolean, default=False)
    in_pvp_mode = db.Column(db.Boolean, default=False)
    pvp_sessions = db.relationship('PvPSession', backref='player', lazy=True)

class PvPSession(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    player_gid = db.Column(db.Integer, db.ForeignKey('player.gid'), nullable=False)
    start_time = db.Column(db.DateTime, default=datetime.utcnow)
    end_time = db.Column(db.DateTime, nullable=True)
    kills = db.Column(db.Integer, default=0)
    deaths = db.Column(db.Integer, default=0)
    gear_given = db.Column(JSON, nullable=True)
    
class GameState(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    players_online = db.Column(db.Integer, default=0)
    game_data = db.Column(JSON, nullable=True)
    
class SystemLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    level = db.Column(db.String(20), nullable=False)  # INFO, WARNING, ERROR
    message = db.Column(db.Text, nullable=False)
    player_gid = db.Column(db.Integer, nullable=True)
    action = db.Column(db.String(64), nullable=True)  # start_pvp, teleport, gear_given, etc.
