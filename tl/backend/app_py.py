from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import numpy as np
from urllib.parse import urlparse
import socket
import requests
import re

app = Flask(__name__)
CORS(app)  # Enable CORS for extension communication

# ================= LOAD MODEL =================
try:
    with open("trained_model_compatible.pkl", "rb") as f:
        model = pickle.load(f)
    print("✓ Model loaded successfully")
except Exception as e:
    print(f"✗ Error loading model: {e}")
    model = None

# ================= BETTING WEBSITES BLACKLIST =================
BETTING_DOMAINS = {
    'stake.com', 'stake.us', 'primedice.com',
    '1xbet.com', '1xbet.in', '1xbet.ng', '1xbet.mobi',
    'bet365.com', 'bet365.in', 'bet365.es',
    'betway.com', 'betway.in', 'betway.co.za',
    'dafabet.com', 'dafabet.in',
    '22bet.com', '22bet.ng',
    'parimatch.com', 'parimatch.in', 'parimatch.co.tz',
    'melbet.com', 'melbet.org',
    'betwinner.com', 'betwinner.co.tz',
    'megapari.com',
    'mostbet.com', 'mostbet.uz',
    '4rabet.com', '4rabet.in',
    'betfair.com', 'betfair.es',
    'ladbrokes.com', 'ladbrokes.com.au',
    'williamhill.com', 'williamhill.es',
    'pinnacle.com',
    'bovada.lv',
    'cloudbet.com',
    'sportsbet.io',
    'bitsler.com',
    'rollbit.com',
    'roobet.com',
    'duelbits.com',
    'shuffle.com',
    'bc.game',
    'wolf.bet',
    'fortunejack.com',
    'nitrogen.eu',
    'bitcasino.io',
    '888casino.com', '888poker.com', '888sport.com',
    'unibet.com', 'unibet.co.uk',
    'bwin.com', 'bwin.es',
    'pokerstars.com', 'pokerstars.eu',
    'draftkings.com',
    'fanduel.com',
    'betsson.com',
    'leovegas.com',
    'mrgreen.com',
    'casumo.com',
    'rizk.com',
    'betvictor.com',
    'paddypower.com',
    'coral.co.uk',
    'skybet.com',
    'bet9ja.com',
    'betking.com',
    'sportybet.com',
    '1win.com',
    'linebet.com',
}

# ================= ADULT CONTENT DOMAINS =================
ADULT_DOMAINS = {
    'pornhub.com', 'xvideos.com', 'xnxx.com', 'redtube.com',
    'youporn.com', 'tube8.com', 'xtube.com', 'spankwire.com',
    'keezmovies.com', 'extremetube.com', 'xhamster.com', 'drtuber.com',
    'slutload.com', 'hardsexTube.com', 'beeg.com', 'youjizz.com',
    'tnaflix.com', 'empflix.com', 'spankbang.com', 'eporner.com',
    'alphaporno.com', 'nuvid.com', 'txxx.com', 'vporn.com',
    'porntrex.com', 'sex.com', 'hqporner.com', 'xnxx.tv',
    'boyfriendtv.com', 'pornhd.com', '4tube.com', 'motherless.com',
    'cam4.com', 'chaturbate.com', 'myfreecams.com', 'livejasmin.com',
    'stripchat.com', 'bongacams.com', 'camsoda.com', 'flirt4free.com',
    'brazzers.com', 'realitykings.com', 'bangbros.com', 'naughtyamerica.com',
    'mofos.com', 'babesnetwork.com', 'teamskeet.com', 'evilangel.com',
    'fakehub.com', 'fakehospital.com', 'faketaxi.com',
    'hentaihaven.org', 'hentai.tv', 'hanime.tv',
    'nhentai.net', 'tsumino.com', 'exhentai.org', 'e-hentai.org',
    'rule34.xxx', 'gelbooru.com', 'danbooru.donmai.us',
    'sankakucomplex.com', 'pixiv.net',
    'onlyfans.com', 'fansly.com', 'manyvids.com', 'clips4sale.com',
}

# ================= PIRACY/TORRENT DOMAINS =================
PIRACY_DOMAINS = {
    'thepiratebay.org', 'thepiratebay.se', 'piratebay.org', '1337x.tw',
    '1337x.to', '1337x.st', '1337x.is',
    'rarbg.to', 'rarbg.is',
    'yts.mx', 'yts.am', 'yts.ag', 'yts.lt',
    'eztv.io', 'eztv.ag', 'eztv.re',
    'torrentz2.eu', 'torrentz2.is',
    'limetorrents.info', 'limetorrents.zone', 'limetorrents.co',
    'zooqle.com',
    'torlock.com',
    'glodls.to',
    'magnetdl.com',
    'skytorrents.to',
    'btdb.to', 'btdig.com',
    'kickasstorrents.to', 'katcr.co', 'kickass.sx',
    'extratorrent.cd', 'extratorrent.ag',
    'torrentdownloads.me', 'torrentdownloads.pro',
    'seedpeer.eu', 'seedpeer.me',
    'torrents.me',
    'demonoid.is', 'demonoid.pw',
    'torrentproject.se',
    'isohunt.to', 'isohunt.app',
    'worldwidetorrents.eu',
    'torrentfunk.com',
    'snowfl.com',
    'yourbittorrent.com',
    'tparser.org',
    'bitsnoop.com',
    'torrents.io',
    'monova.org',
    'isoHunt.to',
    'rutracker.org', 'rutracker.net',
    'nnm-club.me',
    'tracker.openbittorrent.com',
    'academictorrents.com',
    'nyaa.si', 'nyaa.net',
    'anidex.info',
    'animebytes.tv',
    'bakabt.me',
    'fmovies.to', 'fmovies.ps', 'fmovies.name',
    'putlocker.pe', 'putlocker.vip',
    '123movies.la', '123movies.co', '123movieshub.to',
    'gomovies.sx', 'gomovies.to',
    'solarmovie.mom', 'solarmovie.to',
    'yesmovies.ag', 'yesmovies.to',
    'watchseries.at', 'watchseries.movie',
    'primewire.ag', 'primewire.li',
    'los-movies.com', 'losmovies.to',
    'cmovies.tv', 'cmovies.ac',
    'afdah.info', 'afdah.tv',
    'openloadmovies.net',
    'moviesjoy.to', 'moviesjoy.net',
    'soap2day.to', 'soap2day.ac',
    'hdeuropix.io',
    'flixtor.to', 'flixtor.video',
    'megashare.info',
    'vumoo.to', 'vumoo.mx',
    'movieninja.io',
    'streamm4u.club',
    'yes-movies.to',
    'alluc.ee',
    'bmovies.to',
    'popcornflix.com',
    'vexmovies.org',
    'xmovies8.ru',
    'onwatchseries.to',
    'freemovies.ltd',
    'watchfree.at', 'watchfree.to',
    'movieorca.com',
    'movie4k.to', 'movie4k.org',
    'movie2k.to',
    'hdpopcorns.com',
    'movies123.email',
    'kisscartoon.info', 'kisscartoon.to',
    'kissanime.ru', 'kissanime.to',
    '9anime.to', '9anime.gs',
    'gogoanime.io', 'gogoanime.vc',
    'animefreak.tv',
    'chia-anime.tv',
    'animeheaven.eu',
    'anilinkz.to',
    'animeland.us',
    'masterani.me',
    'animedao.to',
    'wcostream.com',
    'animeultima.to',
    'crunchyroll-free.com',
    'mp4upload.com',
    'uploaded.net', 'ul.to',
    'rapidgator.net',
    'turbobit.net',
    'nitroflare.com',
    'keep2share.cc', 'k2s.cc',
    'mega.nz',
    'mediafire.com',
    'zippyshare.com',
    '4shared.com',
    'depositfiles.com',
    'share-online.biz',
    'sendspace.com',
    'filejoker.net',
    'katfile.com',
    'wdupload.com',
    'mixdrop.co',
    'doodstream.com',
    'streamtape.com',
    'videovard.to',
    'vidoza.net',
    'apkmody.io', 'apkmody.com',
    'apkpure.com',
    'androidapksfree.com',
    'happymod.com',
    'acmarket.net',
    'aptoide.com',
    'blackmart.cc',
    'mobilism.org',
    'androeed.ru',
    'rexdl.com',
    'revdl.com',
    'ihackedit.com',
    'ioshaven.co',
    'appdb.to',
    'tweakbox.app',
    'getcrack.net', 'cracksmod.com',
    'igg-games.com',
    'skidrowreloaded.com',
    'oceanofgames.com',
    'fitgirl-repacks.site',
    'crackwatch.com',
    'steamunlocked.net',
    'ovagames.com',
    'pcgamestorrents.com',
    'gog-games.com',
    'freegogpcgames.com',
    'crackhub.site',
    'scnlog.me',
    'repack-games.com',
    'gamestorrent.co',
    'cpygames.com',
    'codexgames.org',
    'scene-rls.net',
    'rlsbb.ru',
    'scene-rls.com',
    'snahp.it',
    'audioz.download',
    'vstorrent.org',
    'rutracker.org',
    'cgpersia.com',
    'cgpeers.to',
    'graphicex.com',
    'avaxhome.ws',
    'libgen.is', 'libgen.rs', 'libgen.st',
    'sci-hub.se', 'sci-hub.st', 'sci-hub.ru',
    'b-ok.org', 'b-ok.cc', 'z-lib.org',
    'pdfdrive.com',
    'bookfi.net',
    'freebookspot.es',
    'ebookee.com',
    'freecomputerbooks.com',
    'bookboon.com',
    'manybooks.net',
    'gutenberg.org',
    'oceanofpdf.com',
}

# ================= ILLEGAL ACTIVITIES DOMAINS =================
ILLEGAL_DOMAINS = {
    # Dark web marketplaces (onion services won't work in regular browsers, but listing known clearnet mirrors)
    'silkroad.com', 'silkroad3.com',
    'alphabay.com',
    'hansa-market.com',
    'dreammarket.com',
    'wallstreetmarket.com',
    # Carding/Fraud
    'cardingforum.com', 'carders.cc',
    'rescator.la', 'rescator.cm',
    'jokersstash.com',
    'briansclub.cm',
    'uniccshop.com', 'unicc.cm',
    'validcc.com',
    'ferum-shop.cc',
    # Fake ID/Documents
    'fakeyourdrank.com', 'fakeyourdrank.net',
    'idgod.ph',
    'oldironsidesfakes.com',
    'kingforge.com',
    'evolvedids.com',
    # Hacking/Exploit marketplaces
    'hackforums.net',
    'nulled.to', 'nulled.io',
    'cracked.to', 'cracked.io',
    'ogusers.com',
    'sinister.ly',
    'bhf.io',
    'sellix.io',
    # Weapon sales (illegal in many jurisdictions)
    'armslist.com',
    'gunbroker.com',
    # Drug marketplaces
    'buyweedonline.com',
    'darknetmarket.com',
}

# ================= CONTENT KEYWORDS =================
BETTING_KEYWORDS = ['casino', 'poker', 'betting', 'bet', 'gamble', 'slots', 'roulette', 'blackjack', 'sportsbook', 'odds']
ADULT_KEYWORDS = ['porn', 'xxx', 'sex', 'adult', 'nude', 'nsfw', 'hentai', 'cam', 'escort']
PIRACY_KEYWORDS = ['torrent', 'download', 'free-movie', 'free-download', 'crack', 'keygen', 'warez', 'leaked', 'pirate', 'stream-free']
ILLEGAL_KEYWORDS = ['darknet', 'fake-id', 'counterfeit', 'carding', 'cvv', 'fullz', 'dumps', 'exploit', 'hack-tool', 'drug-market']

# ================= CATEGORY DETECTION =================
def detect_category(url):
    """Detect which category a URL belongs to"""
    try:
        p = urlparse(url)
        domain = p.netloc.replace('www.', '').lower()
        
        # Remove port if present
        if ':' in domain:
            domain = domain.split(':')[0]
        
        url_lower = url.lower()
        
        # Check exact domain matches first
        if domain in BETTING_DOMAINS:
            return 'betting', domain
        
        if domain in ADULT_DOMAINS:
            return 'adult', domain
        
        if domain in PIRACY_DOMAINS:
            return 'piracy', domain
        
        if domain in ILLEGAL_DOMAINS:
            return 'illegal', domain
        
        # Check if domain contains blocked domains as substring
        for blocked in BETTING_DOMAINS:
            if blocked in domain:
                return 'betting', blocked
        
        for blocked in ADULT_DOMAINS:
            if blocked in domain:
                return 'adult', blocked
        
        for blocked in PIRACY_DOMAINS:
            if blocked in domain:
                return 'piracy', blocked
        
        for blocked in ILLEGAL_DOMAINS:
            if blocked in domain:
                return 'illegal', blocked
        
        # Keyword-based detection
        betting_score = sum(1 for keyword in BETTING_KEYWORDS if keyword in url_lower)
        adult_score = sum(1 for keyword in ADULT_KEYWORDS if keyword in url_lower)
        piracy_score = sum(1 for keyword in PIRACY_KEYWORDS if keyword in url_lower)
        illegal_score = sum(1 for keyword in ILLEGAL_KEYWORDS if keyword in url_lower)
        
        # If 2+ keywords found, likely matches that category
        if betting_score >= 2:
            return 'betting', 'keyword-match'
        if adult_score >= 2:
            return 'adult', 'keyword-match'
        if piracy_score >= 2:
            return 'piracy', 'keyword-match'
        if illegal_score >= 2:
            return 'illegal', 'keyword-match'
        
        return None, None
        
    except Exception as e:
        print(f"Category detection error: {e}")
        return None, None

# ================= FEATURE EXTRACTION =================
def extract_features(url):
    """Extract features from URL for ML model"""
    try:
        p = urlparse(url)
        domain = p.netloc.replace('www.', '')

        features = [
            len(url),                           # URL length
            url.count("."),                     # Number of dots
            1 if p.scheme == "https" else 0,   # HTTPS presence
            len(domain),                        # Domain length
            1 if "@" in url else 0,            # @ symbol
            1 if "-" in domain else 0          # Hyphen in domain
        ]

        return np.array(features).reshape(1, -1)
    except Exception as e:
        print(f"Feature extraction error: {e}")
        return None

# ================= GEO LOOKUP =================
def geo_lookup(domain):
    """Get IP and country information for a domain"""
    try:
        # Remove www. prefix
        domain = domain.replace('www.', '')
        
        # Resolve IP
        ip = socket.gethostbyname(domain)
        
        # Get geolocation data
        r = requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
        data = r.json()

        return {
            "ip": ip,
            "country": data.get("country", "Unknown"),
            "countryCode": data.get("countryCode", ""),
            "city": data.get("city", "")
        }
    except socket.gaierror:
        return {
            "ip": None,
            "country": "Unknown",
            "countryCode": "",
            "city": ""
        }
    except Exception as e:
        print(f"Geo lookup error: {e}")
        return {
            "ip": None,
            "country": "Unknown",
            "countryCode": "",
            "city": ""
        }

# ================= URL VALIDATION =================
def is_valid_url(url):
    """Check if URL is valid and can be analyzed"""
    try:
        result = urlparse(url)
        return all([result.scheme, result.netloc])
    except:
        return False

# ================= API ENDPOINT =================
@app.route("/analyze", methods=["POST"])
def analyze():
    """Main analysis endpoint"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "Invalid JSON"}), 400
            
        url = data.get("url", "")

        if not url:
            return jsonify({"error": "No URL provided"}), 400

        # Validate URL
        if not is_valid_url(url):
            return jsonify({"error": "Invalid URL format"}), 400

        # Initialize response
        response = {
            "url": str(url),
            "phishing": False,
            "risk": 0,
            "phishing_probability": 0.0,
            "legitimate_probability": 100.0,
            "ip": None,
            "country": "Unknown",
            "blocked_category": None,
            "blocked_reason": None
        }

        domain = urlparse(url).netloc.replace('www.', '')

        # ================= CHECK 1: CATEGORY DETECTION =================
        category, matched_domain = detect_category(url)
        
        if category:
            category_messages = {
                'betting': "Betting/Gambling website blocked by ThreatLens",
                'adult': "Adult content website blocked by ThreatLens",
                'piracy': "Piracy/Copyright infringement website blocked by ThreatLens",
                'illegal': "Illegal activities website blocked by ThreatLens"
            }
            
            response.update({
                "phishing": True,
                "risk": 100,
                "blocked_category": category,
                "blocked_reason": category_messages.get(category, "Blocked by ThreatLens")
            })
            
            # Still get geo info
            geo = geo_lookup(domain)
            response.update({
                "ip": geo["ip"],
                "country": geo["country"]
            })
            
            return jsonify(response)

        # ================= CHECK 2: ML PHISHING DETECTION =================
        if model is None:
            return jsonify({"error": "Model not loaded"}), 500

        features = extract_features(url)
        
        if features is None:
            return jsonify({"error": "Feature extraction failed"}), 500

        # Get prediction probabilities
        proba = model.predict_proba(features)[0]
        phishing_prob = float(proba[1] * 100)
        legit_prob = float(proba[0] * 100)

        # Determine if phishing (threshold: 50%)
        phishing = bool(phishing_prob >= 50)
        risk = int(phishing_prob)

        # Get geolocation data
        geo = geo_lookup(domain)

        # Build response
        response.update({
            "phishing": phishing,
            "risk": risk,
            "phishing_probability": round(phishing_prob, 2),
            "legitimate_probability": round(legit_prob, 2),
            "ip": geo["ip"],
            "country": geo["country"]
        })

        return jsonify(response)

    except Exception as e:
        print(f"Analysis error: {e}")
        return jsonify({"error": f"Server error: {str(e)}"}), 500

# ================= HEALTH CHECK =================
@app.route("/health", methods=["GET"])
def health():
    """Check if backend is running"""
    return jsonify({
        "status": "running",
        "model_loaded": model is not None,
        "blocked_categories": {
            "betting": len(BETTING_DOMAINS),
            "adult": len(ADULT_DOMAINS),
            "piracy": len(PIRACY_DOMAINS),
            "illegal": len(ILLEGAL_DOMAINS)
        }
    })

# ================= STATS ENDPOINT =================
@app.route("/stats", methods=["GET"])
def stats():
    """Get statistics about blocked domains"""
    return jsonify({
        "total_blocked_domains": len(BETTING_DOMAINS) + len(ADULT_DOMAINS) + len(PIRACY_DOMAINS) + len(ILLEGAL_DOMAINS),
        "categories": {
            "betting_sites": len(BETTING_DOMAINS),
            "adult_sites": len(ADULT_DOMAINS),
            "piracy_sites": len(PIRACY_DOMAINS),
            "illegal_sites": len(ILLEGAL_DOMAINS)
        }
    })

# ================= RUN =================
if __name__ == "__main__":
    total_blocked = len(BETTING_DOMAINS) + len(ADULT_DOMAINS) + len(PIRACY_DOMAINS) + len(ILLEGAL_DOMAINS)
    
    print("=" * 60)
    print("🛡️  ThreatLens Backend Server - FULL PROTECTION")
    print("=" * 60)
    print(f"Server running on: http://127.0.0.1:5000")
    print(f"Model status: {'✓ Loaded' if model else '✗ Not loaded'}")
    print(f"\n📊 Blocked Categories:")
    print(f"   🎰 Betting/Gambling: {len(BETTING_DOMAINS)} sites")
    print(f"   🔞 Adult Content: {len(ADULT_DOMAINS)} sites")
    print(f"   🏴‍☠️ Piracy/Torrents: {len(PIRACY_DOMAINS)} sites")
    print(f"   ⚠️  Illegal Activities: {len(ILLEGAL_DOMAINS)} sites")
    print(f"\n🔒 Total Protected Domains: {total_blocked}")
    print("=" * 60)
    
    app.run(host="127.0.0.1", port=5000, debug=True)