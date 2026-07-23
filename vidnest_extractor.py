import json
import asyncio
from typing import Dict, Any, List
from curl_cffi import requests

class VidnestExtractor:
    def __init__(self):
        # The custom substitution alphabet used by VidNest to obfuscate payloads
        self.alpha = "RB0fpH8ZEyVLkv7c2i6MAJ5u3IKFDxlS1NTsnGaqmXYdUrtzjwObCgQP94hoeW+/="
        self.base_url = "https://new.vidnest.fun"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Origin": "https://vidnest.fun",
            "Referer": "https://vidnest.fun/",
        }

    def _decode(self, data: str) -> str:
        """Decrypts the VidNest custom base64-like payload."""
        table = {ch: idx for idx, ch in enumerate(self.alpha)}
        result = []
        i = 0
        while i < len(data):
            chunk = data[i:i+4]
            while len(chunk) < 4:
                chunk += "="
            i += 4

            indices = [table.get(c, 64) for c in chunk]
            l0, l1, l2, l3 = indices

            result.append((l0 << 2) | (l1 >> 4))
            if l2 != 64:
                result.append(((l1 & 15) << 4) | (l2 >> 2))
            if l3 != 64:
                result.append(((l2 & 3) << 6) | l3)

        return bytes(result).decode("utf-8", errors="replace")

    async def extract_movie(self, tmdb_id: str) -> List[Dict[str, Any]]:
        """Extracts streaming links for a movie."""
        return await self._fetch_streams(f"{self.base_url}/hollymoviehd/movie/{tmdb_id}")

    async def extract_tv(self, tmdb_id: str, season: str, episode: str) -> List[Dict[str, Any]]:
        """Extracts streaming links for a TV show."""
        return await self._fetch_streams(f"{self.base_url}/hollymoviehd/tv/{tmdb_id}/{season}/{episode}")

    async def _fetch_streams(self, url: str) -> List[Dict[str, Any]]:
        async with requests.AsyncSession(impersonate="chrome120") as session:
            res = await session.get(url, headers=self.headers)
            
            if res.status_code != 200:
                print(f"VidNest Error: {res.status_code}")
                return []

            payload = res.json()
            if payload.get("encrypted"):
                decrypted_str = self._decode(payload["data"])
                try:
                    data = json.loads(decrypted_str)
                    return data.get("streams", [])
                except json.JSONDecodeError:
                    print("Failed to parse decrypted JSON")
                    return []
            else:
                return payload.get("streams", [])

# Quick Test
if __name__ == "__main__":
    async def run_test():
        extractor = VidnestExtractor()
        print("Testing Vidnest Movie Extraction (Deadpool: 533535)...")
        streams = await extractor.extract_movie("533535")
        for s in streams:
            print(f"- [{s.get('type')}] {s.get('language')}: {s.get('url')}")

    asyncio.run(run_test())
