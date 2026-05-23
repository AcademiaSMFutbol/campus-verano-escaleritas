#!/usr/bin/env python3
"""
Inserta el bloque YouTube de Academia SM Fútbol antes del CTA final
en los posts de captación del blog de academiasmfutbol.com.

Uso:
    export WP_TOKEN="tu_application_password_aqui"
    python3 add-youtube-block.py

Genera el token en: https://wordpress.com/me/security/application-passwords
"""

import requests
import sys

TOKEN = __import__("os").environ.get("WP_TOKEN", "")
SITE = "academiasmfutbol2.wordpress.com"
BASE = f"https://public-api.wordpress.com/wp/v2/sites/{SITE}"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json",
}

# Posts de captación con CTA verde (5996 ya actualizado)
POST_IDS = [
    5995, 5994, 5993, 5992, 5991, 5985, 5984,
    5983, 5982, 5981, 5980, 5972, 5971, 5970,
    5969, 5968, 5961, 5960,
]

YOUTUBE_BLOCK = """\
<!-- wp:separator -->
<hr class="wp-block-separator has-alpha-channel-opacity"/>
<!-- /wp:separator -->

<!-- wp:group {"style":{"color":{"background":"#0d2e0f"},"spacing":{"padding":{"top":"var:preset|spacing|40","bottom":"var:preset|spacing|40","left":"var:preset|spacing|40","right":"var:preset|spacing|40"}},"border":{"radius":"12px"}},"layout":{"type":"constrained"}} -->
<div class="wp-block-group has-background" style="border-radius:12px;background-color:#0d2e0f;padding-top:var(--wp--preset--spacing--40);padding-right:var(--wp--preset--spacing--40);padding-bottom:var(--wp--preset--spacing--40);padding-left:var(--wp--preset--spacing--40)">
<!-- wp:paragraph {"align":"center","style":{"typography":{"fontSize":"28px","fontWeight":"700"},"color":{"text":"#ffffff"}}} -->
<p class="has-text-align-center" style="font-size:28px;font-weight:700;color:#ffffff">📺 ¿Prefieres aprender viendo?</p>
<!-- /wp:paragraph -->
<!-- wp:paragraph {"align":"center","style":{"color":{"text":"#81c784"}}} -->
<p class="has-text-align-center" style="color:#81c784">Ejercicios reales, metodología MEC y sesiones de Academia SM Fútbol en nuestro canal de YouTube.</p>
<!-- /wp:paragraph -->
<!-- wp:buttons {"layout":{"type":"flex","justifyContent":"center"}} -->
<div class="wp-block-buttons">
<!-- wp:button {"style":{"color":{"background":"#2e7d32"},"border":{"radius":"8px"},"spacing":{"padding":{"top":"12px","bottom":"12px","left":"28px","right":"28px"}}}} -->
<div class="wp-block-button"><a class="wp-block-button__link has-background wp-element-button" href="https://youtube.com/@academiasmfutbol" target="_blank" rel="noreferrer noopener" style="border-radius:8px;background-color:#2e7d32;padding-top:12px;padding-right:28px;padding-bottom:12px;padding-left:28px">▶️ Ver canal de YouTube</a></div>
<!-- /wp:button -->
</div>
<!-- /wp:buttons -->
</div>
<!-- /wp:group -->"""


def insert_youtube(content: str) -> str | None:
    if "youtube.com/@academiasmfutbol" in content:
        return None  # ya tiene el bloque

    # Posts con separator+group CTA al final: insertar antes del separator
    last_sep = content.rfind("<!-- wp:separator -->")
    if last_sep != -1 and "<!-- wp:group" in content[last_sep:]:
        return content[:last_sep] + YOUTUBE_BLOCK + "\n\n" + content[last_sep:]

    # Posts con CTA de párrafo simple: insertar antes del último párrafo
    last_p = content.rfind("<!-- wp:paragraph -->")
    if last_p != -1:
        return content[:last_p] + YOUTUBE_BLOCK + "\n\n" + content[last_p:]

    return content  # sin punto de inserción detectado


def main():
    if not TOKEN:
        print("ERROR: Exporta WP_TOKEN antes de ejecutar el script.")
        sys.exit(1)

    ok, skip, fail = [], [], []

    for post_id in POST_IDS:
        r = requests.get(
            f"{BASE}/posts/{post_id}",
            params={"context": "edit"},
            headers=HEADERS,
            timeout=30,
        )
        if r.status_code != 200:
            print(f"❌ {post_id}: GET falló ({r.status_code})")
            fail.append(post_id)
            continue

        content = r.json()["content"]["raw"]
        new_content = insert_youtube(content)

        if new_content is None:
            print(f"⏭  {post_id}: ya tiene el bloque YouTube. Saltando.")
            skip.append(post_id)
            continue

        r2 = requests.post(
            f"{BASE}/posts/{post_id}",
            headers=HEADERS,
            json={"content": new_content},
            timeout=30,
        )
        if r2.status_code in (200, 201):
            print(f"✅ {post_id}: actualizado correctamente")
            ok.append(post_id)
        else:
            print(f"❌ {post_id}: UPDATE falló ({r2.status_code}) — {r2.text[:200]}")
            fail.append(post_id)

    print(f"\nResumen: {len(ok)} OK | {len(skip)} saltados | {len(fail)} fallidos")
    if fail:
        print(f"Posts con fallo: {fail}")


if __name__ == "__main__":
    main()
