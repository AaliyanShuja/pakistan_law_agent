import PyPDF2
import json
import os
import re
from typing import Dict, List, Optional
from datetime import datetime

class LegalDocumentImporter:
    def __init__(self):
        self.documents = {}
        self.supported_docs = {
            'penal_code': 'Pakistan Penal Code',
            'constitution': 'Constitution',
            'criminal_procedure': 'Code of Criminal Procedure',
            'evidence': 'Qanun-e-Shahadat'
        }
        
    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text content from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                print(f"Processing {len(pdf_reader.pages)} pages...")
                
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    text += f"===== Page {page_num + 1} =====\n"
                    page_text = page.extract_text()
                    text += page_text + "\n\n"
                    
                    # Show progress
                    if (page_num + 1) % 10 == 0:
                        print(f"Processed page {page_num + 1}")
                        
            return text
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
    
    def detect_document_type(self, text: str) -> str:
        """Detect the type of legal document based on content"""
        text_lower = text.lower()
        
        if any(keyword in text_lower for keyword in ['penal code', 'act xlv', 'section 302', 'qatl', 'diyat', 'punishment']):
            return 'penal_code'
        elif any(keyword in text_lower for keyword in ['constitution', 'article', 'fundamental rights', 'islamic provisions', 'president', 'prime minister']):
            return 'constitution'
        elif any(keyword in text_lower for keyword in ['criminal procedure', 'cr.p.c', 'section 154', 'fir', 'investigation']):
            return 'criminal_procedure'
        elif any(keyword in text_lower for keyword in ['qanun-e-shahadat', 'evidence', 'article 17', 'testimony', 'witness']):
            return 'evidence'
        else:
            return 'unknown'
    
    def parse_pakistan_penal_code(self, text: str) -> Dict:
        """Parse Pakistan Penal Code text into structured format"""
        sections = {}
        current_section = None
        current_content = ""
        
        lines = text.split('\n')
        print("Parsing Pakistan Penal Code structure...")
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Detect section headers (numbers at start of line)
            if re.match(r'^\d+\.?$', line) and len(line) <= 4:  # Section numbers like "1", "2", "302"
                if current_section and current_content.strip():
                    sections[current_section] = current_content.strip()
                current_section = f"Section_{line}"
                current_content = f"Section {line}\n"
            elif line.startswith('CHAPTER') or line.startswith('OF '):
                # Chapter headers
                if current_section and current_content.strip():
                    sections[current_section] = current_content.strip()
                current_section = f"CHAPTER_{line.replace(' ', '_').replace('-', '_')}"
                current_content = line + "\n"
            elif current_section:
                current_content += line + "\n"
            
            # Show progress
            if i % 1000 == 0 and i > 0:
                print(f"Processed {i} lines, found {len(sections)} sections so far...")
        
        # Add the last section
        if current_section and current_content.strip():
            sections[current_section] = current_content.strip()
            
        print(f"Finished parsing. Found {len(sections)} sections/chapters.")
        return sections
    
    def parse_constitution(self, text: str) -> Dict:
        """Parse Constitution of Pakistan text into structured format"""
        articles = {}
        current_article = None
        current_content = ""
        
        lines = text.split('\n')
        print("Parsing Constitution structure...")
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Detect article headers (Article 1, Article 2, etc.)
            article_match = re.match(r'Article\s+(\d+[A-Z]*)', line, re.IGNORECASE)
            if article_match:
                if current_article and current_content.strip():
                    articles[current_article] = current_content.strip()
                current_article = f"Article_{article_match.group(1)}"
                current_content = line + "\n"
            elif re.match(r'^PART\s+[IVXLCDM]+', line, re.IGNORECASE):
                # Part headers
                if current_article and current_content.strip():
                    articles[current_article] = current_content.strip()
                current_article = line.replace(' ', '_').replace('-', '_')
                current_content = line + "\n"
            elif re.match(r'^CHAPTER\s+[IVXLCDM]+', line, re.IGNORECASE):
                # Chapter headers
                if current_article and current_content.strip():
                    articles[current_article] = current_content.strip()
                current_article = line.replace(' ', '_').replace('-', '_')
                current_content = line + "\n"
            elif current_article:
                current_content += line + "\n"
            
            # Show progress
            if i % 1000 == 0 and i > 0:
                print(f"Processed {i} lines, found {len(articles)} articles so far...")
        
        # Add the last article
        if current_article and current_content.strip():
            articles[current_article] = current_content.strip()
            
        print(f"Finished parsing. Found {len(articles)} articles/parts/chapters.")
        return articles
    
    def parse_generic_document(self, text: str) -> Dict:
        """Parse generic legal document with section numbering"""
        sections = {}
        current_section = None
        current_content = ""
        
        lines = text.split('\n')
        print("Parsing generic document structure...")
        
        for i, line in enumerate(lines):
            line = line.strip()
            
            # Detect various section formats
            section_patterns = [
                r'^Section\s+(\d+[A-Z]*)',
                r'^Article\s+(\d+[A-Z]*)',
                r'^Rule\s+(\d+)',
                r'^Regulation\s+(\d+)',
                r'^CHAPTER\s+[IVXLCDM]+',
                r'^PART\s+[IVXLCDM]+'
            ]
            
            found = False
            for pattern in section_patterns:
                match = re.match(pattern, line, re.IGNORECASE)
                if match:
                    if current_section and current_content.strip():
                        sections[current_section] = current_content.strip()
                    
                    if 'CHAPTER' in line or 'PART' in line:
                        current_section = line.replace(' ', '_')
                    else:
                        current_section = f"{match.group(0).replace(' ', '_')}"
                    
                    current_content = line + "\n"
                    found = True
                    break
            
            if not found and current_section:
                current_content += line + "\n"
            
            # Show progress
            if i % 1000 == 0 and i > 0:
                print(f"Processed {i} lines, found {len(sections)} sections so far...")
        
        # Add the last section
        if current_section and current_content.strip():
            sections[current_section] = current_content.strip()
            
        print(f"Finished parsing. Found {len(sections)} sections.")
        return sections
    
    def save_to_json(self, data: Dict, output_path: str):
        """Save parsed data to JSON file"""
        try:
            # Create directory if it doesn't exist
            dir_name = os.path.dirname(output_path)
            if dir_name:
                os.makedirs(dir_name, exist_ok=True)
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"Data saved to {output_path}")
            print(f"File size: {os.path.getsize(output_path) / 1024 / 1024:.2f} MB")
        except Exception as e:
            print(f"Error saving to JSON: {e}")
    
    def import_document(self, pdf_path: str, json_output_path: str = None, doc_type: str = None):
        """Main method to import and process PDF document"""
        print(f"\n{'='*50}")
        print(f"IMPORTING: {pdf_path}")
        print(f"{'='*50}")
        
        if not os.path.exists(pdf_path):
            print(f"Error: File not found - {pdf_path}")
            return False
        
        # Extract text from PDF
        text = self.extract_text_from_pdf(pdf_path)
        if not text:
            print("Failed to extract text from PDF")
            return False
        
        print(f"Extracted {len(text)} characters of text")
        
        # Detect document type if not specified
        if not doc_type:
            doc_type = self.detect_document_type(text)
            print(f"Detected document type: {self.supported_docs.get(doc_type, 'Unknown')}")
        
        # Parse based on document type
        if doc_type == 'penal_code':
            parsed_data = self.parse_pakistan_penal_code(text)
        elif doc_type == 'constitution':
            parsed_data = self.parse_constitution(text)
        else:
            parsed_data = self.parse_generic_document(text)
        
        # Generate output filename if not provided
        if not json_output_path:
            base_name = os.path.splitext(os.path.basename(pdf_path))[0]
            json_output_path = f"parsed_documents/{base_name}_parsed.json"
        
        # Add metadata
        parsed_data['metadata'] = {
            'document_name': self.supported_docs.get(doc_type, 'Legal Document'),
            'document_type': doc_type,
            'total_sections': len(parsed_data),
            'source_file': os.path.basename(pdf_path),
            'import_date': datetime.now().isoformat(),
            'file_size_bytes': len(text),
            'parsed_structure': list(parsed_data.keys())[:20]  # First 20 sections for preview
        }
        
        # Save to JSON
        self.save_to_json(parsed_data, json_output_path)
        return True

def main():
    importer = LegalDocumentImporter()
    
    # Create parsed_documents directory
    os.makedirs("parsed_documents", exist_ok=True)
    
    print("LEGAL DOCUMENT IMPORTER")
    print("This script will parse your PDF legal documents and create JSON files.")
    print("Make sure your PDF files are in the same directory as this script.\n")
    
    # Check what PDF files are available
    pdf_files = [f for f in os.listdir('.') if f.lower().endswith('.pdf')]
    
    if not pdf_files:
        print("No PDF files found in the current directory.")
        print("Please place your legal document PDFs in this folder and run again.")
        return
    
    print("Found PDF files:")
    for i, pdf_file in enumerate(pdf_files, 1):
        print(f"{i}. {pdf_file}")
    
    print("\nWhich document would you like to import?")
    print("1. Pakistan Penal Code")
    print("2. Constitution") 
    print("3. All available PDFs")
    print("4. Custom PDF file")
    
    choice = input("\nEnter your choice (1-4): ").strip()
    
    if choice == '1':
        # Import Pakistan Penal Code
        penal_code_files = [f for f in pdf_files if 'penal' in f.lower() or 'code' in f.lower()]
        if penal_code_files:
            pdf_path = penal_code_files[0]
            importer.import_document(pdf_path, "parsed_documents/penal_code_parsed.json", "penal_code")
        else:
            print("No Penal Code PDF found. Looking for files with 'penal' or 'code' in name.")
    
    elif choice == '2':
        # Import Constitution
        constitution_files = [f for f in pdf_files if 'constitution' in f.lower()]
        if constitution_files:
            pdf_path = constitution_files[0]
            importer.import_document(pdf_path, "parsed_documents/constitution_parsed.json", "constitution")
        else:
            print("No Constitution PDF found. Looking for files with 'constitution' in name.")
    
    elif choice == '3':
        # Import all PDFs
        for pdf_file in pdf_files:
            importer.import_document(pdf_file)
    
    elif choice == '4':
        # Custom file
        custom_file = input("Enter the PDF filename (e.g., 'my_document.pdf'): ").strip()
        if os.path.exists(custom_file):
            doc_type = input("Enter document type (penal_code/constitution/evidence/criminal_procedure) or press Enter for auto-detect: ").strip()
            if not doc_type:
                doc_type = None
            importer.import_document(custom_file, doc_type=doc_type)
        else:
            print(f"File not found: {custom_file}")
    
    else:
        print("Invalid choice. Please run again.")
    
    print("\nImport process completed!")
    print("JSON files have been created in the 'parsed_documents' folder.")
    print("You can now run law_agent.py to query these documents.")

if __name__ == "__main__":
    main()