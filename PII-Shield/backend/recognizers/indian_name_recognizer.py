"""
Custom Presidio Recognizer for Indian Person Names.

Uses a curated wordlist of common Indian names (first names + last names)
combined with context keywords and spaCy NER for robust detection.

Strategy:
  1. Direct wordlist match for known Indian names
  2. Context-based boosting (keywords near potential names)
  3. spaCy PERSON entity passthrough
"""

import re
import logging
from typing import List, Optional
from presidio_analyzer import Pattern, PatternRecognizer, RecognizerResult, EntityRecognizer
from presidio_analyzer.nlp_engine import NlpArtifacts

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# Curated Indian Name Wordlists
# ─────────────────────────────────────────────────────────────────────────────

INDIAN_FIRST_NAMES = {
    # Male – Hindi / North India
    "Aarav", "Aditya", "Ajay", "Akash", "Akshay", "Amit", "Amitabh", "Anand",
    "Anil", "Ankit", "Ankur", "Anshul", "Anurag", "Arjun", "Ashok", "Atul",
    "Ayush", "Bhaskar", "Bhavesh", "Deepak", "Dev", "Devesh", "Dhruv", "Dilip",
    "Gaurav", "Govind", "Hemant", "Himanshu", "Ishan", "Jagdish", "Jai",
    "Jay", "Karan", "Kartik", "Kishan", "Kiran", "Krishan", "Krishna",
    "Kumar", "Kunal", "Lalit", "Manish", "Manoj", "Mohit", "Mukesh",
    "Naman", "Neeraj", "Nikhil", "Nilesh", "Nitin", "Om", "Pankaj",
    "Parth", "Piyush", "Pranav", "Prateek", "Praveen", "Priyank",
    "Puneet", "Rahul", "Raj", "Rajat", "Rajesh", "Rajan", "Raju",
    "Rakesh", "Ram", "Ramesh", "Ravi", "Rohit", "Sachin", "Sahil",
    "Sanjay", "Sanjeev", "Saurabh", "Shailesh", "Shankar", "Shashank",
    "Shekhar", "Shiv", "Shivam", "Shreyas", "Shubham", "Siddharth",
    "Soham", "Sourabh", "Sudhir", "Suresh", "Suyash", "Tanmay",
    "Tarun", "Tushar", "Uday", "Umesh", "Vaibhav", "Vijay", "Vikas",
    "Vikram", "Vinay", "Vineet", "Vishal", "Vivek", "Yogesh",
    # Male – South India
    "Aakash", "Balaji", "Bharath", "Chandra", "Gokul", "Gopal",
    "Guru", "Harish", "Hari", "Karthik", "Kavin", "Mani", "Mohan",
    "Murali", "Naveen", "Parthasarathy", "Prabhu", "Pradeep", "Prasad",
    "Praveen", "Ramesh", "Ranjith", "Saravanan", "Selvam", "Senthil",
    "Srikanth", "Srinivas", "Subramanian", "Suresh", "Tamil", "Vignesh",
    "Vijayakumar", "Vinoth", "Viswa",
    # Female – Hindi / North India
    "Aanchal", "Aasha", "Aditi", "Ahana", "Aishwarya", "Alka", "Amrita",
    "Ananya", "Anjali", "Anushka", "Archana", "Arushi", "Asha", "Bhavna",
    "Charu", "Deepa", "Deepika", "Disha", "Divya", "Garima", "Geeta",
    "Gunjan", "Isha", "Jyoti", "Kajal", "Kajol", "Kamini", "Kavita",
    "Khushi", "Komal", "Kiran", "Lata", "Lavanya", "Madhuri", "Mansi",
    "Meena", "Meera", "Megha", "Monika", "Mridula", "Muskan",
    "Namrata", "Neelam", "Nidhi", "Nisha", "Nitu", "Pari", "Payal",
    "Pooja", "Prachi", "Prerna", "Priya", "Priyanka", "Radha", "Rakhi",
    "Rashmi", "Renu", "Richa", "Ritu", "Riya", "Rupali", "Sakshi",
    "Sangeeta", "Sara", "Shalini", "Shivani", "Shraddha", "Shreya",
    "Shubhra", "Simran", "Sneha", "Sonam", "Sonia", "Sunita",
    "Swati", "Tanvi", "Tanya", "Uma", "Usha", "Varsha", "Vedika",
    "Vidya", "Yamini",
    # Female – South India
    "Abinaya", "Aishwarya", "Anitha", "Arthi", "Bhavani", "Deepa",
    "Divya", "Geetha", "Hema", "Indira", "Janani", "Kavitha", "Keerthana",
    "Kumari", "Lakshmi", "Latha", "Malathi", "Meenakshi", "Menaka",
    "Nandhini", "Nithya", "Padma", "Pavithra", "Poornima", "Preethi",
    "Priyadarshini", "Radhika", "Ramya", "Rekha", "Revathi", "Saranya",
    "Savithri", "Selvi", "Shanthi", "Sridevi", "Subha", "Sujatha",
    "Sumathi", "Thenmozhi", "Uma", "Vasanthi", "Vidhya",
    # Marathi / Gujarati / Bengali
    "Amol", "Aniket", "Anirudh", "Chetan", "Girish", "Mangesh",
    "Nilesh", "Omkar", "Prasad", "Prashant", "Rutuja", "Sandeep",
    "Shruti", "Smita", "Supriya", "Swapna", "Tejas",
    "Abhik", "Debashish", "Indrajit", "Kaushik", "Partha", "Priyam",
    "Ritam", "Sayan", "Subhajit", "Surajit",
}

INDIAN_LAST_NAMES = {
    "Acharya", "Agarwal", "Aggarwal", "Agrawal", "Ahmed", "Anand",
    "Arora", "Bahl", "Baig", "Banerjee", "Batra", "Bhaskar",
    "Bhatt", "Bhatnagar", "Bhattacharya", "Bhonsle", "Bose",
    "Chakraborty", "Chandra", "Chatterjee", "Chauhan", "Chawla",
    "Chopra", "Choudhury", "Dalal", "Dar", "Das", "Datta",
    "Desai", "Deshpande", "Dey", "Dhar", "Dubey", "Dube",
    "Gandhi", "Garg", "Ghosh", "Gokhale", "Gopal", "Goswami",
    "Goyal", "Grover", "Guha", "Gulati", "Gupta", "Iyer",
    "Jain", "Jaiswal", "Jha", "Joshi", "Kamath", "Kapoor",
    "Kaur", "Khatri", "Kher", "Kumar", "Lal", "Luthra",
    "Malhotra", "Mandal", "Mehrotra", "Mehta", "Menon",
    "Mishra", "Mitra", "Modi", "Mohan", "Mukherjee",
    "Nair", "Narayanan", "Narula", "Nath", "Nayak",
    "Pande", "Pandey", "Parikh", "Patel", "Pathak",
    "Patil", "Pawar", "Pillai", "Prasad", "Raj",
    "Rajput", "Ramachandran", "Rana", "Rao", "Rathore",
    "Rawat", "Reddy", "Roy", "Saha", "Sahni", "Saxena",
    "Sen", "Seth", "Shah", "Sharma", "Shastri", "Shukla",
    "Singh", "Singhania", "Sinha", "Soni", "Srikanth",
    "Subramanian", "Sundarajan", "Tewari", "Thakur",
    "Trivedi", "Upadhyay", "Varma", "Verma", "Walia",
    "Yadav",
}

# Full names (first + last) for common combos
INDIAN_FULL_NAMES = set()
# Will be populated dynamically

# Context keywords that strongly suggest a name follows/precedes
NAME_CONTEXT_KEYWORDS = [
    r"\bmy name is\b",
    r"\bname:\s*",
    r"\bi am\b",
    r"\bi'm\b",
    r"\bthis is\b",
    r"\bcalled\b",
    r"\bcontact:\s*",
    r"\bsign(?:ed|ature)?(?:\s+by)?\b",
    r"\bapplicant(?:'s)?\s+name\b",
    r"\bcandidate(?:'s)?\s+name\b",
    r"\bMr\.?\b",
    r"\bMrs\.?\b",
    r"\bMs\.?\b",
    r"\bDr\.?\b",
    r"\bProf\.?\b",
    r"\bSir\b",
    r"\bMadam\b",
]

# Combined regex for any Indian first name with word boundaries
def _build_name_pattern():
    """Build case-sensitive word-boundary pattern for Indian names."""
    all_first = sorted(INDIAN_FIRST_NAMES, key=len, reverse=True)
    all_last = sorted(INDIAN_LAST_NAMES, key=len, reverse=True)
    all_names = all_first + all_last
    escaped = [re.escape(n) for n in all_names]
    return r"\b(" + "|".join(escaped) + r")\b"


class IndianNameRecognizer(EntityRecognizer):
    """
    Custom Presidio recognizer for Indian person names.
    Uses a curated wordlist + context keyword boosting.
    """

    EXPECTED_CONFIDENCE_LEVEL = 0.75
    CONTEXT_BOOST = 0.15

    def __init__(self):
        super().__init__(
            supported_entities=["PERSON"],
            name="indian-name-recognizer",
            supported_language="en",
        )
        self._name_pattern = re.compile(_build_name_pattern(), re.IGNORECASE)
        self._context_patterns = [re.compile(p, re.IGNORECASE) for p in NAME_CONTEXT_KEYWORDS]
        logger.info(
            f"IndianNameRecognizer loaded with {len(INDIAN_FIRST_NAMES)} first names "
            f"and {len(INDIAN_LAST_NAMES)} last names"
        )

    # Regex to detect all email spans (to skip names found inside email local-parts)
    _EMAIL_PATTERN = re.compile(r'\b[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}\b')

    def load(self):
        pass  # Nothing to load at runtime

    def analyze(self, text: str, entities: List[str], nlp_artifacts: NlpArtifacts) -> List[RecognizerResult]:
        results = []

        # Pre-detect email spans so we can skip name matches inside them
        email_spans = [(m.start(), m.end()) for m in self._EMAIL_PATTERN.finditer(text)]

        # Find all matches in text
        for match in self._name_pattern.finditer(text):
            name = match.group(0)
            start = match.start()
            end = match.end()

            # Skip if it's part of a larger word (e.g., "Vikas" in "Vikaspur")
            if start > 0 and text[start - 1].isalpha():
                continue
            if end < len(text) and text[end].isalpha():
                continue

            # Skip if this name appears inside an email address (e.g., rahul@gmail.com)
            inside_email = any(
                es <= start and end <= ee
                for es, ee in email_spans
            )
            if inside_email:
                continue

            confidence = self.EXPECTED_CONFIDENCE_LEVEL

            # Boost confidence if a context keyword appears nearby (within 60 chars)
            window_start = max(0, start - 60)
            window_end = min(len(text), end + 60)
            window = text[window_start:window_end]

            for ctx_pattern in self._context_patterns:
                if ctx_pattern.search(window):
                    confidence = min(1.0, confidence + self.CONTEXT_BOOST)
                    break

            # Check if followed by an Indian last name (full name → higher confidence)
            remaining = text[end:].lstrip()
            remaining_lower = remaining.lower()
            matched_last = None
            for last_name in INDIAN_LAST_NAMES:
                if remaining_lower.startswith(last_name.lower()):
                    matched_last = last_name
                    break

            if matched_last:
                # Extend to include last name
                new_end = end + (len(text[end:]) - len(remaining)) + len(matched_last)
                confidence = min(1.0, confidence + 0.15)
                results.append(RecognizerResult(
                    entity_type="PERSON",
                    start=start,
                    end=new_end,
                    score=confidence,
                ))
            else:

                results.append(RecognizerResult(
                    entity_type="PERSON",
                    start=start,
                    end=end,
                    score=confidence,
                ))

        return results
