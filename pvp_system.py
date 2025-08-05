from flask import request, jsonify, render_template, redirect, url_for, flash
from app import app, db, logger
from models import Player, PvPSession, GameState, SystemLog
from config import *
import random
import json
from datetime import datetime

# Store commands to send back to the game
pending_commands = []

def log_system_event(level, message, player_gid=None, action=None):
    """Log system events to database"""
    log_entry = SystemLog(
        level=level,
        message=message,
        player_gid=player_gid,
        action=action
    )
    db.session.add(log_entry)
    db.session.commit()
    logger.info(f"[{level}] {message}")

def has_sleeping_bag(inventory):
    """Check if player has a sleeping bag in inventory"""
    if not inventory:
        return False
    
    for item in inventory:
        if isinstance(item, dict) and 'name' in item:
            if item['name'].lower() in SLEEPING_BAG_ITEMS:
                return True
        elif isinstance(item, str):
            if item.lower() in SLEEPING_BAG_ITEMS:
                return True
    return False

def add_command(command):
    """Add command to be sent back to the game"""
    global pending_commands
    pending_commands.append(command)
    logger.debug(f"Added command: {command}")

def process_chat_command(player_data, message):
    """Process chat commands from players"""
    if not message.startswith('!'):
        return
    
    command = message.lower().strip()
    player_gid = player_data.get('gid')
    player_login = player_data.get('login', '')
    
    if command == '!test':
        logger.info(f"Player {player_gid} ({player_login}) requested test teleport")
        
        # Test teleport to 0,0
        add_command(f"!teleport=0:0")
        add_command(f"!message-to={player_gid}:[{player_login}]:🧪 Тест телепортации! Вы перемещены на координаты 0,0")
        
        log_system_event("INFO", f"Player {player_gid} used test teleport command", player_gid, "test_teleport")
        return
    
    if command == '!start_pvp':
        logger.info(f"Player {player_gid} ({player_login}) requested PvP")
        
        # Get or create player record
        player = Player.query.filter_by(gid=player_gid).first()
        if not player:
            player = Player(
                gid=player_gid,
                login=player_login,
                name=player_data.get('name', ''),
                inventory=player_data.get('inventory', []),
                position_x=player_data.get('x', 0),
                position_y=player_data.get('y', 0)
            )
            db.session.add(player)
        else:
            player.last_seen = datetime.utcnow()
            player.inventory = player_data.get('inventory', [])
            player.position_x = player_data.get('x', 0)
            player.position_y = player_data.get('y', 0)
        
        # Check if player already in PvP
        if player.in_pvp_mode:
            add_command(f"!message-to={player_gid}:[{player_login}]:{MESSAGES['already_in_pvp']}")
            db.session.commit()
            return
        
        # Check for sleeping bag
        player.has_sleeping_bag = has_sleeping_bag(player.inventory)
        
        if not player.has_sleeping_bag:
            add_command(f"!message-to={player_gid}:[{player_login}]:{MESSAGES['no_sleeping_bag']}")
            log_system_event("WARNING", f"Player {player_gid} tried to enter PvP without sleeping bag", player_gid, "pvp_denied")
        else:
            # Get spawn position (alternate between two positions)
            active_pvp_players = Player.query.filter_by(in_pvp_mode=True).count()
            spawn_pos = PVP_SPAWN_POSITIONS[active_pvp_players % len(PVP_SPAWN_POSITIONS)]
            
            # Teleport to PvP arena using correct Devast.io format
            add_command(f"!teleport={spawn_pos[0]}:{spawn_pos[1]}")
            add_command(f"!message-to={player_gid}:[{player_login}]:{MESSAGES['teleporting_to_pvp']}")
            
            # Give full gear
            for item in FULL_GEAR_ITEMS:
                add_command(f"!item-to={player_gid}:[{player_login}]:{item}")
            
            add_command(f"!message-to={player_gid}:[{player_login}]:{MESSAGES['gear_given']}")
            add_command(f"!message-to={player_gid}:[{player_login}]:{MESSAGES['pvp_rules']}")
            
            # Update player status
            player.in_pvp_mode = True
            
            # Create PvP session
            pvp_session = PvPSession(
                player_gid=player_gid,
                gear_given=FULL_GEAR_ITEMS
            )
            db.session.add(pvp_session)
            
            log_system_event("INFO", f"Player {player_gid} entered PvP arena", player_gid, "pvp_started")
        
        db.session.commit()

@app.route('/devast', methods=['POST', 'GET'])
def handle_devast_webhook():
    """Handle webhook from Devast.io game"""
    logger.info(f"DEVAST ENDPOINT HIT! Method: {request.method}")
    logger.info(f"Headers: {dict(request.headers)}")
    logger.info(f"URL: {request.url}")
    logger.info(f"Remote IP: {request.remote_addr}")
    
    if request.method == 'GET':
        return jsonify({
            "status": "webhook ready", 
            "endpoint": "/devast",
            "message": "POST here with game data"
        })
    
    try:
        # Try different ways to get data
        raw_data = request.get_data()
        logger.info(f"Raw request data: {raw_data}")
        
        if request.is_json:
            data = request.get_json()
        else:
            # Try to parse as JSON manually
            try:
                data = json.loads(raw_data.decode('utf-8'))
            except:
                data = None
        
        logger.info(f"Parsed data: {data}")
        
        if not data:
            logger.warning("No valid JSON data received")
            return jsonify({"type": "commands", "content": []})
        
        return handle_devast_webhook_data(data)
        
    except Exception as e:
        logger.error(f"Error processing webhook: {str(e)}")
        import traceback
        logger.error(f"Full traceback: {traceback.format_exc()}")
        return jsonify({"type": "commands", "content": []})

@app.route('/')
def index():
    """Main dashboard page"""
    # Get recent statistics
    total_players = Player.query.count()
    active_pvp_sessions = PvPSession.query.filter(PvPSession.end_time.is_(None)).count()
    recent_logs = SystemLog.query.order_by(SystemLog.timestamp.desc()).limit(10).all()
    recent_players = Player.query.order_by(Player.last_seen.desc()).limit(5).all()
    
    stats = {
        'total_players': total_players,
        'active_pvp_sessions': active_pvp_sessions,
        'players_with_sleeping_bags': Player.query.filter_by(has_sleeping_bag=True).count(),
        'total_pvp_sessions': PvPSession.query.count()
    }
    
    return render_template('index.html', 
                         stats=stats, 
                         recent_logs=recent_logs,
                         recent_players=recent_players,
                         config=globals())

@app.route('/players')
def players():
    """Players management page"""
    players = Player.query.order_by(Player.last_seen.desc()).all()
    return render_template('players.html', players=players)

@app.route('/logs')
def logs():
    """System logs page"""
    page = request.args.get('page', 1, type=int)
    logs = SystemLog.query.order_by(SystemLog.timestamp.desc()).paginate(
        page=page, per_page=50, error_out=False)
    return render_template('logs.html', logs=logs)

@app.route('/config', methods=['GET', 'POST'])
def config_page():
    """Configuration page"""
    if request.method == 'POST':
        # Update configuration (в реальном приложении сохранить в БД)
        flash('Настройки обновлены успешно!', 'success')
        return redirect(url_for('config_page'))
    
    return render_template('config.html', config=globals())

@app.route('/test-webhook', methods=['POST'])
def test_webhook():
    """Test webhook endpoint with fake data"""
    test_data = {
        "players": [
            {
                "gid": 1,
                "login": "test_player",
                "name": "Test Player",
                "x": 50,
                "y": 50,
                "inventory": ["sleeping_bag", "wood", "stone"],
                "chat": [{"message": "!start_pvp"}]
            }
        ]
    }
    
    logger.info("🧪 Testing webhook with fake data")
    
    # Process test data
    return handle_devast_webhook_data(test_data)

def handle_devast_webhook_data(data):
    """Process webhook data (separated for testing)"""
    global pending_commands
    
    try:
        logger.info(f"📡 Processing data! Players: {len(data.get('players', []))}")
        
        # Save game state
        game_state = GameState(
            players_online=len(data.get('players', [])),
            game_data=data
        )
        db.session.add(game_state)
        
        # Process each player
        for player_data in data.get('players', []):
            # Update or create player record
            player_gid = player_data.get('gid', player_data.get('id'))
            if player_gid:
                player = Player.query.filter_by(gid=player_gid).first()
                if not player:
                    player = Player(
                        gid=player_gid,
                        login=player_data.get('login', ''),
                        name=player_data.get('name', ''),
                        inventory=player_data.get('inventory', []),
                        position_x=player_data.get('x', 0),
                        position_y=player_data.get('y', 0)
                    )
                    db.session.add(player)
                    logger.info(f"👤 New player: {player_gid} ({player_data.get('login', 'No login')})")
                else:
                    player.last_seen = datetime.utcnow()
                    player.inventory = player_data.get('inventory', [])
                    player.position_x = player_data.get('x', 0)
                    player.position_y = player_data.get('y', 0)
                    player.login = player_data.get('login', player.login or '')
                    player.name = player_data.get('name', player.name or '')
            
            # Check for chat messages
            if 'chat' in player_data:
                for chat_msg in player_data['chat']:
                    message = ""
                    if isinstance(chat_msg, dict) and 'message' in chat_msg:
                        message = chat_msg['message']
                    elif isinstance(chat_msg, str):
                        message = chat_msg
                    
                    if message:
                        logger.info(f"💬 Chat from {player_gid}: {message}")
                        process_chat_command(player_data, message)
        
        db.session.commit()
        
        # Prepare response
        response = {
            "type": "commands",
            "content": pending_commands.copy()
        }
        
        if pending_commands:
            logger.info(f"🎮 Sending {len(pending_commands)} commands")
            for cmd in pending_commands:
                logger.info(f"  📤 {cmd}")
        
        pending_commands.clear()
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"❌ Error processing data: {str(e)}")
        db.session.rollback()
        return jsonify({"type": "commands", "content": []})

@app.route('/status')
def status():
    """Simple status check page"""
    return jsonify({
        "status": "active",
        "webhook_endpoint": "/devast",
        "port": 5000,
        "message": "PvP система работает! Используйте !test для проверки подключения."
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
