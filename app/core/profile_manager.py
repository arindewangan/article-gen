import json
import os
import uuid
from typing import List, Optional, Dict
from pydantic import BaseModel
from .config import Config

class WebsiteProfile(BaseModel):
    id: str
    name: str
    url: str
    tech_stack: str  # wordpress, html (ftp), custom_api, sql
    credentials: Dict[str, str] = {} # {api_key, username, password, host, port, db_connection_string}
    media_config: Dict[str, str] = {} # {source: ftp/api, path, credentials}
    template: Optional[str] = "" # For HTML/FTP sites
    default_author: Optional[str] = None


class ProfileManager:
    def __init__(self):
        self.file_path = Config.PROFILES_PATH
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.file_path):
            os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
            with open(self.file_path, 'w') as f:
                json.dump([], f)

    def _read_profiles(self) -> List[Dict]:
        try:
            with open(self.file_path, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_profiles(self, profiles: List[Dict]):
        with open(self.file_path, 'w') as f:
            json.dump(profiles, f, indent=4)

    def create_profile(self, profile_data: WebsiteProfile) -> WebsiteProfile:
        if not profile_data.id:
            profile_data.id = str(uuid.uuid4())
        
        profiles = self._read_profiles()
        # Remove existing if present (Update logic)
        profiles = [p for p in profiles if p['id'] != profile_data.id]
        
        profiles.append(profile_data.dict())
        self._save_profiles(profiles)
        return profile_data


    def get_profile(self, profile_id: str) -> Optional[WebsiteProfile]:
        profiles = self._read_profiles()
        for p in profiles:
            if p['id'] == profile_id:
                return WebsiteProfile(**p)
        return None

    def list_profiles(self) -> List[WebsiteProfile]:
        return [WebsiteProfile(**p) for p in self._read_profiles()]

    def delete_profile(self, profile_id: str) -> bool:
        profiles = self._read_profiles()
        initial_len = len(profiles)
        profiles = [p for p in profiles if p['id'] != profile_id]
        if len(profiles) < initial_len:
            self._save_profiles(profiles)
            return True
        return False
