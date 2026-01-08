"""
Oyun sabitleri (config'den yüklenen değerler)
"""
def _get_config():
    from game.managers.config_manager import config
    return config

_config = None
_constants_initialized = False

def _init_constants():
    global _config, _constants_initialized
    if not _constants_initialized:
        _config = _get_config()
        _constants_initialized = True
    
    return {
        'GAME_WIDTH': _config.get('display', 'game_width'),
        'GAME_HEIGHT': _config.get('display', 'game_height'),
        'CAMERA_WIDTH': _config.get('display', 'camera_width'),
        'CAMERA_HEIGHT': _config.get('display', 'camera_height'),
        'FPS': _config.get('display', 'fps'),
        'CAMERA_FPS': _config.get('display', 'camera_fps'),
        'POWER_UP_DURATION': _config.get('gameplay', 'power_up_duration'),
        'POWER_UP_SPAWN_INTERVAL': _config.get('gameplay', 'power_up_spawn_interval'),
        'BASE_ENEMY_SPAWN_RATE': _config.get('gameplay', 'base_enemy_spawn_rate'),
        'MIN_ENEMY_SPAWN_RATE': _config.get('gameplay', 'min_enemy_spawn_rate'),
        'LEVEL_SCORE_INCREMENT': _config.get('gameplay', 'level_score_increment'),
    }

_constants = _init_constants()
_constants['SCREEN_WIDTH'] = _constants['GAME_WIDTH'] + _constants['CAMERA_WIDTH']
_constants['SCREEN_HEIGHT'] = max(_constants['GAME_HEIGHT'], _constants['CAMERA_HEIGHT'])
GAME_WIDTH = _constants['GAME_WIDTH']
GAME_HEIGHT = _constants['GAME_HEIGHT']
CAMERA_WIDTH = _constants['CAMERA_WIDTH']
CAMERA_HEIGHT = _constants['CAMERA_HEIGHT']
SCREEN_WIDTH = _constants['SCREEN_WIDTH']
SCREEN_HEIGHT = _constants['SCREEN_HEIGHT']
FPS = _constants['FPS']
CAMERA_FPS = _constants['CAMERA_FPS']
POWER_UP_DURATION = _constants['POWER_UP_DURATION']
POWER_UP_SPAWN_INTERVAL = _constants['POWER_UP_SPAWN_INTERVAL']
BASE_ENEMY_SPAWN_RATE = _constants['BASE_ENEMY_SPAWN_RATE']
MIN_ENEMY_SPAWN_RATE = _constants['MIN_ENEMY_SPAWN_RATE']
LEVEL_SCORE_INCREMENT = _constants['LEVEL_SCORE_INCREMENT']

