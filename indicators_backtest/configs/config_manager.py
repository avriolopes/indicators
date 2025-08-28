import json
import os
from typing import Any, Dict
from utils.logger import Logger

class ConfigManager:
    def __init__(self, config_path: str = 'configs/config.json', logger: Logger = None):
        self.config_path = config_path
        self.logger = logger or Logger()
        self.config = self.load_config()

    def load_config(self) -> Dict[str, Any]:
        if not os.path.exists(self.config_path):
            self.logger.log(f"Config file {self.config_path} does not exist.", "ERROR")
            raise FileNotFoundError(f"Config file {self.config_path} not found.")
        
        try:
            with open(self.config_path, 'r') as file:
                config = json.load(file)
            self.logger.log(f"Config loaded successfully from {self.config_path}", "INFO")
            return config
        except json.JSONDecodeError as e:
            self.logger.log(f"Error parsing config file: {e}", "ERROR")
            raise
        except Exception as e:
            self.logger.log(f"Unexpected error loading config: {e}", "ERROR")
            raise

    def get_indicators_config(self) -> Dict[str, Any]:
        return self.config.get('indicators', {})
