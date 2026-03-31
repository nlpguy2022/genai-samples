import yaml
from pathlib import Path
from typing import Dict, Any

class ModelConfigLoader:

    def __init__(self, config_path: str):
        self.config_path = Path(config_path)
        self.config_data = None

    def load(self) -> Dict[str, Any]:
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r', encoding='utf-8') as f:
            self.config_data = yaml.safe_load(f)

        return self.config_data

    def get_model_params(self) -> Dict[str, Any]:
        if self.config_data is None:
            self.load()

        return self.config_data.get('model_params', {})

    def get(self, key: str, default=None) -> Any:
        if self.config_data is None:
            self.load()

        return self.config_data.get(key, default)
    

class PromptLoader:

    def __init__(self, prompt_path: str):
        self.prompt_path = Path(prompt_path)
        self.prompt_data = None

    def load(self) -> Dict[str, Any]:
        if not self.prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {self.prompt_path}")

        with open(self.prompt_path, 'r', encoding='utf-8') as f:
            self.prompt_data = yaml.safe_load(f)

        return self.prompt_data

    def get_system_prompt(self) -> str:
        if self.prompt_data is None:
            self.load()

        return self.prompt_data['system_prompt']['template']

    def get_user_prompt(self, **kwargs) -> str:
        if self.prompt_data is None:
            self.load()

        template = self.prompt_data['user_prompt']['template']
        return template.format(**kwargs) if kwargs else template