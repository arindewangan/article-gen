import os
import ftplib
from urllib.parse import urlparse

class MediaService:
    @staticmethod
    def upload_media(source_path: str, profile_config: dict) -> str:
        """
        Uploads media based on the profile configuration.
        """
        method = profile_config.get("method", "local")
        
        if method == "ftp":
            try:
                host = profile_config.get("host")
                user = profile_config.get("username")
                passwd = profile_config.get("password")
                target_dir = profile_config.get("target_dir", "/public_html/images")
                public_url_base = profile_config.get("public_url_base", "http://example.com/images")
                
                filename = os.path.basename(source_path)
                
                # Connect and Upload
                with ftplib.FTP(host) as ftp:
                    ftp.login(user=user, passwd=passwd)
                    ftp.cwd(target_dir)
                    with open(source_path, 'rb') as f:
                        ftp.storbinary(f"STOR {filename}", f)
                
                return f"{public_url_base.rstrip('/')}/{filename}"
            except Exception as e:
                print(f"FTP Upload failed: {e}")
                return ""
                
        return f"http://localhost:8000/static/{source_path}"

