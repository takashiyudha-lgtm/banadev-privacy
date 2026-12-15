import argparse
import json
import os
import re
from PIL import Image, ImageOps

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
ADS_DIR = os.path.join(REPO_ROOT, "ads")
HOUSE_AD_DIR = os.path.join(REPO_ROOT, "assets", "house_ad")
RAW_BASE = "https://raw.githubusercontent.com/takashiyudha-lgtm/banadev-privacy/main/assets/house_ad"
PLAY_BASE = "https://play.google.com/store/apps/details?id="

EXCLUDED_FRIEND_APPS = frozenset({
    "com.banadev.nobi.two",
    "com.banadev.ninjabrawl",
    "com.banadev.river",
})

EXCLUDED_TEST_PACKAGES = frozenset({
    "banadev.simulasi.cat",
    "cobalt.frame",
    "quartz.haven",
    "simulasi.cat",
})

_MOJIBAKE_RE = re.compile(
    r"(?:\ufffd"
    r"|Ã[\x80-\xbf©ª«¬­®¯°±²³´µ¶·¸¹º»¼½¾¿]"
    r"|Â[\xa0-\xbf]"
    r"|â€[™˜œ\x9d“”–—¦…]"
    r"|ðŸ"
    r"|ï¸)"
)


def assert_zero_mojibake(text: str, label: str = "content") -> str:
    value = str(text or "")
    m = _MOJIBAKE_RE.search(value)
    if m:
        start = max(0, m.start() - 20)
        end = min(len(value), m.end() + 20)
        snippet = value[start:end].replace("\n", " ")
        raise ValueError(f"Mojibake detected in {label}: {snippet!r}")
    return value


# 18 Official Personal LIVE Banadev Apps + curated image candidate paths
LIVE_APPS = {
    "com.banadev.mmachicken.sim": {
        "title": "MMA Chicken Simulator",
        "subtitle": "Train a rookie chick into an MMA rooster champion offline!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\MMA Chicken Simulator\feature_graphic_raw.jpg",
            r"E:\ARYU GODEV\GODEVV\APLIKASI\MMA_Chicken_Simulator\Assets\_MMAChicken\Art\Store\feature_graphic_raw.png",
        ],
    },
    "com.banadev.restoreflip3d": {
        "title": "Restore & Flip: Pawn Shop 3D",
        "subtitle": "Clean, restore antiques, bid storage auctions & flip for profit!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\STORE_ASSETS\play_feature_1024x500.png",
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\STORE_ASSETS\restore-flip-pawn-shop-3d.jpg",
        ],
    },
    "com.banadev.prism.drift": {
        "title": "Color Cargo Jam: Truck Sort",
        "subtitle": "100 offline color pickup truck sorting puzzles!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\Cargo Truck Teka Teki\ASET_PLAYSTORE_CARGO_JAM\feature_graphic_1024x500.png",
        ],
    },
    "com.banadev.velvet.spark": {
        "title": "Brain Twist: Tricky Riddles",
        "subtitle": "100 funny offline brain teaser riddles & IQ meter!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\Brain Game Asah Otak\ASET_PLAYSTORE_BRAIN_TWIST\feature_graphic_1024x500.png",
        ],
    },
    "com.banadev.wallpaper.cutekitten": {
        "title": "Cute Kitten 3D: Cat Breeder",
        "subtitle": "Adopt, groom & breed adorable 3D kittens offline!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"C:\Local Disk D_112620261251\GO DEV\Aplikasi\Wallpaper Cute Kitten\PAKET_PLAYSTORE_cute_kitten_4k_wallpapers\feature_graphic_1024x500_edited.png",
        ],
    },
    "com.banadev.nobione": {
        "title": "Obsidian 4K AMOLED Wallpapers",
        "subtitle": "Sleek dark 4K AMOLED & 3D parallax wallpapers offline!",
        "cta_text": "TRY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Obsidian Wallpaper\feature.png",
        ],
    },
    "com.nobita.document": {
        "title": "PDF Reader & All Doc Viewer",
        "subtitle": "Fast lightweight offline PDF & office document viewer!",
        "cta_text": "INSTALL FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\PDF Reader & All Doc\feature.jpg",
        ],
    },
    "com.banadev.studio.docflow": {
        "title": "DocFlow: PDF & Receipt Scanner",
        "subtitle": "Clean mobile PDF document & receipt scanner offline!",
        "cta_text": "INSTALL FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\DocFlow PDF Scan\banner.jpg",
        ],
    },
    "com.banadev.wallpaper.underwater": {
        "title": "Robot Vacuum Home Setup Hint",
        "subtitle": "Smart robot vacuum mapping, zones & troubleshooting tips!",
        "cta_text": "OPEN GUIDE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\robot vakum\banner.jpg",
        ],
    },
    "com.banadev.tiktok.neoncraft": {
        "title": "OBD2 Car Code Guide & Fix Hint",
        "subtitle": "Offline check engine DTC lookup & repair cost guide!",
        "cta_text": "OPEN GUIDE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\OBD2 Car Code Guide & Fix Hint\banner.jpg",
        ],
    },
    "com.banadev.amber.orbit": {
        "title": "MintScope: Coin Value & ID",
        "subtitle": "Scan rare coins & check collector value offline!",
        "cta_text": "TRY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Mint Scope Coin\feature.jpg",
        ],
    },
    "com.banadev.guide.nexus": {
        "title": "Credit Score Boost & Guide",
        "subtitle": "Smart credit literacy & practical score-building tips!",
        "cta_text": "OPEN GUIDE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Credit Score Tools\banner.jpg",
        ],
    },
    "com.banadev.nobita.one": {
        "title": "Ninja Action: Ultimate Heroes",
        "subtitle": "High-energy offline shinobi arcade combat & bosses!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Ninja Action Ultimate\banner.jpg",
        ],
    },
    "com.banadev.wallpaper.forest": {
        "title": "Ultimate Football 2026",
        "subtitle": "Fast offline stadium football league & knockout cups!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Ultimate Football 2026\banner us uk.jpg",
        ],
    },
    "com.banadev.brokenscreen": {
        "title": "Block Smash: Neon Puzzle",
        "subtitle": "Relaxing offline neon block puzzle & combo clears!",
        "cta_text": "PLAY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Block Smash Neon Puzzle\feature.jpg",
        ],
    },
    "com.banadev.nature.app.wallpaper": {
        "title": "HydroFlow Water Tracker",
        "subtitle": "Daily hydration tracker & 1-tap smart reminders!",
        "cta_text": "TRY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Hydro Flow\banner.jpg",
        ],
    },
    "com.arahkiblat.app": {
        "title": "Qibla Compass & Direction",
        "subtitle": "Accurate lightweight offline Qibla direction compass!",
        "cta_text": "INSTALL FREE",
        "sources": [],
        "repo_fallback": os.path.join(REPO_ROOT, "img", "qibla-compass-direction.jpg"),
    },
    "com.banadev.nickgenerator": {
        "title": "Stylish Nickname Generator",
        "subtitle": "Cool gamer fonts, symbols & unique clan tags offline!",
        "cta_text": "TRY FREE",
        "sources": [
            r"E:\ARYU GODEV\GODEVV\APLIKASI\IMAGE\Nick Generator\bannernickgenerator.jpg",
        ],
    },
}

# Cross-promo pairings (strictly personal LIVE apps, zero self-promotion, zero friend apps)
HOUSE_AD_TARGET_MAP = {
    "com.banadev.mmachicken.sim": "com.banadev.wallpaper.cutekitten",
    "com.banadev.restoreflip3d": "com.banadev.amber.orbit",
    "com.banadev.prism.drift": "com.banadev.velvet.spark",
    "com.banadev.velvet.spark": "com.banadev.brokenscreen",
    "com.banadev.wallpaper.cutekitten": "com.banadev.restoreflip3d",
    "com.banadev.nobione": "com.banadev.wallpaper.cutekitten",
    "com.nobita.document": "com.banadev.studio.docflow",
    "com.banadev.studio.docflow": "com.nobita.document",
    "com.banadev.wallpaper.underwater": "com.banadev.tiktok.neoncraft",
    "com.banadev.tiktok.neoncraft": "com.banadev.studio.docflow",
    "com.banadev.amber.orbit": "com.banadev.guide.nexus",
    "com.banadev.guide.nexus": "com.banadev.amber.orbit",
    "com.banadev.nobita.one": "com.banadev.mmachicken.sim",
    "com.banadev.wallpaper.forest": "com.banadev.nobita.one",
    "com.banadev.brokenscreen": "com.banadev.prism.drift",
    "com.banadev.nature.app.wallpaper": "com.arahkiblat.app",
    "com.arahkiblat.app": "com.banadev.nature.app.wallpaper",
    "com.banadev.nickgenerator": "com.banadev.nobione",
}


def find_source_image(pkg: str):
    meta = LIVE_APPS[pkg]
    for path in meta.get("sources", []):
        if os.path.isfile(path):
            return path, "hdd_or_local"
    fb = meta.get("repo_fallback")
    if fb and os.path.isfile(fb):
        return fb, "repo_fallback"
    return None, "missing"


def prepare_house_ad_images(dry_run: bool = False):
    os.makedirs(HOUSE_AD_DIR, exist_ok=True)
    report = []
    for pkg in LIVE_APPS:
        src, origin = find_source_image(pkg)
        dest_rel = f"assets/house_ad/{pkg}.jpg"
        dest_abs = os.path.join(REPO_ROOT, dest_rel)
        if not src:
            report.append((pkg, "MISSING", None, None))
            continue
        with Image.open(src) as im:
            rgb = im.convert("RGB")
            if rgb.size != (1024, 500):
                rgb = ImageOps.fit(rgb, (1024, 500), method=Image.Resampling.LANCZOS)
            if not dry_run:
                rgb.save(dest_abs, format="JPEG", quality=90, optimize=True)
        report.append((pkg, origin, src, f"{RAW_BASE}/{pkg}.jpg"))
    return report


def update_ads_json_files(dry_run: bool = False):
    updated = []
    for pkg in sorted(LIVE_APPS):
        assert pkg not in EXCLUDED_FRIEND_APPS, f"Refusing friend app: {pkg}"
        assert pkg not in EXCLUDED_TEST_PACKAGES, f"Refusing test package: {pkg}"

        json_path = os.path.join(ADS_DIR, f"{pkg}.json")
        if not os.path.isfile(json_path):
            raise FileNotFoundError(f"Expected ads JSON not found: {json_path}")

        with open(json_path, "r", encoding="utf-8") as f:
            before = json.load(f)

        target_pkg = HOUSE_AD_TARGET_MAP[pkg]
        assert target_pkg != pkg, f"Self-promo disallowed: {pkg}"
        assert target_pkg not in EXCLUDED_FRIEND_APPS, f"Friend target disallowed: {target_pkg}"
        target_meta = LIVE_APPS[target_pkg]
        play_url = f"{PLAY_BASE}{target_pkg}"
        banner_url = f"{RAW_BASE}/{target_pkg}.jpg"

        if not dry_run:
            banner_file = os.path.join(HOUSE_AD_DIR, f"{target_pkg}.jpg")
            if not os.path.isfile(banner_file):
                raise FileNotFoundError(f"House ad image missing on disk: {banner_file}")

        old_ha = before.get("house_ad")
        ha = dict(old_ha) if isinstance(old_ha, dict) else {"enabled": False}

        ha["title"] = target_meta["title"]
        ha["target_package"] = target_pkg
        ha["play_url"] = play_url
        ha["banner_url"] = banner_url

        if "subtitle" in ha or "cta_text" in ha:
            ha["subtitle"] = target_meta["subtitle"]
            ha["cta_text"] = target_meta["cta_text"]
        if "package_id" in ha:
            ha["package_id"] = target_pkg
        if "image_url" in ha:
            ha["image_url"] = banner_url
        if "target_url" in ha:
            ha["target_url"] = play_url

        after = dict(before)
        after["house_ad"] = ha

        # Integrity guard: never disturb ads_enabled, admob, or ad_units
        assert after.get("ads_enabled") == before.get("ads_enabled")
        assert after.get("admob") == before.get("admob")
        assert after.get("ad_units") == before.get("ad_units")
        assert after.get("app_id") == before.get("app_id")

        rendered = json.dumps(after, indent=2, ensure_ascii=False) + "\n"
        assert_zero_mojibake(rendered, f"ads/{pkg}.json")
        # Round-trip parse verification
        json.loads(rendered)

        if not dry_run:
            with open(json_path, "w", encoding="utf-8") as f:
                f.write(rendered)

        updated.append((f"ads/{pkg}.json", target_pkg, banner_url, after.get("ads_enabled")))
    return updated


def main():
    parser = argparse.ArgumentParser(description="Sync Banadev house_ad banners and JSON configs.")
    parser.add_argument("--dry-run", action="store_true", help="Validate without writing files.")
    args = parser.parse_args()

    img_report = prepare_house_ad_images(dry_run=args.dry_run)
    missing_hdd = [r for r in img_report if r[1] != "hdd_or_local"]
    print(f"IMAGES_READY: {sum(1 for r in img_report if r[1] != 'missing')}/18")
    for pkg, origin, src, url in img_report:
        print(f"  [{origin:13s}] {pkg} -> {url} (src={src})")

    updated = update_ads_json_files(dry_run=args.dry_run)
    print(f"\nJSON_UPDATED: {len(updated)}/18")
    for path, tgt, b_url, ads_en in updated:
        print(f"  {path:40s} | ads_enabled={str(ads_en):5s} | target={tgt} | {b_url}")

    if missing_hdd:
        print("\nMISSING_FROM_HDD_OR_GDRIVE:")
        for pkg, origin, src, _ in missing_hdd:
            print(f"  - {pkg} ({origin}, used: {src})")


if __name__ == "__main__":
    main()
