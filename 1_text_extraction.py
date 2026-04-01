"""
MODULE 1: TEXT EXTRACTION
========================
WHY: Extract raw text from PDF resume files
HOW: Use pdfplumber to read PDF pages and convert to plain text
CONCEPT: Text preprocessing foundation for all NLP tasks
"""

import pdfplumber
from pathlib import Path


def extract_pdf_text(file_path):
    """
    Extract text from PDF file

    Args:
        file_path: Path to PDF file or file object

    Returns:
        str: Extracted text from all pages
    """
    try:
        if isinstance(file_path, str):
            with pdfplumber.open(file_path) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        else:
            # Handle file object (from Streamlit upload)
            with pdfplumber.open(file_path) as pdf:
                text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        return text
    except Exception as e:
        return f"Error extracting PDF: {str(e)}"


def extract_txt_text(file_path):
    """Extract text from plain text files"""
    try:
        if isinstance(file_path, str):
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        else:
            return file_path.read().decode('utf-8')
    except Exception as e:
        return f"Error reading file: {str(e)}"


def extract_text(file_path):
    """
    Universal text extraction (handles PDF and TXT)

    Args:
        file_path: Path to file or file object

    Returns:
        str: Extracted text
    """
    if isinstance(file_path, str):
        if file_path.lower().endswith('.pdf'):
            return extract_pdf_text(file_path)
        else:
            return extract_txt_text(file_path)
    else:
        # File object from Streamlit - try PDF first
        try:
            return extract_pdf_text(file_path)
        except:
            file_path.seek(0)  # Reset pointer
            return extract_txt_text(file_path)


# Test Example
if __name__ == "__main__":
    # Create sample resume for testing
    sample_resume = """
    JOHN DOE
    john.doe@email.com | LinkedIn.com/in/johndoe | (555) 123-4567

    PROFESSIONAL SUMMARY
    Software engineer with 5 years of experience in Python and AWS.
    Led teams to build scalable cloud applications.

    EXPERIENCE
    Senior Software Engineer | Google (2021 - Present)
    - Developed microservices using Python and FastAPI
    - Managed a team of 4 engineers
    - Reduced latency by 40% through optimization

    Software Engineer | Stripe (2019 - 2021)
    - Built payment processing pipelines using Python
    - Deployed applications on AWS (EC2, S3, Lambda)
    - Implemented CI/CD using Docker and Kubernetes

    SKILLS
    Languages: Python, JavaScript, SQL
    Cloud: AWS (EC2, S3, Lambda), Docker, Kubernetes
    Tools: Git, FastAPI, Django, PostgreSQL

    EDUCATION
    B.S. Computer Science | Stanford University (2019)
    """

    # Save to test file
    test_file = "test_resume.txt"
    with open(test_file, 'w') as f:
        f.write(sample_resume)

    # Extract text
    extracted = extract_text(test_file)
    print("✅ TEXT EXTRACTED:")
    print(extracted)
    print("\n" + "="*50)
