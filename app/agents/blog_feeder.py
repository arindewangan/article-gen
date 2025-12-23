from typing import Dict, Any
import requests
import base64
from app.agents.base_agent import BaseAgent
from app.core.profile_manager import WebsiteProfile

class BlogFeederAgent(BaseAgent):
    def __init__(self):
        super().__init__(name="BlogFeeder")

    def run(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        profile: WebsiteProfile = input_data.get("profile")
        final_html = input_data.get("final_html")
        seo_metadata = input_data.get("seo_metadata", {})
        
        self.log(f"Publishing to {profile.name} via {profile.tech_stack}...")
        
        if profile.tech_stack == "wordpress":
            result = self._publish_wordpress(profile, final_html, seo_metadata)
        elif profile.tech_stack == "custom_api":
            result = self._publish_custom_api(profile, final_html, seo_metadata)
        elif profile.tech_stack == "html":
             # HTML publishing is handled largely by media/FTP service usually, 
             # but we can implement a basic index.html overwrite or append here if needed.
             # For now, it's mostly about media upload in the current scope, 
             # but let's assume we upload the HTML file itself.
             result = self._publish_ftp_html(profile, final_html, seo_metadata)
        else:
            result = {"status": "error", "message": "Unknown Tech Stack"}
        
        return {
            **input_data,
            "publish_result": result
        }
    
    def verify_connection(self, profile: WebsiteProfile) -> Dict[str, Any]:
        """
        Tests the connection credentials for the given profile.
        """
        if profile.tech_stack == "wordpress":
            return self._verify_wordpress(profile)
        elif profile.tech_stack == "html":
            return self._verify_ftp(profile)
        elif profile.tech_stack == "custom_api":
             return self._verify_custom_api(profile)
        return {"status": "error", "message": "Unknown tech stack"}

    def _verify_wordpress(self, profile: WebsiteProfile) -> Dict:
        try:
            url = f"{profile.url.rstrip('/')}/wp-json/wp/v2/users/me"
            credentials = f"{profile.credentials.get('username')}:{profile.credentials.get('password')}"
            token = base64.b64encode(credentials.encode()).decode()
            headers = {
                "Authorization": f"Basic {token}",
                "Content-Type": "application/json"
            }
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                return {"status": "success", "message": f"Connected to WordPress as {response.json().get('name')}"}
            elif response.status_code == 401:
                return {"status": "error", "message": "Invalid Credentials"}
            else:
                return {"status": "error", "message": f"HTTP {response.status_code}: {response.text}"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _verify_ftp(self, profile: WebsiteProfile) -> Dict:
        import ftplib
        try:
            host = profile.media_config.get("host")
            port = int(profile.media_config.get("port") or 21)
            method = profile.media_config.get("method", "ftp")
            user = profile.credentials.get("username")
            passwd = profile.credentials.get("password")
            
            if method == 'sftp':
                import paramiko
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                try:
                    port = int(profile.media_config.get("port") or 22)
                    ssh.connect(host, port=port, username=user, password=passwd, timeout=10)
                    sftp = ssh.open_sftp()
                    sftp.listdir('.')
                    sftp.close()
                    ssh.close()
                    return {"status": "success", "message": "SFTP Connection Established"}
                except Exception as e:
                    return {"status": "error", "message": f"SFTP Failed: {str(e)}"}
            else:
                # Standard FTP
                ftp = ftplib.FTP()
                ftp.connect(host, port, timeout=10)
                ftp.login(user=user, passwd=passwd)
                ftp.voidcmd("NOOP")
                ftp.quit()
                return {"status": "success", "message": f"FTP Connection Established on port {port}"}
        except Exception as e:
            return {"status": "error", "message": f"FTP Failed: {str(e)}"}


    def _verify_custom_api(self, profile: WebsiteProfile) -> Dict:
        # Hard to verify a custom API without a specific endpoint, but we can try a HEAD or GET
        try:
            url = profile.url
            headers = profile.credentials
            requests.get(url, headers=headers, timeout=5)
            # If it doesn't throw connection error, we assume it's reachable.
            # Status code might be 404 or 405, but server exists.
            return {"status": "success", "message": "Endpoint is reachable"}
        except Exception as e:
            return {"status": "error", "message": str(e)}

    def _publish_wordpress(self, profile: WebsiteProfile, content: str, meta: Dict) -> Dict:
        try:
            url = f"{profile.url.rstrip('/')}/wp-json/wp/v2/posts"
            credentials = f"{profile.credentials.get('username')}:{profile.credentials.get('password')}"
            token = base64.b64encode(credentials.encode()).decode()
            headers = {
                "Authorization": f"Basic {token}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "title": meta.get("title"),
                "content": content,
                "status": "publish",
                "slug": meta.get("slug"),
                "categories": [input_data.get("category")] if "category" in meta else [], 
                "tags": input_data.get("tags") if "tags" in meta else []
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            data = response.json()
            return {"status": "success", "url": data.get("link")}
            
        except Exception as e:
            return {"status": "error", "message": f"WordPress Publish Failed: {str(e)}"}

    def _publish_custom_api(self, profile: WebsiteProfile, content: str, meta: Dict) -> Dict:
        try:
            url = profile.url
            headers = profile.credentials
            
            payload = {
                "title": meta.get("title"),
                "content": content,
                "meta": meta
            }
            
            response = requests.post(url, json=payload, headers=headers, timeout=30)
            response.raise_for_status()
            return {"status": "success", "url": "Check target system"}
        except Exception as e:
             return {"status": "error", "message": f"Custom API Failed: {str(e)}"}

    def _publish_ftp_html(self, profile: WebsiteProfile, content: str, meta: Dict) -> Dict:
        # Simple upload of a hash-name html file
        import ftplib
        import io
        try:
            host = profile.media_config.get("host")
            port = int(profile.media_config.get("port") or 21)
            method = profile.media_config.get("method", "ftp")
            user = profile.credentials.get("username")
            passwd = profile.credentials.get("password")
            target_dir = profile.media_config.get("target_dir", ".")
            url_base = profile.media_config.get("public_url_base", "")
            
            filename = f"{meta.get('slug', 'post')}.html"
            
            # Apply Template if exists
            if profile.template and "{{content}}" in profile.template:
                final_output = profile.template.replace("{{content}}", content)
                final_output = final_output.replace("{{title}}", meta.get("title", ""))
                # Could replace other meta here
            else:
                 final_output = content # Fallback to just the fragment

            bio = io.BytesIO(final_output.encode('utf-8'))

            
            if method == 'sftp':
                import paramiko
                port = int(profile.media_config.get("port") or 22)
                ssh = paramiko.SSHClient()
                ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
                ssh.connect(host, port=port, username=user, password=passwd)
                sftp = ssh.open_sftp()
                try:
                    sftp.chdir(target_dir)
                except IOError:
                    # Try to create? Or just fail.
                    pass
                sftp.putfo(bio, filename)
                sftp.close()
                ssh.close()
            else:
                with ftplib.FTP() as ftp:
                    ftp.connect(host, port)
                    ftp.login(user=user, passwd=passwd)
                    ftp.cwd(target_dir)
                    ftp.storbinary(f"STOR {filename}", bio)
            
            return {"status": "success", "url": f"{url_base.rstrip('/')}/{filename}"}
        except Exception as e:
            return {"status": "error", "message": f"FTP/SFTP Publish Failed: {str(e)}"}

