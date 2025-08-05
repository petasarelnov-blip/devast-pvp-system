import os

# PvP Arena coordinates (Devast.io map is 0-149)
PVP_ARENA_CENTER_X = 75
PVP_ARENA_CENTER_Y = 75

# Two spawn positions in arena (opposite corners)
PVP_SPAWN_POSITIONS = [
    (70, 70),  # First player position
    (80, 80)   # Second player position
]

# Full gear items to give to players entering PvP (updated with Devast.io items)
FULL_GEAR_ITEMS = [
    "bullet_sniper*100",
    "energy_cells*200", 
    "laser_submachine*1",
    "ak47*1",
    "armor_tesla_2*1",
    "armor_fire_3*1"
]

# Messages in Russian
MESSAGES = {
    "no_sleeping_bag": "❌ У вас нет спального мешка! Создайте спальный мешок перед входом в PvP режим.",
    "teleporting_to_pvp": "⚔️ Телепортируем вас на PvP арену! Удачи в бою!",
    "gear_given": "🎒 Вы получили полное снаряжение для PvP битвы!",
    "pvp_rules": "📋 Правила PvP: Сражайтесь честно, уважайте противников. Удачи!",
    "already_in_pvp": "⚠️ Вы уже находитесь в PvP режиме!",
    "pvp_system_info": "ℹ️ PvP система активна. Используйте !start_pvp для входа в арену.",
    "test_teleport": "🧪 Тест телепортации выполнен! Вы перемещены на координаты 0,0"
}

# Items that indicate a player has a sleeping bag/base
SLEEPING_BAG_ITEMS = ["sleeping_bag", "bed", "sleepingbag"]

# Database configuration
DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///pvp_system.db")
SESSION_SECRET = os.environ.get("SESSION_SECRET", "your-secret-key-here")
