"""
Talos Location Database — Single Source of Truth
=================================================
Semua data lokasi global untuk 3D Globe dan pencarian cerdas.
Digunakan oleh server.py dan enhanced_engine.py.
"""

import math
import re
from typing import Optional, Dict, List, Any


# ============================================================
# MASTER LOCATION DATABASE — 80+ kota global
# ============================================================
LOCATIONS: Dict[str, Dict[str, Any]] = {
    # ===== INDONESIA (50+ kota) =====
    "jakarta": {"lat": -6.2088, "lon": 106.8456, "name": "Jakarta, Indonesia", "desc": "Ibukota Indonesia. Pusat bisnis, politik, dan budaya. Populasi ~10,6 juta.", "country": "Indonesia", "landmark": "Monas, Bundaran HI, Kota Tua"},
    "surabaya": {"lat": -7.2575, "lon": 112.7521, "name": "Surabaya, Indonesia", "desc": "Kota terbesar kedua. Pusat perdagangan dan industri Jawa Timur.", "country": "Indonesia", "landmark": "Tugu Pahlawan, Jembatan Suramadu"},
    "bandung": {"lat": -6.9175, "lon": 107.6191, "name": "Bandung, Indonesia", "desc": "Ibukota Jawa Barat. Kota kreatif dan pusat pendidikan.", "country": "Indonesia", "landmark": "Gedung Sate, Kawah Putih, Tangkuban Perahu"},
    "yogyakarta": {"lat": -7.7956, "lon": 110.3695, "name": "Yogyakarta, Indonesia", "desc": "Kota budaya dan pendidikan. Rumah Candi Borobudur & Prambanan.", "country": "Indonesia", "landmark": "Candi Borobudur, Malioboro, Keraton"},
    "medan": {"lat": 3.5952, "lon": 98.6722, "name": "Medan, Indonesia", "desc": "Ibukota Sumatera Utara. Kota multietnis terbesar di luar Jawa.", "country": "Indonesia", "landmark": "Danau Toba, Istana Maimun"},
    "bali": {"lat": -8.3405, "lon": 115.0920, "name": "Bali, Indonesia", "desc": "Pulau Dewata. Destinasi wisata kelas dunia.", "country": "Indonesia", "landmark": "Tanah Lot, Ubud, Pantai Kuta"},
    "makassar": {"lat": -5.1477, "lon": 119.4327, "name": "Makassar, Indonesia", "desc": "Ibukota Sulawesi Selatan. Gerbang Indonesia Timur.", "country": "Indonesia", "landmark": "Pantai Losari, Fort Rotterdam"},
    "palembang": {"lat": -2.9761, "lon": 104.7754, "name": "Palembang, Indonesia", "desc": "Ibukota Sumatera Selatan. Tuan rumah Asian Games 2018.", "country": "Indonesia", "landmark": "Jembatan Ampera, Benteng Kuto Besak"},
    "semarang": {"lat": -6.9667, "lon": 110.4167, "name": "Semarang, Indonesia", "desc": "Ibukota Jawa Tengah. Kota pelabuhan dengan arsitektur kolonial.", "country": "Indonesia", "landmark": "Lawang Sewu, Kota Lama"},
    "malang": {"lat": -7.9797, "lon": 112.6304, "name": "Malang, Indonesia", "desc": "Kota dingin di Jawa Timur. Pusat pendidikan dan pariwisata.", "country": "Indonesia", "landmark": "Gunung Bromo, Jatim Park"},
    "lombok": {"lat": -8.5730, "lon": 116.3510, "name": "Lombok, Indonesia", "desc": "Pulau eksotis di NTB. Pesona Gunung Rinjani dan Gili.", "country": "Indonesia", "landmark": "Gunung Rinjani, Gili Trawangan"},
    "papua": {"lat": -2.5333, "lon": 140.7167, "name": "Jayapura, Papua, Indonesia", "desc": "Ibukota Papua. Gerbang timur Indonesia dengan kekayaan alam.", "country": "Indonesia", "landmark": "Teluk Jayapura, Danau Sentani"},
    "blitar": {"lat": -8.09, "lon": 112.16, "name": "Blitar, Indonesia", "desc": "Kota Proklamator.", "country": "Indonesia", "landmark": "Makam Bung Karno"},
    "tegal": {"lat": -6.86, "lon": 109.14, "name": "Tegal, Indonesia", "desc": "Kota Bahari.", "country": "Indonesia", "landmark": "Pantai Alam Indah"},
    "madiun": {"lat": -7.62, "lon": 111.52, "name": "Madiun, Indonesia", "desc": "Kota Gadis.", "country": "Indonesia", "landmark": "Alun-alun Madiun"},
    "cirebon": {"lat": -6.73, "lon": 108.55, "name": "Cirebon, Indonesia", "desc": "Kota Udang.", "country": "Indonesia", "landmark": "Keraton Kasepuhan"},
    "kediri": {"lat": -7.84, "lon": 112.01, "name": "Kediri, Indonesia", "desc": "Pusat industri rokok.", "country": "Indonesia", "landmark": "Monumen Simpang Lima"},
    "pamekasan": {"lat": -7.15, "lon": 113.48, "name": "Pamekasan, Indonesia", "desc": "Pusat budaya Madura.", "country": "Indonesia", "landmark": "Monumen Arek Lancor"},
    "banda_aceh": {"lat": 5.5483, "lon": 95.3238, "name": "Banda Aceh, Indonesia", "desc": "Ibukota Provinsi Aceh. Serambi Mekkah.", "country": "Indonesia", "landmark": "Masjid Raya Baiturrahman"},
    "padang": {"lat": -0.9492, "lon": 100.3543, "name": "Padang, Indonesia", "desc": "Ibukota Sumbar. Pusat budaya Minangkabau.", "country": "Indonesia", "landmark": "Jam Gadang, Pantai Padang"},
    "pekanbaru": {"lat": 0.5071, "lon": 101.4478, "name": "Pekanbaru, Indonesia", "desc": "Ibukota Riau. Pusat ekonomi Sumatera.", "country": "Indonesia", "landmark": "Jembatan Siak"},
    "jambi": {"lat": -1.6101, "lon": 103.6131, "name": "Jambi, Indonesia", "desc": "Ibukota Provinsi Jambi.", "country": "Indonesia", "landmark": "Candi Muaro Jambi"},
    "bengkulu": {"lat": -3.7928, "lon": 102.2608, "name": "Bengkulu, Indonesia", "desc": "Kota bersejarah di barat Sumatera.", "country": "Indonesia", "landmark": "Benteng Marlborough"},
    "bandar_lampung": {"lat": -5.45, "lon": 105.2667, "name": "Bandar Lampung, Indonesia", "desc": "Gerbang Sumatera dari Pulau Jawa.", "country": "Indonesia", "landmark": "Menara Siger"},
    "batam": {"lat": 1.0456, "lon": 104.0305, "name": "Batam, Indonesia", "desc": "Zona perdagangan bebas. Dekat Singapura.", "country": "Indonesia", "landmark": "Jembatan Barelang"},
    "pangkal_pinang": {"lat": -2.1293, "lon": 106.1135, "name": "Pangkal Pinang, Indonesia", "desc": "Ibukota Bangka Belitung.", "country": "Indonesia", "landmark": "Pantai Pasir Padi"},
    "serang": {"lat": -6.12, "lon": 106.1503, "name": "Serang, Indonesia", "desc": "Ibukota Provinsi Banten.", "country": "Indonesia", "landmark": "Masjid Agung Banten"},
    "tangerang": {"lat": -6.1702, "lon": 106.6403, "name": "Tangerang, Indonesia", "desc": "Pusat industri dekat Jakarta.", "country": "Indonesia", "landmark": "CBD Bumi Serpong Damai"},
    "bekasi": {"lat": -6.2383, "lon": 106.9756, "name": "Bekasi, Indonesia", "desc": "Kota satelit megapolitan Jakarta.", "country": "Indonesia", "landmark": "Summarecon Mall Bekasi"},
    "bogor": {"lat": -6.5971, "lon": 106.79, "name": "Bogor, Indonesia", "desc": "Kota Hujan. Kebun Raya Bogor.", "country": "Indonesia", "landmark": "Kebun Raya Bogor, Istana Bogor"},
    "depok": {"lat": -6.4025, "lon": 106.7942, "name": "Depok, Indonesia", "desc": "Pusat pendidikan UI.", "country": "Indonesia", "landmark": "Universitas Indonesia"},
    "sukabumi": {"lat": -6.9237, "lon": 106.9287, "name": "Sukabumi, Indonesia", "desc": "Kota di kaki Gunung Gede.", "country": "Indonesia", "landmark": "Geopark Ciletuh"},
    "tasikmalaya": {"lat": -7.3196, "lon": 108.2022, "name": "Tasikmalaya, Indonesia", "desc": "Sang Mutiara dari Priangan Timur.", "country": "Indonesia", "landmark": "Kampung Naga"},
    "purwokerto": {"lat": -7.4214, "lon": 109.2302, "name": "Purwokerto, Indonesia", "desc": "Kota satria di Banyumas.", "country": "Indonesia", "landmark": "Baturaden"},
    "magelang": {"lat": -7.4705, "lon": 110.2178, "name": "Magelang, Indonesia", "desc": "Kota militer dan dekat Borobudur.", "country": "Indonesia", "landmark": "Candi Borobudur"},
    "surakarta": {"lat": -7.5666, "lon": 110.8266, "name": "Surakarta, Indonesia", "desc": "Juga dikenal sebagai Solo. Pusat budaya Jawa.", "country": "Indonesia", "landmark": "Keraton Surakarta"},
    "jember": {"lat": -8.1721, "lon": 113.6995, "name": "Jember, Indonesia", "desc": "Kota karnaval di Jawa Timur.", "country": "Indonesia", "landmark": "Papuma Beach"},
    "banyuwangi": {"lat": -8.2192, "lon": 114.3692, "name": "Banyuwangi, Indonesia", "desc": "The Sunrise of Java.", "country": "Indonesia", "landmark": "Kawah Ijen"},
    "palangkaraya": {"lat": -2.2083, "lon": 113.9167, "name": "Palangkaraya, Indonesia", "desc": "Ibukota Kalteng. Kota terluas di Indonesia.", "country": "Indonesia", "landmark": "Taman Nasional Sebangau"},
    "banjarmasin": {"lat": -3.3167, "lon": 114.5901, "name": "Banjarmasin, Indonesia", "desc": "Kota Seribu Sungai.", "country": "Indonesia", "landmark": "Pasar Terapung"},
    "samarinda": {"lat": -0.5022, "lon": 117.1536, "name": "Samarinda, Indonesia", "desc": "Ibukota Kaltim, di tepi Sungai Mahakam.", "country": "Indonesia", "landmark": "Sungai Mahakam"},
    "tarakan": {"lat": 3.3069, "lon": 117.6333, "name": "Tarakan, Indonesia", "desc": "Kota minyak di Kalimantan Utara.", "country": "Indonesia", "landmark": "Mangrove Center"},
    "palu": {"lat": -0.8917, "lon": 119.8707, "name": "Palu, Indonesia", "desc": "Ibukota Sulteng. Terletak di Teluk Palu.", "country": "Indonesia", "landmark": "Teluk Palu"},
    "kendari": {"lat": -3.9985, "lon": 122.5127, "name": "Kendari, Indonesia", "desc": "Ibukota Sulawesi Tenggara.", "country": "Indonesia", "landmark": "Pantai Nambo"},
    "gorontalo": {"lat": 0.5435, "lon": 123.0568, "name": "Gorontalo, Indonesia", "desc": "Kota Serambi Madinah di Sulawesi.", "country": "Indonesia", "landmark": "Benteng Otanaha"},
    "mataram": {"lat": -8.5833, "lon": 116.1167, "name": "Mataram, Indonesia", "desc": "Ibukota NTB di Pulau Lombok.", "country": "Indonesia", "landmark": "Pura Meru"},
    "kupang": {"lat": -10.1772, "lon": 123.607, "name": "Kupang, Indonesia", "desc": "Ibukota NTT. Kota Karang.", "country": "Indonesia", "landmark": "Pantai Lasiana"},
    "ambon": {"lat": -3.6958, "lon": 128.1814, "name": "Ambon, Indonesia", "desc": "Ibukota Maluku. Kota Musik Dunia.", "country": "Indonesia", "landmark": "Pantai Liang"},
    "ternate": {"lat": 0.7933, "lon": 127.3842, "name": "Ternate, Indonesia", "desc": "Kota rempah di kaki Gunung Gamalama.", "country": "Indonesia", "landmark": "Benteng Oranje"},
    "sorong": {"lat": -0.8761, "lon": 131.2556, "name": "Sorong, Indonesia", "desc": "Gerbang menuju Raja Ampat.", "country": "Indonesia", "landmark": "Raja Ampat"},
    "manokwari": {"lat": -0.8615, "lon": 134.062, "name": "Manokwari, Indonesia", "desc": "Ibukota Papua Barat.", "country": "Indonesia", "landmark": "Taman Gunung Meja"},
    "timika": {"lat": -4.5297, "lon": 136.8853, "name": "Timika, Indonesia", "desc": "Pusat industri tambang Papua.", "country": "Indonesia", "landmark": "Freeport"},
    "merauke": {"lat": -8.4991, "lon": 140.4042, "name": "Merauke, Indonesia", "desc": "Kota paling timur di Indonesia.", "country": "Indonesia", "landmark": "Taman Nasional Wasur"},

    # ===== ASIA =====
    "tokyo": {"lat": 35.6762, "lon": 139.6503, "name": "Tokyo, Jepang", "desc": "Ibukota Jepang. Pusat teknologi dan budaya pop. Populasi ~14 juta.", "country": "Jepang", "landmark": "Shibuya, Tokyo Tower, Senso-ji"},
    "osaka": {"lat": 34.6937, "lon": 135.5023, "name": "Osaka, Jepang", "desc": "Kota kuliner dan perdagangan terbesar kedua di Jepang.", "country": "Jepang", "landmark": "Kastil Osaka, Dotonbori"},
    "kyoto": {"lat": 35.0116, "lon": 135.7681, "name": "Kyoto, Jepang", "desc": "Kota seribu kuil. Pusat budaya tradisional Jepang.", "country": "Jepang", "landmark": "Kinkaku-ji, Fushimi Inari"},
    "seoul": {"lat": 37.5665, "lon": 126.9780, "name": "Seoul, Korea Selatan", "desc": "Ibukota Korea Selatan. Pusat K-Pop dan teknologi global.", "country": "Korea Selatan", "landmark": "Gyeongbokgung, N Seoul Tower"},
    "beijing": {"lat": 39.9042, "lon": 116.4074, "name": "Beijing, China", "desc": "Ibukota China. Pusat politik dan budaya. Kota Terlarang.", "country": "China", "landmark": "Tembok Besar, Kota Terlarang"},
    "shanghai": {"lat": 31.2304, "lon": 121.4737, "name": "Shanghai, China", "desc": "Kota terbesar di China. Pusat keuangan global.", "country": "China", "landmark": "The Bund, Oriental Pearl Tower"},
    "hongkong": {"lat": 22.3193, "lon": 114.1694, "name": "Hong Kong", "desc": "Pusat keuangan Asia dengan skyline ikonik.", "country": "China", "landmark": "Victoria Harbour, The Peak"},
    "taipei": {"lat": 25.0330, "lon": 121.5654, "name": "Taipei, Taiwan", "desc": "Ibukota Taiwan. Ikonik dengan Taipei 101.", "country": "Taiwan", "landmark": "Taipei 101"},
    "mumbai": {"lat": 19.0760, "lon": 72.8777, "name": "Mumbai, India", "desc": "Kota terbesar di India. Pusat Bollywood dan keuangan.", "country": "India", "landmark": "Gateway of India, Marine Drive"},
    "singapore": {"lat": 1.3521, "lon": 103.8198, "name": "Singapura", "desc": "Negara kota modern. Pusat keuangan Asia Tenggara.", "country": "Singapura", "landmark": "Marina Bay Sands, Merlion"},
    "kuala_lumpur": {"lat": 3.1390, "lon": 101.6869, "name": "Kuala Lumpur, Malaysia", "desc": "Ibukota Malaysia. Ikonik dengan Menara Kembar Petronas.", "country": "Malaysia", "landmark": "Petronas Twin Towers, Batu Caves"},
    "bangkok": {"lat": 13.7563, "lon": 100.5018, "name": "Bangkok, Thailand", "desc": "Ibukota Thailand. Pusat kuliner jalanan dan budaya.", "country": "Thailand", "landmark": "Grand Palace, Wat Phra Kaew"},
    "manila": {"lat": 14.5995, "lon": 120.9842, "name": "Manila, Filipina", "desc": "Ibukota Filipina. Kota dengan sejarah kolonial yang kaya.", "country": "Filipina", "landmark": "Intramuros, Rizal Park"},
    "hanoi": {"lat": 21.0278, "lon": 105.8342, "name": "Hanoi, Vietnam", "desc": "Ibukota Vietnam. Kota seribu tahun dengan budaya kaya.", "country": "Vietnam", "landmark": "Hoan Kiem Lake, Old Quarter"},
    "ho_chi_minh": {"lat": 10.8231, "lon": 106.6297, "name": "Ho Chi Minh, Vietnam", "desc": "Kota terbesar di Vietnam. Pusat ekonomi.", "country": "Vietnam", "landmark": "Ben Thanh Market, Cu Chi Tunnels"},

    # ===== TIMUR TENGAH =====
    "dubai": {"lat": 25.2048, "lon": 55.2708, "name": "Dubai, UEA", "desc": "Kota futuristik di padang pasir. Pusat bisnis dan kemewahan.", "country": "Uni Emirat Arab", "landmark": "Burj Khalifa, Palm Jumeirah"},
    "istanbul": {"lat": 41.0082, "lon": 28.9784, "name": "Istanbul, Turki", "desc": "Kota yang membentang di dua benua: Eropa dan Asia.", "country": "Turki", "landmark": "Hagia Sophia, Blue Mosque"},
    "cairo": {"lat": 30.0444, "lon": 31.2357, "name": "Kairo, Mesir", "desc": "Ibukota Mesir. Gerbang menuju Piramida Giza.", "country": "Mesir", "landmark": "Piramida Giza, Sphinx"},
    "mekkah": {"lat": 21.3891, "lon": 39.8579, "name": "Mekkah, Arab Saudi", "desc": "Kota suci umat Islam. Pusat ibadah haji.", "country": "Arab Saudi", "landmark": "Masjidil Haram, Ka'bah"},
    "doha": {"lat": 25.2854, "lon": 51.5310, "name": "Doha, Qatar", "desc": "Ibukota Qatar. Tuan rumah Piala Dunia 2022.", "country": "Qatar", "landmark": "Museum of Islamic Art, Souq Waqif"},
    "riyadh": {"lat": 24.7136, "lon": 46.6753, "name": "Riyadh, Arab Saudi", "desc": "Ibukota Arab Saudi. Pusat pemerintahan dan bisnis.", "country": "Arab Saudi", "landmark": "Kingdom Centre"},
    "tehran": {"lat": 35.6892, "lon": 51.3890, "name": "Teheran, Iran", "desc": "Ibukota Iran. Pusat sejarah dan budaya Persia.", "country": "Iran", "landmark": "Azadi Tower"},

    # ===== EROPA =====
    "london": {"lat": 51.5074, "lon": -0.1278, "name": "London, Inggris", "desc": "Ibukota Inggris. Pusat keuangan global. Populasi ~9 juta.", "country": "Inggris", "landmark": "Big Ben, London Eye, Buckingham Palace"},
    "paris": {"lat": 48.8566, "lon": 2.3522, "name": "Paris, Prancis", "desc": "Kota Cinta. Pusat mode, seni, dan kuliner dunia.", "country": "Prancis", "landmark": "Menara Eiffel, Louvre, Arc de Triomphe"},
    "berlin": {"lat": 52.5200, "lon": 13.4050, "name": "Berlin, Jerman", "desc": "Ibukota Jerman. Pusat sejarah, seni, dan inovasi.", "country": "Jerman", "landmark": "Brandenburg Gate, Berlin Wall"},
    "rome": {"lat": 41.9028, "lon": 12.4964, "name": "Roma, Italia", "desc": "Kota Abadi. Pusat sejarah Romawi kuno dan Vatikan.", "country": "Italia", "landmark": "Colosseum, Vatican City"},
    "amsterdam": {"lat": 52.3676, "lon": 4.9041, "name": "Amsterdam, Belanda", "desc": "Kota kanal, museum, dan budaya liberal.", "country": "Belanda", "landmark": "Anne Frank House, Rijksmuseum"},
    "moscow": {"lat": 55.7558, "lon": 37.6173, "name": "Moscow, Rusia", "desc": "Ibukota Rusia. Pusat sejarah dan politik Eropa Timur.", "country": "Rusia", "landmark": "Red Square, Kremlin, St. Basil's"},
    "barcelona": {"lat": 41.3874, "lon": 2.1686, "name": "Barcelona, Spanyol", "desc": "Kota seni dan arsitektur. Rumah bagi karya Gaudi.", "country": "Spanyol", "landmark": "Sagrada Familia, Park Guell"},
    "vienna": {"lat": 48.2082, "lon": 16.3738, "name": "Vienna, Austria", "desc": "Ibukota Austria. Kota musik klasik dan seni.", "country": "Austria", "landmark": "Schonbrunn Palace, St. Stephen's"},
    "prague": {"lat": 50.0755, "lon": 14.4378, "name": "Prague, Republik Ceko", "desc": "Kota seribu menara. Pusat sejarah Eropa Tengah.", "country": "Republik Ceko", "landmark": "Charles Bridge, Prague Castle"},
    "athens": {"lat": 37.9838, "lon": 23.7275, "name": "Athena, Yunani", "desc": "Ibukota Yunani. Pusat peradaban kuno dan demokrasi.", "country": "Yunani", "landmark": "Acropolis, Parthenon"},

    # ===== AMERIKA UTARA =====
    "new_york": {"lat": 40.7128, "lon": -74.0060, "name": "New York, AS", "desc": "Kota yang tidak pernah tidur. Pusat keuangan dan budaya global.", "country": "Amerika Serikat", "landmark": "Statue of Liberty, Times Square"},
    "los_angeles": {"lat": 34.0522, "lon": -118.2437, "name": "Los Angeles, AS", "desc": "Kota Hollywood. Pusat hiburan dan film dunia.", "country": "Amerika Serikat", "landmark": "Hollywood Sign, Walk of Fame"},
    "san_francisco": {"lat": 37.7749, "lon": -122.4194, "name": "San Francisco, AS", "desc": "Pusat teknologi Silicon Valley. Ikonik dengan Golden Gate.", "country": "Amerika Serikat", "landmark": "Golden Gate Bridge, Alcatraz"},
    "toronto": {"lat": 43.6532, "lon": -79.3832, "name": "Toronto, Kanada", "desc": "Kota terbesar di Kanada. Multikultural dan dinamis.", "country": "Kanada", "landmark": "CN Tower, Niagara Falls"},
    "mexico_city": {"lat": 19.4326, "lon": -99.1332, "name": "Mexico City, Meksiko", "desc": "Ibukota Meksiko. Kota terpadat di Amerika.", "country": "Meksiko", "landmark": "Zocalo, Teotihuacan"},
    "chicago": {"lat": 41.8781, "lon": -87.6298, "name": "Chicago, AS", "desc": "Kota angin besar. Pusat arsitektur dan blues.", "country": "Amerika Serikat", "landmark": "Willis Tower, Millennium Park"},

    # ===== AMERIKA SELATAN =====
    "rio_de_janeiro": {"lat": -22.9068, "lon": -43.1729, "name": "Rio de Janeiro, Brasil", "desc": "Kota samba, pantai Copacabana, dan Christ the Redeemer.", "country": "Brasil", "landmark": "Christ the Redeemer, Sugarloaf"},
    "buenos_aires": {"lat": -34.6037, "lon": -58.3816, "name": "Buenos Aires, Argentina", "desc": "Ibukota Argentina. Kota tango dan steak.", "country": "Argentina", "landmark": "Obelisco, La Boca"},
    "sao_paulo": {"lat": -23.5505, "lon": -46.6333, "name": "Sao Paulo, Brasil", "desc": "Kota terbesar di Amerika Selatan. Pusat keuangan Brasil.", "country": "Brasil", "landmark": "Paulista Avenue, Ibirapuera Park"},
    "lima": {"lat": -12.0464, "lon": -77.0428, "name": "Lima, Peru", "desc": "Ibukota Peru. Gerbang menuju Machu Picchu.", "country": "Peru", "landmark": "Plaza Mayor, Machu Picchu"},

    # ===== AFRIKA =====
    "cape_town": {"lat": -33.9249, "lon": 18.4241, "name": "Cape Town, Afrika Selatan", "desc": "Kota pelabuhan dengan Table Mountain yang ikonik.", "country": "Afrika Selatan", "landmark": "Table Mountain, Robben Island"},
    "nairobi": {"lat": -1.2921, "lon": 36.8219, "name": "Nairobi, Kenya", "desc": "Ibukota Kenya. Pusat safari dan konservasi alam.", "country": "Kenya", "landmark": "Nairobi National Park"},
    "casablanca": {"lat": 33.5731, "lon": -7.5898, "name": "Casablanca, Maroko", "desc": "Kota terbesar di Maroko. Pusat bisnis dan budaya.", "country": "Maroko", "landmark": "Hassan II Mosque"},
    "lagos": {"lat": 6.5244, "lon": 3.3792, "name": "Lagos, Nigeria", "desc": "Kota terbesar di Nigeria dan Afrika.", "country": "Nigeria", "landmark": "Lekki Conservation Centre"},

    # ===== OSEANIA =====
    "sydney": {"lat": -33.8688, "lon": 151.2093, "name": "Sydney, Australia", "desc": "Kota pelabuhan ikonik dengan Opera House dan Harbour Bridge.", "country": "Australia", "landmark": "Opera House, Harbour Bridge"},
    "melbourne": {"lat": -37.8136, "lon": 144.9631, "name": "Melbourne, Australia", "desc": "Kota budaya Australia. Pusat seni dan kuliner.", "country": "Australia", "landmark": "Federation Square"},
    "auckland": {"lat": -36.8485, "lon": 174.7633, "name": "Auckland, Selandia Baru", "desc": "Kota terbesar di Selandia Baru. Kota layar.", "country": "Selandia Baru", "landmark": "Sky Tower, Waitomo Caves"},
}


# ============================================================
# ALIAS MAP — Auto-generated + manual aliases
# ============================================================
def _build_alias_map() -> Dict[str, str]:
    """Build alias map automatically from location data + manual aliases"""
    aliases = {}

    # Auto-generate from keys and names
    for key, loc in LOCATIONS.items():
        aliases[key] = key
        # Name part (before comma)
        name_part = loc["name"].split(",")[0].strip().lower()
        if name_part != key:
            aliases[name_part] = key
        # Country
        country = loc.get("country", "").lower()
        if country:
            aliases[country] = key

    # Manual aliases for common variations
    manual = {
        "jogja": "yogyakarta", "yogya": "yogyakarta",
        "denpasar": "bali", "pulau dewata": "bali",
        "jayapura": "papua",
        "jkt": "jakarta", "batavia": "jakarta",
        "sby": "surabaya",
        "kota kembang": "bandung",
        "ujung pandang": "makassar",
        "banda aceh": "banda_aceh",
        "pangkal pinang": "pangkal_pinang",
        "kuala lumpur": "kuala_lumpur", "kl": "kuala_lumpur",
        "singapore": "singapore", "sg": "singapore",
        "hong kong": "hongkong",
        "ho chi minh": "ho_chi_minh", "saigon": "ho_chi_minh",
        "new york": "new_york", "nyc": "new_york",
        "los angeles": "los_angeles", "la": "los_angeles",
        "san francisco": "san_francisco", "sf": "san_francisco",
        "rio": "rio_de_janeiro", "rio de janeiro": "rio_de_janeiro",
        "buenos aires": "buenos_aires",
        "sao paulo": "sao_paulo",
        "cape town": "cape_town",
        "mexico city": "mexico_city",
        "kuala lumpur": "kuala_lumpur",
        "mecca": "mekkah", "makkah": "mekkah",
        "roma": "rome", "italia": "rome",
        "inggris": "london", "uk": "london",
        "prancis": "paris", "france": "paris",
        "jerman": "berlin", "germany": "berlin",
        "belanda": "amsterdam", "netherlands": "amsterdam",
        "rusia": "moscow", "russia": "moscow",
        "spanyol": "barcelona", "spain": "barcelona",
        "turki": "istanbul", "turkey": "istanbul",
        "mesir": "cairo", "egypt": "cairo",
        "arab saudi": "mekkah",
        "india": "mumbai",
        "thailand": "bangkok",
        "vietnam": "hanoi",
        "filipina": "manila",
        "brasil": "rio_de_janeiro", "brazil": "rio_de_janeiro",
        "argentina": "buenos_aires",
        "kanada": "toronto", "canada": "toronto",
        "australia": "sydney",
        "selandia baru": "auckland", "new zealand": "auckland",
        "qatar": "doha",
        "austria": "vienna",
        "yunani": "athens", "greece": "athens",
        "peru": "lima",
        "kenya": "nairobi",
        "maroko": "casablanca", "morocco": "casablanca",
        "nigeria": "lagos",
        "iran": "tehran",
        "indonesia": "jakarta",
        "jepang": "tokyo", "japan": "tokyo",
        "korea": "seoul", "korea selatan": "seoul",
        "china": "beijing", "tiongkok": "beijing",
        "amerika": "new_york", "usa": "new_york",
        "malaysia": "kuala_lumpur",
        "taiwan": "taipei",
    }
    aliases.update(manual)

    return aliases


ALIASES = _build_alias_map()


# ============================================================
# LOCATION FUNCTIONS
# ============================================================

def detect_location(user_input: str) -> Optional[str]:
    """Detect location from user input — cari alias terpanjang yang cocok"""
    lower = user_input.lower().strip()
    matched = []
    for alias, key in ALIASES.items():
        if len(alias) >= 2 and re.search(r'\b' + re.escape(alias) + r'\b', lower):
            matched.append((len(alias), key))
    if matched:
        matched.sort(reverse=True)
        return matched[0][1]
    return None


def get_location_info(location_key: str) -> Optional[Dict[str, Any]]:
    """Get location data with 3D globe coordinates"""
    loc = LOCATIONS.get(location_key)
    if not loc:
        return None

    lat_rad = math.radians(loc["lat"])
    lon_rad = math.radians(loc["lon"])
    radius = 5.0

    return {
        "key": location_key,
        "x": round(radius * math.cos(lat_rad) * math.sin(lon_rad), 4),
        "y": round(radius * math.sin(lat_rad), 4),
        "z": round(radius * math.cos(lat_rad) * math.cos(lon_rad), 4),
        "lat": loc["lat"],
        "lon": loc["lon"],
        "name": loc["name"],
        "desc": loc["desc"],
        "country": loc.get("country", ""),
        "landmark": loc.get("landmark", ""),
    }


def get_all_locations_3d() -> Dict[str, Dict]:
    """Return all locations with 3D globe coordinates"""
    result = {}
    for key, loc in LOCATIONS.items():
        lat_rad = math.radians(loc["lat"])
        lon_rad = math.radians(loc["lon"])
        radius = 5.0
        result[key] = {
            "x": round(radius * math.cos(lat_rad) * math.sin(lon_rad), 4),
            "y": round(radius * math.sin(lat_rad), 4),
            "z": round(radius * math.cos(lat_rad) * math.cos(lon_rad), 4),
            "name": loc["name"],
            "desc": loc["desc"],
            "lat": f'{abs(loc["lat"]):.4f}° {"S" if loc["lat"] < 0 else "N"}',
            "lon": f'{abs(loc["lon"]):.4f}° {"W" if loc["lon"] < 0 else "E"}',
            "country": loc.get("country", ""),
            "landmark": loc.get("landmark", ""),
        }
    return result


def search_locations(query: str) -> List[Dict]:
    """Search locations by name, country, or key"""
    q = query.lower()
    results = []
    for key, loc in LOCATIONS.items():
        if q in key or q in loc["name"].lower() or q in loc.get("country", "").lower():
            results.append(get_location_info(key))
    return results


def find_nearby(lat: float, lon: float, radius_km: float = 1000) -> List[Dict]:
    """Find locations near given coordinates using Haversine formula"""
    results = []
    for key, loc in LOCATIONS.items():
        dlat = math.radians(loc["lat"] - lat)
        dlon = math.radians(loc["lon"] - lon)
        a = (math.sin(dlat / 2) ** 2 +
             math.cos(math.radians(lat)) * math.cos(math.radians(loc["lat"])) *
             math.sin(dlon / 2) ** 2)
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
        dist = 6371 * c
        if dist <= radius_km:
            info = get_location_info(key)
            info["distance_km"] = round(dist, 1)
            results.append(info)
    results.sort(key=lambda x: x.get("distance_km", 0))
    return results


def get_countries() -> Dict[str, List[str]]:
    """Get list of all countries and their cities"""
    countries = {}
    for key, loc in LOCATIONS.items():
        country = loc.get("country", "")
        if country:
            countries.setdefault(country, []).append(key)
    return countries


def build_location_response(location_data: Dict, user_input: str) -> str:
    """Build a crisp, informative location response"""
    loc_name = location_data["name"]
    loc_desc = location_data["desc"]
    loc_lat = location_data["lat"]
    loc_lon = location_data["lon"]
    landmark = location_data.get("landmark", "")

    lat_str = f"{abs(loc_lat):.4f}°{'S' if loc_lat < 0 else 'N'}"
    lon_str = f"{abs(loc_lon):.4f}°{'W' if loc_lon < 0 else 'E'}"

    parts = [f"{loc_name}. {loc_desc}"]
    if landmark:
        parts.append(f"Landmark: {landmark}.")

    coord_keywords = ["koordinat", "latitude", "longitude", "posisi", "dimana", "di mana", "maps"]
    if any(w in user_input.lower() for w in coord_keywords):
        parts.append(f"Koordinat: {lat_str}, {lon_str}.")

    return " ".join(parts)
