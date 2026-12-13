import requests
import re
 
# ============================================================
# LISTA DE CANALES
# ============================================================
 
canales_a_buscar = {
    "TVO": "https://tvocanal23.com/tvo-en-vivo/"
}
 
 
def get_m3u8(url):
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/110.0.0.0 Safari/537.36",
        "Referer": "https://famelack.com/"
    }
 
    # Si la URL ya es un stream m3u8
    if url.endswith(".m3u8") or ".m3u8?" in url:
        return url
 
    try:
        response = requests.get(url, headers=headers, timeout=15)
 
        # Buscar enlaces m3u8 directamente en el HTML
        links = re.findall(
            r'(https?://[^\s\'"]+\.m3u8[^\s\'"]*)',
            response.text
        )
 
        if links:
            return links[0]
 
        # Buscar iframe
        iframe_match = re.search(
            r'<iframe[^>]+src=["\']([^"\']+)["\']',
            response.text,
            re.IGNORECASE
        )
 
        if iframe_match:
            iframe_url = iframe_match.group(1)
 
            if iframe_url.startswith("//"):
                iframe_url = "https:" + iframe_url
 
            print(f"  ↳ Revisando iframe: {iframe_url}")
 
            iframe_response = requests.get(
                iframe_url,
                headers=headers,
                timeout=10
            )
 
            links_iframe = re.findall(
                r'(https?://[^\s\'"]+\.m3u8[^\s\'"]*)',
                iframe_response.text
            )
 
            if links_iframe:
                return links_iframe[0]
 
    except Exception as e:
        print(f"\nError en {url}")
        print(e)
 
    return None
 
 
# ============================================================
# CREAR M3U
# ============================================================
 
with open("lista.m3u", "w", encoding="utf-8") as f:
    f.write("#EXTM3U\n")
 
print("\n--- Actualizando tu lista ---\n")
 
for nombre, url in canales_a_buscar.items():
    print(f"Procesando {nombre}...", end=" ")
 
    resultado = get_m3u8(url)
 
    if resultado:
        with open("lista.m3u", "a", encoding="utf-8") as f:
            f.write(f"#EXTINF:-1,{nombre}\n")
            f.write(f"{resultado}\n")
 
        print("✅")
        print(f"   Stream encontrado: {resultado}")
 
    else:
        print("❌")
        print("   No se encontró ningún .m3u8")
 
print("\n--- ¡Listo! ---")
