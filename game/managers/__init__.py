"""
Managers modülü
"""
from game.managers.config_manager import ConfigManager, config
from game.managers.asset_manager import AssetManager
from game.managers.sound_manager import SoundManager
from game.managers.high_score_manager import HighScoreManager

__all__ = ['ConfigManager', 'config', 'AssetManager', 'SoundManager', 'HighScoreManager']

