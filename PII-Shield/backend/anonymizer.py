"""
Anonymization Module for PII Redaction.

This module provides functionality to replace detected PII with realistic synthetic values.
It maintains consistency across the text - if the same PII appears multiple times,
it will be replaced with the same synthetic value.
"""

import logging
import re
from typing import Dict, List, Any, Tuple
from faker import Faker
from collections import defaultdict
import io
from typing import Optional

try:
    import docx
except Exception:
    docx = None

try:
    from PyPDF2 import PdfReader
except Exception:
    PdfReader = None

try:
    import fitz
except Exception:
    fitz = None

# ─────────────────────────────────────────────────────────────────────────────
# Rich Indian Synthetic Datasets for natural anonymization
# ─────────────────────────────────────────────────────────────────────────────

INDIAN_SYNTHETIC_NAMES = [
    "Arjun Sharma", "Priya Patel", "Rahul Verma", "Sneha Rao", "Amit Singh",
    "Sunita Reddy", "Vikram Malhotra", "Ananya Iyer", "Karan Mehta", "Divya Nair",
    "Rohan Gupta", "Pooja Joshi", "Suresh Kumar", "Deepika Pillai", "Naveen Bose",
    "Kavitha Krishnan", "Manoj Tiwari", "Shreya Agarwal", "Aditya Kapoor", "Ritu Sinha",
    "Harish Pandey", "Meena Desai", "Rajesh Bhatt", "Lakshmi Chandran", "Sandeep Mishra",
    "Gayatri Rao", "Prakash Nayak", "Anjali Deshpande", "Varun Trivedi", "Swati Dubey",
    "Vijay Kumar", "Nalini Murthy", "Sanjay Choudhary", "Radha Krishnamurthy", "Ganesh Patil",
    "Sudha Venkataraman", "Ramesh Pillai", "Usha Narayanan", "Ashok Banerjee", "Padma Subramaniam",
    "Ravi Shankar", "Saranya Balaji", "Mohan Das", "Yamini Srinivasan", "Sunil Ghosh",
    "Revathi Rajendran", "Ajay Saxena", "Bharathi Natarajan", "Vinod Sharma", "Geetha Rajan",
    "Deepak Yadav", "Malathi Gopal", "Prabhu Kamath", "Jyothi Menon", "Girish Pawar",
    "Hema Sundaram", "Nilesh Kulkarni", "Archana Venkatraman", "Sridhar Balakrishnan",
    "Nirmala Krishnan", "Arun Shetty", "Janani Rajan", "Bala Subramanian", "Pushpa Bhat",
    "Krishnamurthy Iyer", "Sumathi Nadar", "Muthukumar Raja", "Selvi Palaniappan",
    "Ramachandran Nair", "Saraswathi Pillai", "Narayanan Menon", "Vimala Devi",
    "Thiruvenkatam", "Subashini Raj", "Senthilkumar Murugan", "Preethi Sundararajan",
    "Venkataraman", "Brinda Suresh", "Kalyanaraman", "Thenmozhi Arumugam",
]

INDIAN_SYNTHETIC_FIRST_NAMES = [
    "Arjun", "Priya", "Rahul", "Sneha", "Amit", "Sunita", "Vikram", "Ananya",
    "Karan", "Divya", "Rohan", "Pooja", "Suresh", "Deepika", "Naveen",
    "Kavitha", "Manoj", "Shreya", "Aditya", "Ritu", "Harish", "Meena",
    "Rajesh", "Lakshmi", "Sandeep", "Gayatri", "Prakash", "Anjali",
    "Varun", "Swati", "Vijay", "Nalini", "Sanjay", "Radha", "Ganesh",
]

INDIAN_SYNTHETIC_LOCATIONS = [
    "Bengaluru", "Mumbai", "Chennai", "Hyderabad", "Pune", "Jaipur",
    "Ahmedabad", "Kolkata", "Noida", "Coimbatore", "Mysuru", "Kochi",
    "Chandigarh", "Nagpur", "Indore", "Bhopal", "Vadodara", "Lucknow",
    "Patna", "Visakhapatnam", "Surat", "Kanpur", "Thiruvananthapuram",
    "Madurai", "Tiruchirappalli", "Salem", "Erode", "Tiruppur",
    "Mangaluru", "Hubli", "Belagavi", "Davanagere", "Shimoga",
    "Nashik", "Aurangabad", "Kolhapur", "Solapur", "Amravati",
    "Guwahati", "Bhubaneswar", "Raipur", "Dehradun", "Agartala",
    "Jammu", "Srinagar", "Ranchi", "Bhopal", "Raipur",
    "Navi Mumbai", "Thane", "Gurgaon", "Gurugram", "Faridabad",
    "Ghaziabad", "Meerut", "Agra", "Varanasi", "Allahabad", "Prayagraj",
    "Ludhiana", "Amritsar", "Jalandhar", "Patiala", "Bathinda",
    "Jodhpur", "Udaipur", "Ajmer", "Bikaner", "Kota",
    "Vijayawada", "Guntur", "Nellore", "Kurnool", "Rajahmundry",
    "Warangal", "Karimnagar", "Nizamabad", "Khammam",
    "Thrissur", "Kozhikode", "Palakkad", "Alappuzha", "Kollam",
    "Panaji", "Margao", "Mapusa",
]

INDIAN_SYNTHETIC_ORGS = [
    "XYZ Technologies", "Acme Corporation", "Tech Solutions Pvt Ltd",
    "Innovate India Ltd", "Global Systems Inc", "Bharat Industries",
    "Sunrise Enterprises", "Apex Software Pvt Ltd", "Synergy Consulting",
    "Vega InfoTech", "Stellar Innovations", "Horizon Analytics",
    "Pioneer Solutions", "Nexus Technologies", "Matrix Systems Ltd",
    "Vertex Digital", "Catalyst Solutions", "Prism Analytics Pvt Ltd",
    "Epsilon Software", "Delta Corp", "Omni Systems", "Sigma Technologies",
    "Alpha Data Solutions", "Beta InfoSystems", "Gamma Ventures",
    "Prabhat Technologies", "Bhavya Enterprises", "Sriram Solutions",
    "Chandra Systems", "Surya InfoTech", "Krishana Digital Services",
]

INDIAN_SYNTHETIC_EMAILS = [
    "arjun.sharma@example.com", "priya.patel@example.in", "rahul.verma@testmail.com",
    "sneha.rao@sampledomain.in", "amit.singh@demo.org", "sunita.r@exampleco.com",
    "vikram.m@techcorp.in", "ananya.iyer@sample.net", "karan.mehta@example.com",
    "divya.nair@testdomain.in", "rohan.gupta@dummy.org", "pooja.joshi@fakeemail.com",
    "suresh.k@samplemail.in", "deepika.p@example.net", "naveen.b@mockdomain.com",
    "kavitha.k@testcompany.in", "manoj.t@examplecorp.com", "shreya.a@fakeemail.org",
]

INDIAN_SYNTHETIC_PHONES = [
    "+91 9123456789", "+91 9876543210", "+91 9012345678", "+91 9898989898",
    "+91 8123456789", "+91 8765432109", "+91 7123456789", "+91 7654321098",
    "+91 9956139256", "+91 9234567890", "+91 9345678901", "+91 9456789012",
    "+91 9567890123", "+91 9678901234", "+91 9789012345", "+91 8901234567",
    "+91 8234567890", "+91 8345678901", "+91 8456789012", "+91 8567890123",
    "+91 7890123456", "+91 7234567890", "+91 7345678901", "+91 7456789012",
    "+91 6789012345", "+91 6234567890", "+91 6345678901", "+91 6456789012",
]


def _stable_index(original_value: str, list_length: int) -> int:
    """Deterministically pick an index using hash of original value for consistency."""
    h = 0
    for ch in original_value:
        h = (h * 31 + ord(ch)) & 0xFFFFFFFF
    return h % list_length


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PIIAnonymizer:
    """
    Anonymizes detected PII entities by replacing them with realistic synthetic values.
    Ensures consistency: same PII always gets replaced with the same synthetic value.
    """

    def __init__(self, seed: int = None):
        """
        Initialize the anonymizer with Faker for generating synthetic data.
        
        Args:
            seed: Random seed for reproducibility (optional)
        """
        self.fake = Faker('en_IN')  # Use Indian locale for realistic data
        if seed:
            Faker.seed(seed)
        
        # Store mappings for consistency
        self.pii_mapping: Dict[str, str] = {}
        self.entity_type_mapping: Dict[str, List[str]] = defaultdict(list)
        
        logger.info("PIIAnonymizer initialized")

    def anonymize(self, text: str, entities: List[Dict[str, Any]]) -> Tuple[str, Dict[str, Any]]:
        """
        Anonymize detected PII entities in text.
        
        Args:
            text: Original text containing PII
            entities: List of detected PII entities with positions
            
        Returns:
            Tuple of (anonymized_text, anonymization_report)
            
        Example:
            >>> anonymizer = PIIAnonymizer()
            >>> text = "My name is Kumar. My email is kumar@gmail.com"
            >>> entities = [
            >>>     {"entity_type": "PERSON", "start": 11, "end": 16, "text": "Kumar"},
            >>>     {"entity_type": "EMAIL_ADDRESS", "start": 30, "end": 48, "text": "kumar@gmail.com"}
            >>> ]
            >>> anon_text, report = anonymizer.anonymize(text, entities)
            >>> # anon_text = "My name is Rajesh. My email is rajesh.sharma@example.com"
        """
        try:
            # Sort entities by start position in reverse order to avoid offset issues
            sorted_entities = sorted(entities, key=lambda x: x["start"], reverse=True)
            
            anonymized_text = text
            anonymization_report = {
                "original_text": text,
                "anonymized_text": "",
                "replacements": [],
                "entity_summary": defaultdict(int)
            }
            
            # Replace each entity
            for entity in sorted_entities:
                original_value = entity["text"]
                entity_type = entity["entity_type"]
                
                # Get synthetic value (with consistency check)
                synthetic_value = self._get_synthetic_value(original_value, entity_type)
                
                # Replace in text
                anonymized_text = (
                    anonymized_text[:entity["start"]] +
                    synthetic_value +
                    anonymized_text[entity["end"]:]
                )
                
                # Record replacement
                anonymization_report["replacements"].append({
                    "original": original_value,
                    "synthetic": synthetic_value,
                    "entity_type": entity_type,
                    "position": {
                        "start": entity["start"],
                        "end": entity["end"]
                    }
                })
                
                anonymization_report["entity_summary"][entity_type] += 1
            
            anonymization_report["anonymized_text"] = anonymized_text
            logger.info(f"Anonymized {len(sorted_entities)} entities")
            
            return anonymized_text, dict(anonymization_report)
            
        except Exception as e:
            logger.error(f"Error during anonymization: {str(e)}")
            raise

    def _get_synthetic_value(self, original_value: str, entity_type: str) -> str:
        """
        Get synthetic value for a PII entity, ensuring consistency.
        
        Args:
            original_value: Original PII value
            entity_type: Type of PII entity
            
        Returns:
            Synthetic replacement value
        """
        # Check if we've already seen this value
        if original_value in self.pii_mapping:
            return self.pii_mapping[original_value]
        
        # Generate new synthetic value based on entity type
        synthetic_value = self._generate_synthetic(original_value, entity_type)
        
        # Store mapping for consistency
        self.pii_mapping[original_value] = synthetic_value
        self.entity_type_mapping[entity_type].append(original_value)
        
        return synthetic_value

    def _generate_synthetic(self, original_value: str, entity_type: str) -> str:
        """
        Generate synthetic value based on entity type.
        Uses curated Indian datasets for realistic replacements.
        """
        try:
            ov = original_value.strip()

            if entity_type == "PERSON":
                # Check if it looks like a full name (has a space) or single name
                if " " in ov:
                    idx = _stable_index(ov, len(INDIAN_SYNTHETIC_NAMES))
                    return INDIAN_SYNTHETIC_NAMES[idx]
                else:
                    # Single word name — return a full name for naturalness
                    idx = _stable_index(ov, len(INDIAN_SYNTHETIC_NAMES))
                    return INDIAN_SYNTHETIC_NAMES[idx]

            elif entity_type == "EMAIL_ADDRESS":
                idx = _stable_index(ov, len(INDIAN_SYNTHETIC_EMAILS))
                return INDIAN_SYNTHETIC_EMAILS[idx]

            elif entity_type in ["PHONE_NUMBER", "MOBILE"]:
                idx = _stable_index(ov, len(INDIAN_SYNTHETIC_PHONES))
                return INDIAN_SYNTHETIC_PHONES[idx]

            elif entity_type == "LOCATION":
                idx = _stable_index(ov, len(INDIAN_SYNTHETIC_LOCATIONS))
                result = INDIAN_SYNTHETIC_LOCATIONS[idx]
                # Ensure replacement is different from original
                if result.lower() == ov.lower():
                    idx = (idx + 1) % len(INDIAN_SYNTHETIC_LOCATIONS)
                    result = INDIAN_SYNTHETIC_LOCATIONS[idx]
                return result

            elif entity_type == "ORGANIZATION":
                idx = _stable_index(ov, len(INDIAN_SYNTHETIC_ORGS))
                return INDIAN_SYNTHETIC_ORGS[idx]

            elif entity_type == "AADHAAR":
                return self._generate_aadhaar()

            elif entity_type == "PAN":
                return self._generate_pan()

            elif entity_type == "PASSPORT":
                return self._generate_passport()

            elif entity_type == "CREDIT_CARD":
                return self.fake.credit_card_number()

            elif entity_type == "IP_ADDRESS":
                return self.fake.ipv4_private()

            elif entity_type == "URL":
                return "https://example.com/sample"

            else:
                # Default: return a masked version with type label
                return f"[{entity_type}]"

        except Exception as e:
            logger.error(f"Error generating synthetic value for {entity_type}: {str(e)}")
            return f"[{entity_type}]"

    def _generate_aadhaar(self) -> str:
        """
        Generate a fake but valid-looking Aadhaar number.
        
        Returns:
            12-digit fake Aadhaar number
        """
        import random
        # Generate 12 random digits ensuring not all same
        digits = [random.randint(0, 9) for _ in range(12)]
        
        # Ensure not all digits are same
        while len(set(digits)) == 1:
            digits = [random.randint(0, 9) for _ in range(12)]
        
        aadhaar = ''.join(map(str, digits))
        return f"{aadhaar[:4]} {aadhaar[4:8]} {aadhaar[8:]}"

    def _generate_pan(self) -> str:
        """
        Generate a fake but valid-looking PAN number.
        Format: AAAPL5055K (5 letters, 4 digits, 1 letter)
        
        Returns:
            10-character fake PAN number
        """
        import random
        import string
        
        letters = ''.join(random.choices(string.ascii_uppercase, k=5))
        digits = ''.join(random.choices(string.digits, k=4))
        last_letter = random.choice(string.ascii_uppercase)
        
        return f"{letters}{digits}{last_letter}"

    def _generate_passport(self) -> str:
        """
        Generate a fake but valid-looking Passport number.
        Format: A12345678 or AB1234567 (1-2 letters + 7 digits)
        
        Returns:
            8-9 character fake Passport number
        """
        import random
        import string
        
        # Randomly choose 1 or 2 letters
        num_letters = random.choice([1, 2])
        letters = ''.join(random.choices(string.ascii_uppercase, k=num_letters))
        digits = ''.join(random.choices(string.digits, k=7))
        
        return f"{letters}{digits}"

    def reset_mappings(self):
        """
        Reset all PII-to-synthetic value mappings.
        Useful for processing new batches of text independently.
        """
        self.pii_mapping.clear()
        self.entity_type_mapping.clear()
        logger.info("PII mappings reset")

    def get_mapping_report(self) -> Dict[str, Any]:
        """
        Get a report of all PII-to-synthetic mappings.
        
        Returns:
            Dictionary containing mapping statistics and details
        """
        return {
            "total_mappings": len(self.pii_mapping),
            "mappings_by_type": {
                entity_type: len(values)
                for entity_type, values in self.entity_type_mapping.items()
            },
            "detailed_mappings": self.pii_mapping
        }


def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
    """
    Extract readable text from supported document bytes.
    Supports: .txt, .docx, .pdf
    Falls back to best-effort text extraction.
    """
    name = filename.lower()
    if name.endswith('.txt'):
        try:
            return file_bytes.decode('utf-8')
        except Exception:
            return file_bytes.decode('latin-1', errors='ignore')

    if name.endswith('.docx') and docx is not None:
        try:
            doc = docx.Document(io.BytesIO(file_bytes))
            paragraphs = [p.text for p in doc.paragraphs]
            return '\n'.join(paragraphs)
        except Exception:
            return ''

    if name.endswith('.pdf') and PdfReader is not None:
        try:
            reader = PdfReader(io.BytesIO(file_bytes))
            texts = []
            for page in reader.pages:
                try:
                    texts.append(page.extract_text() or '')
                except Exception:
                    continue
            return '\n'.join(texts)
        except Exception:
            return ''

    # Unknown format: attempt utf-8 decode
    try:
        return file_bytes.decode('utf-8')
    except Exception:
        return file_bytes.decode('latin-1', errors='ignore')


def create_docx_bytes_from_text(text: str) -> Optional[bytes]:
    """
    Create a .docx file bytes from plain text (one paragraph per line).
    Returns None if python-docx not available.
    """
    if docx is None:
        return None
    try:
        doc = docx.Document()
        for line in text.splitlines():
            doc.add_paragraph(line)
        bio = io.BytesIO()
        doc.save(bio)
        bio.seek(0)
        return bio.read()
    except Exception:
        return None


def get_all_paragraphs(doc) -> list:
    paragraphs = []
    
    # Body paragraphs
    for p in doc.paragraphs:
        paragraphs.append(p)
        
    # Tables in body
    for table in doc.tables:
        paragraphs.extend(get_paragraphs_from_table(table))
        
    # Sections (headers/footers)
    for section in doc.sections:
        if section.header is not None:
            for p in section.header.paragraphs:
                paragraphs.append(p)
            for table in section.header.tables:
                paragraphs.extend(get_paragraphs_from_table(table))
        if section.footer is not None:
            for p in section.footer.paragraphs:
                paragraphs.append(p)
            for table in section.footer.tables:
                paragraphs.extend(get_paragraphs_from_table(table))
                
    return paragraphs


def get_paragraphs_from_table(table) -> list:
    paragraphs = []
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                paragraphs.append(p)
            for sub_table in cell.tables:
                paragraphs.extend(get_paragraphs_from_table(sub_table))
    return paragraphs


def replace_text_in_paragraph(paragraph, orig: str, synth: str):
    text = paragraph.text
    # Search from right to left to avoid offset shifts
    idx = text.rfind(orig)
    while idx != -1:
        # Check word boundaries
        is_word_boundary_start = (idx == 0 or not text[idx - 1].isalnum())
        is_word_boundary_end = (idx + len(orig) == len(text) or not text[idx + len(orig)].isalnum())
        
        if is_word_boundary_start and is_word_boundary_end:
            start_idx = idx
            end_idx = idx + len(orig)
            
            # Wrap all w:r elements in the paragraph into Run objects
            # to support text within nested structures like hyperlinks.
            from docx.oxml.ns import qn
            from docx.text.run import Run
            run_elements = list(paragraph._p.iter(qn('w:r')))
            runs = [Run(r, paragraph) for r in run_elements]
            
            current_pos = 0
            overlapping_runs = []
            for run in runs:
                run_len = len(run.text)
                run_start = current_pos
                run_end = current_pos + run_len
                
                if run_start < end_idx and run_end > start_idx:
                    rel_start = max(0, start_idx - run_start)
                    rel_end = min(run_len, end_idx - run_start)
                    overlapping_runs.append((run, rel_start, rel_end))
                
                current_pos = run_end
                
            if overlapping_runs:
                if len(overlapping_runs) == 1:
                    run, r_start, r_end = overlapping_runs[0]
                    run.text = run.text[:r_start] + synth + run.text[r_end:]
                else:
                    first_run, first_start, _ = overlapping_runs[0]
                    last_run, _, last_end = overlapping_runs[-1]
                    
                    first_run.text = first_run.text[:first_start] + synth
                    for i in range(1, len(overlapping_runs) - 1):
                        mid_run, _, _ = overlapping_runs[i]
                        mid_run.text = ""
                    last_run.text = last_run.text[last_end:]
                    
            # Refresh text and search to the left
            text = paragraph.text
            idx = text.rfind(orig, 0, start_idx)
        else:
            idx = text.rfind(orig, 0, idx)


def anonymize_docx_bytes(file_bytes: bytes, anonymizer: PIIAnonymizer, detector) -> Tuple[bytes, List[Dict[str, Any]], str]:
    if docx is None:
        raise ImportError("python-docx is not installed")
        
    doc = docx.Document(io.BytesIO(file_bytes))
    paragraphs = get_all_paragraphs(doc)
    
    # Concatenate all non-empty paragraph text to detect PII with full context
    full_text = "\n\n".join([p.text for p in paragraphs if p.text.strip()])
    
    # Detect PII
    entities = detector.analyze(full_text)
    
    # Generate and store synthetic values
    anonymizer.reset_mappings()
    for entity in entities:
        original_value = entity["text"]
        entity_type = entity["entity_type"]
        anonymizer._get_synthetic_value(original_value, entity_type)
        
    # Get replacements sorted by original text length descending
    replacements = sorted(anonymizer.pii_mapping.items(), key=lambda x: len(x[0]), reverse=True)
    
    # Replace in all paragraphs
    for p in paragraphs:
        for orig, synth in replacements:
            replace_text_in_paragraph(p, orig, synth)
            
    # Save the document to bytes
    bio = io.BytesIO()
    doc.save(bio)
    bio.seek(0)
    anonymized_docx_bytes = bio.read()
    
    # Re-extract text for the response
    anon_paragraphs = get_all_paragraphs(docx.Document(io.BytesIO(anonymized_docx_bytes)))
    anonymized_text = "\n\n".join([p.text for p in anon_paragraphs if p.text.strip()])
    
    # Construct replacements list for report
    mapping_report = anonymizer.get_mapping_report()
    detailed_mappings = mapping_report["detailed_mappings"]
    
    val_to_type = {}
    for etype, vals in anonymizer.entity_type_mapping.items():
        for val in vals:
            val_to_type[val] = etype
            
    replacements_list = []
    for orig, synth in detailed_mappings.items():
        replacements_list.append({
            "original": orig,
            "synthetic": synth,
            "entity_type": val_to_type.get(orig, "UNKNOWN")
        })
        
    return anonymized_docx_bytes, replacements_list, anonymized_text


def anonymize_pdf_bytes(file_bytes: bytes, anonymizer: PIIAnonymizer, detector) -> Tuple[bytes, List[Dict[str, Any]], str]:
    if fitz is None:
        raise ImportError("PyMuPDF (fitz) is not installed")
        
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    
    # Extract text from all pages to detect PII
    texts = []
    for page in doc:
        texts.append(page.get_text())
    full_text = "\n\n".join(texts)
    
    # Detect PII
    entities = detector.analyze(full_text)
    
    # Generate and store synthetic values
    anonymizer.reset_mappings()
    for entity in entities:
        original_value = entity["text"]
        entity_type = entity["entity_type"]
        anonymizer._get_synthetic_value(original_value, entity_type)
        
    # Get replacements sorted by original text length descending
    replacements = sorted(anonymizer.pii_mapping.items(), key=lambda x: len(x[0]), reverse=True)
    
    # Perform redactions on each page
    for page in doc:
        # Get spans of text on this page to identify styling
        spans = []
        text_dict = page.get_text("dict")
        for block in text_dict.get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    spans.append(span)
                    
        # Apply replacement for each unique PII value
        for orig, synth in replacements:
            rects = page.search_for(orig)
            for rect in rects:
                # Find the best overlapping span
                best_span = None
                max_intersect = 0
                for span in spans:
                    r_span = fitz.Rect(span["bbox"])
                    r_search = fitz.Rect(rect)
                    intersect = r_span & r_search
                    area = intersect.get_area()
                    if area > max_intersect:
                        max_intersect = area
                        best_span = span
                        
                # Extract styles
                fontname = "Helv"
                fontsize = 10
                rgb_color = (0, 0, 0)
                
                if best_span is not None:
                    orig_font = best_span.get("font", "").lower()
                    if "bold" in orig_font:
                        if "times" in orig_font:
                            fontname = "Times-Bold"
                        elif "courier" in orig_font:
                            fontname = "Courier-Bold"
                        else:
                            fontname = "HelvBold"
                    elif "italic" in orig_font or "oblique" in orig_font:
                        if "times" in orig_font:
                            fontname = "Times-Italic"
                        elif "courier" in orig_font:
                            fontname = "Courier-Oblique"
                        else:
                            fontname = "HelvItalic"
                    else:
                        if "times" in orig_font:
                            fontname = "Times-Roman"
                        elif "courier" in orig_font:
                            fontname = "Courier"
                        else:
                            fontname = "Helv"
                            
                    fontsize = best_span.get("size", 10)
                    
                    color_int = best_span.get("color", 0)
                    r = ((color_int >> 16) & 255) / 255.0
                    g = ((color_int >> 8) & 255) / 255.0
                    b = (color_int & 255) / 255.0
                    rgb_color = (r, g, b)
                    
                # Add redact annotation with white background to mask original text
                page.add_redact_annot(
                    rect,
                    text=synth,
                    fontname=fontname,
                    fontsize=fontsize,
                    text_color=rgb_color,
                    fill=(1, 1, 1)
                )
                
        # Apply redactions to the page
        page.apply_redactions()
        
    # Save document to bytes
    anonymized_pdf_bytes = doc.write()
    doc.close()
    
    # Extract text from anonymized doc to return as anonymized_text
    anon_doc = fitz.open(stream=anonymized_pdf_bytes, filetype="pdf")
    anon_texts = []
    for page in anon_doc:
        anon_texts.append(page.get_text())
    anonymized_text = "\n\n".join(anon_texts)
    anon_doc.close()
    
    # Construct replacements list for report
    mapping_report = anonymizer.get_mapping_report()
    detailed_mappings = mapping_report["detailed_mappings"]
    
    val_to_type = {}
    for etype, vals in anonymizer.entity_type_mapping.items():
        for val in vals:
            val_to_type[val] = etype
            
    replacements_list = []
    for orig, synth in detailed_mappings.items():
        replacements_list.append({
            "original": orig,
            "synthetic": synth,
            "entity_type": val_to_type.get(orig, "UNKNOWN")
        })
        
    return anonymized_pdf_bytes, replacements_list, anonymized_text

