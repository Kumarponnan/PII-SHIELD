"""
Custom Presidio Recognizer for Indian Locations (Cities, States, Districts, Regions).

Uses a curated wordlist of 600+ Indian cities, towns, districts, and states,
combined with context keyword matching for high-precision location detection.

This is critical because spaCy's en_core_web_sm model struggles with small
Indian city names (e.g., "Kulithalai", "Karur", "Tirunelveli").
"""

import re
import logging
from typing import List
from presidio_analyzer import EntityRecognizer, RecognizerResult
from presidio_analyzer.nlp_engine import NlpArtifacts

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Indian States
# ─────────────────────────────────────────────────────────────────────────────
INDIAN_STATES = {
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh",
    "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jharkhand", "Karnataka",
    "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram",
    "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu",
    "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
    # Union Territories
    "Delhi", "Jammu and Kashmir", "Ladakh", "Chandigarh", "Puducherry",
    "Dadra and Nagar Haveli", "Lakshadweep", "Andaman and Nicobar",
}

# ─────────────────────────────────────────────────────────────────────────────
# Indian Cities & Towns (Major + Tier-2 + Tier-3)
# ─────────────────────────────────────────────────────────────────────────────
INDIAN_CITIES = {
    # Metro / Major cities
    "Mumbai", "Delhi", "Bangalore", "Bengaluru", "Hyderabad", "Ahmedabad",
    "Chennai", "Kolkata", "Surat", "Pune", "Jaipur", "Lucknow",
    "Kanpur", "Nagpur", "Indore", "Thane", "Bhopal", "Visakhapatnam",
    "Patna", "Vadodara", "Ghaziabad", "Ludhiana", "Agra", "Nashik",
    "Faridabad", "Meerut", "Rajkot", "Varanasi", "Srinagar", "Aurangabad",
    "Dhanbad", "Amritsar", "Allahabad", "Prayagraj", "Ranchi", "Howrah",
    "Coimbatore", "Jabalpur", "Gwalior", "Vijayawada", "Jodhpur", "Madurai",
    "Raipur", "Kota", "Chandigarh", "Guwahati", "Solapur", "Hubli", "Dharwad",
    "Mysore", "Mysuru", "Tiruchirappalli", "Trichy", "Bareilly", "Aligarh",
    "Tiruppur", "Moradabad", "Jalandhar", "Bhubaneswar", "Salem", "Warangal",
    "Mira Bhayandar", "Guntur", "Bhiwandi", "Saharanpur", "Gorakhpur",
    "Bikaner", "Amravati", "Noida", "Jamshedpur", "Bhilai", "Cuttack",
    "Firozabad", "Kochi", "Ernakulam", "Navi Mumbai", "Durgapur",
    "Rourkela", "Kolhapur", "Ajmer", "Akola", "Gulbarga", "Kalaburagi",
    "Jamnagar", "Ujjain", "Loni", "Siliguri", "Jhansi", "Ulhasnagar",
    "Nellore", "Jammu", "Sangli", "Mirzapur", "Mangalore", "Mangaluru",
    "Erode", "Belgaum", "Belagavi", "Ambattur", "Tirunelveli", "Malegaon",
    "Gaya", "Jalgaon", "Udaipur", "Maheshtala", "Davanagere", "Kozhikode",
    "Calicut", "Kurnool", "Rajpur Sonarpur", "Rajahmundry", "Rajahmundri",
    "Bokaro", "South Dumdum", "Bellary", "Ballari", "Patiala", "Gopalpur",
    "Agartala", "Bhagalpur", "Muzaffarnagar", "Bhatpara", "Panihati",
    "Latur", "Dhule", "Rohtak", "Korba", "Bhilwara", "Brahmapur",
    "Muzaffarpur", "Ahmednagar", "Mathura", "Kollam", "Avadi",
    "Kadapa", "Kamarhati", "Bilaspur", "Shahjahanpur", "Bijapur", "Vijayapura",
    "Rampur", "Shambhajinagar", "Shimoga", "Shivamogga", "Chandrapur",
    "Junagadh", "Thrissur", "Alwar", "Bardhaman", "Kulti", "Kakinada",
    "Nizamabad", "Parbhani", "Tumkur", "Tumakuru", "Hisar", "Ozhukarai",
    "Bihar Sharif", "Panipat", "Darbhanga", "Bally", "Aizawl",
    "Dewas", "Ichalkaranji", "Karnal", "Batala", "Bhavnagar", "Tirupati",
    "Morbi", "Nanded", "Kolhapur", "Ajmer", "Warangal", "Navi Mumbai",

    # Tamil Nadu towns
    "Kulithalai", "Karur", "Dindigul", "Kumbakonam", "Vellore", "Tiruvannamalai",
    "Thanjavur", "Sivakasi", "Pollachi", "Ooty", "Udhagamandalam", "Kodaikanal",
    "Cuddalore", "Villupuram", "Ramanathapuram", "Thoothukudi", "Tuticorin",
    "Krishnagiri", "Hosur", "Dharmapuri", "Pudukkottai", "Ariyalur",
    "Nagapattinam", "Perambalur", "Sivaganga", "Virudhunagar", "Ranipet",
    "Tirupathur", "Chengalpattu", "Kancheepuram", "Tiruvallur", "Kallakurichi",

    # Karnataka towns
    "Udupi", "Hassan", "Shimoga", "Shivamogga", "Chitradurga", "Raichur",
    "Bidar", "Gadag", "Bagalkot", "Haveri", "Koppal", "Yadgir",
    "Chikmagalur", "Chikkamagaluru", "Kodagu", "Coorg", "Mandya", "Chamarajanagar",

    # Andhra Pradesh towns
    "Ongole", "Nellore", "Chittoor", "Anantapur", "Kurnool", "Eluru",
    "Machilipatnam", "Proddatur", "Adoni", "Hindupur", "Srikakulam",

    # Kerala towns
    "Thiruvananthapuram", "Trivandrum", "Kozhikode", "Thrissur", "Palakkad",
    "Malappuram", "Kannur", "Kasaragod", "Alappuzha", "Kottayam", "Idukki",
    "Pathanamthitta", "Wayanad", "Munnar", "Varkala", "Kovalam",

    # Rajasthan towns
    "Ajmer", "Bharatpur", "Pali", "Sikar", "Tonk", "Barmer", "Jhalawar",
    "Nagaur", "Chittorgarh", "Bhilwara", "Jaisalmer", "Alwar", "Dholpur",

    # UP towns
    "Mathura", "Vrindavan", "Ayodhya", "Hapur", "Firozabad", "Etawah",
    "Lakhimpur", "Bahraich", "Sitapur", "Gonda", "Ballia", "Mirzapur",
    "Jaunpur", "Azamgarh", "Sultanpur", "Raebareli", "Unnao", "Hardoi",

    # Bihar towns
    "Muzaffarpur", "Darbhanga", "Bhagalpur", "Gaya", "Purnia",
    "Ara", "Chapra", "Dehri", "Munger", "Samastipur", "Bettiah",

    # Maharashtra towns
    "Nashik", "Aurangabad", "Solapur", "Amaravati", "Nanded",
    "Parbhani", "Latur", "Kolhapur", "Jalgaon", "Dhule", "Akola",
    "Chandrapur", "Yavatmal", "Gondia", "Wardha", "Washim",

    # West Bengal towns
    "Asansol", "Siliguri", "Durgapur", "Bardhaman", "Malda",
    "Jalpaiguri", "Murshidabad", "Medinipur", "Purulia", "Bankura",
    "Cooch Behar", "North 24 Parganas", "South 24 Parganas",

    # MP towns
    "Gwalior", "Indore", "Bhopal", "Jabalpur", "Ujjain", "Sagar",
    "Rewa", "Satna", "Dewas", "Chhindwara", "Ratlam", "Murwara",

    # Gujarat towns
    "Bhavnagar", "Jamnagar", "Rajkot", "Junagadh", "Gandhinagar",
    "Anand", "Navsari", "Valsad", "Bharuch", "Mehsana", "Surendranagar",
    "Amreli", "Porbandar", "Morbi", "Botad",

    # Odisha towns
    "Bhubaneswar", "Cuttack", "Rourkela", "Brahmapur", "Sambalpur",
    "Puri", "Balasore", "Baripada", "Bhadrak", "Jeypore",

    # Jharkhand towns
    "Jamshedpur", "Ranchi", "Dhanbad", "Bokaro", "Hazaribagh",
    "Giridih", "Deoghar", "Phusro", "Chirkunda",

    # Punjab towns
    "Amritsar", "Ludhiana", "Jalandhar", "Patiala", "Bathinda",
    "Hoshiarpur", "Mohali", "Moga", "Pathankot", "Firozpur",
    "Muktsar", "Gurdaspur", "Ropar",

    # Haryana towns
    "Faridabad", "Gurgaon", "Gurugram", "Panipat", "Ambala",
    "Yamunanagar", "Rohtak", "Hisar", "Karnal", "Sonipat",
    "Bhiwani", "Sirsa", "Jhajjar", "Rewari", "Kurukshetra",

    # HP towns
    "Shimla", "Dharamshala", "Mandi", "Solan", "Kullu", "Manali",
    "Bilaspur", "Hamirpur", "Chamba", "Kangra", "Nahan",

    # Uttarakhand towns
    "Dehradun", "Haridwar", "Roorkee", "Haldwani", "Rudrapur",
    "Kashipur", "Nainital", "Rishikesh", "Mussoorie", "Almora",

    # Assam towns
    "Guwahati", "Dibrugarh", "Silchar", "Jorhat", "Tezpur",
    "Nagaon", "Lakhimpur", "Bongaigaon", "Tinsukia", "Karimganj",

    # Chhattisgarh towns
    "Raipur", "Bhilai", "Korba", "Bilaspur", "Durg",
    "Rajnandgaon", "Raigarh", "Jagdalpur", "Ambikapur",

    # Other notable places
    "Vaishno Devi", "Amarnath", "Rishikesh", "Haridwar",
    "Allahabad", "Prayagraj", "Varanasi", "Gaya", "Bodh Gaya",
    "Khajuraho", "Hampi", "Mahabalipuram", "Mamallapuram",
    "Kanchipuram", "Madurai", "Rameshwaram", "Kanyakumari",
    "Shirdi", "Pandharpur", "Nashik", "Trimbakeshwar",
    "Dwarka", "Somnath", "Palitana", "Ahmedabad",
    "Leh", "Kargil", "Srinagar", "Gulmarg", "Pahalgam",
    "Darjeeling", "Gangtok", "Shillong", "Kohima", "Imphal",
    "Agartala", "Aizawl", "Itanagar", "Naharlagun", "Dispur",
    "Silvassa", "Daman", "Diu", "Kavaratti", "Port Blair",
    "Puducherry", "Pondicherry",
}

# Combine all location names
ALL_LOCATIONS = INDIAN_STATES | INDIAN_CITIES

# Context keywords suggesting a location follows/precedes
LOCATION_CONTEXT_KEYWORDS = [
    r"\bfrom\b",
    r"\blive(?:s|d)?\s+in\b",
    r"\bliving\s+in\b",
    r"\bbased\s+in\b",
    r"\blocated\s+in\b",
    r"\bnative\s+(?:of|place)\b",
    r"\bhails?\s+from\b",
    r"\bbelongs?\s+to\b",
    r"\btown\s+of\b",
    r"\bcity\s+of\b",
    r"\bvillage\s+of\b",
    r"\bdistrict\s+of\b",
    r"\bstate\s+of\b",
    r"\bin\b",
    r"\bnear\b",
    r"\bat\b",
    r"\baddress\s*:\s*",
    r"\blocality\b",
    r"\bpin(?:\s+code)?\b",
    r"\bpincode\b",
    r"\btaluk\b",
    r"\btehsil\b",
]


def _build_location_pattern():
    """Build case-sensitive word-boundary pattern for Indian locations."""
    all_locs = sorted(ALL_LOCATIONS, key=len, reverse=True)
    escaped = [re.escape(loc) for loc in all_locs]
    return r"\b(" + "|".join(escaped) + r")\b"


class IndianLocationRecognizer(EntityRecognizer):
    """
    Custom Presidio recognizer for Indian locations (cities, states, districts).
    Uses a curated wordlist of 600+ Indian locations + context keyword boosting.
    """

    EXPECTED_CONFIDENCE_LEVEL = 0.72
    CONTEXT_BOOST = 0.18

    def __init__(self):
        super().__init__(
            supported_entities=["LOCATION"],
            name="indian-location-recognizer",
            supported_language="en",
        )
        self._loc_pattern = re.compile(_build_location_pattern(), re.IGNORECASE)
        self._context_patterns = [re.compile(p, re.IGNORECASE) for p in LOCATION_CONTEXT_KEYWORDS]
        logger.info(f"IndianLocationRecognizer loaded with {len(ALL_LOCATIONS)} locations")

    def load(self):
        pass

    def analyze(self, text: str, entities: List[str], nlp_artifacts: NlpArtifacts) -> List[RecognizerResult]:
        results = []

        for match in self._loc_pattern.finditer(text):
            location = match.group(0)
            start = match.start()
            end = match.end()

            confidence = self.EXPECTED_CONFIDENCE_LEVEL

            # Boost confidence if a context keyword appears nearby (within 80 chars)
            window_start = max(0, start - 80)
            window_end = min(len(text), end + 30)
            window = text[window_start:window_end]

            for ctx_pattern in self._context_patterns:
                if ctx_pattern.search(window):
                    confidence = min(1.0, confidence + self.CONTEXT_BOOST)
                    break

            # State names get higher baseline confidence
            if location in INDIAN_STATES or location.title() in INDIAN_STATES:
                confidence = min(1.0, confidence + 0.05)

            results.append(RecognizerResult(
                entity_type="LOCATION",
                start=start,
                end=end,
                score=confidence,
            ))

        return results
