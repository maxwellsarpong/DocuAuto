"""
Document generation utilities for DOCX and PDF
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from pathlib import Path
import shutil
from datetime import datetime


def extract_merge_fields(docx_path: str) -> list:
    """Extract merge fields from a Word document"""
    try:
        doc = Document(docx_path)
        merge_fields = set()
        
        # Search in paragraphs
        for paragraph in doc.paragraphs:
            for run in paragraph.runs:
                if "«" in run.text and "»" in run.text:
                    # Extract field name between « and »
                    start = run.text.find("«") + 1
                    end = run.text.find("»")
                    field_name = run.text[start:end].strip()
                    merge_fields.add(field_name)
        
        # Search in tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for paragraph in cell.paragraphs:
                        for run in paragraph.runs:
                            if "«" in run.text and "»" in run.text:
                                start = run.text.find("«") + 1
                                end = run.text.find("»")
                                field_name = run.text[start:end].strip()
                                merge_fields.add(field_name)
        
        return list(merge_fields)
    except Exception as e:
        print(f"Error extracting merge fields: {e}")
        return []


def generate_document_from_template(template_path: str, merge_data: dict, output_path: str, firm_info: dict = None) -> bool:
    """
    Generate a document from template using merge data
    """
    try:
        # Load template
        doc = Document(template_path)
        
        # Add firm letterhead if provided
        if firm_info:
            _add_letterhead(doc, firm_info)
        
        # Replace merge fields
        _replace_merge_fields(doc, merge_data)
        
        # Save generated document
        doc.save(output_path)
        return True
    except Exception as e:
        print(f"Error generating document: {e}")
        return False


def _add_letterhead(doc: Document, firm_info: dict):
    """Add firm letterhead to document"""
    try:
        # Insert at beginning
        heading = doc.paragraphs[0].insert_paragraph_before()
        heading.text = firm_info.get("firm_name", "")
        heading.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        
        for run in heading.runs:
            run.font.size = Pt(14)
            run.font.bold = True
        
        # Add firm info
        info_lines = [
            firm_info.get("firm_address", ""),
            firm_info.get("firm_phone", ""),
            firm_info.get("firm_email", ""),
        ]
        
        for line in info_lines:
            if line:
                p = doc.paragraphs[0].insert_paragraph_before()
                p.text = line
                p.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
                for run in p.runs:
                    run.font.size = Pt(10)
        
        # Add horizontal line
        p = doc.paragraphs[0].insert_paragraph_before()
        p.paragraph_format.space_after = Pt(12)
        pPr = p._element.get_or_add_pPr()
        pBdr = pPr.find('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}pBdr')
        if pBdr is None:
            from docx.oxml import parse_xml
            pBdr = parse_xml(r'<w:pBdr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:bottom w:val="single" w:sz="12" w:space="1" w:color="000000"/></w:pBdr>')
            pPr.append(pBdr)
    except Exception as e:
        print(f"Error adding letterhead: {e}")


def _replace_merge_fields(doc: Document, merge_data: dict):
    """Replace merge fields in document with actual data"""
    # Replace in paragraphs
    for paragraph in doc.paragraphs:
        for key, value in merge_data.items():
            if f"«{key}»" in paragraph.text:
                # Replace in runs
                text = paragraph.text
                for run in paragraph.runs:
                    if f"«{key}»" in run.text:
                        run.text = run.text.replace(f"«{key}»", str(value or ""))
    
    # Replace in tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for paragraph in cell.paragraphs:
                    for key, value in merge_data.items():
                        if f"«{key}»" in paragraph.text:
                            for run in paragraph.runs:
                                if f"«{key}»" in run.text:
                                    run.text = run.text.replace(f"«{key}»", str(value or ""))


def add_signature_blocks(doc: Document, signature_data: list):
    """Add signature blocks to document"""
    try:
        # Add spacing
        doc.add_paragraph()
        
        for sig in signature_data:
            # Signature line
            sig_para = doc.add_paragraph()
            sig_para.add_run("_" * 40)
            
            # Name and title
            name_para = doc.add_paragraph(sig.get("name", ""))
            name_para.paragraph_format.left_indent = Inches(0.25)
            
            title_para = doc.add_paragraph(sig.get("title", ""))
            title_para.paragraph_format.left_indent = Inches(0.25)
            
            date_para = doc.add_paragraph(f"Date: ______________")
            date_para.paragraph_format.left_indent = Inches(0.25)
            
            doc.add_paragraph()  # Spacing
    except Exception as e:
        print(f"Error adding signature blocks: {e}")


def copy_template(source_path: str, dest_path: str) -> bool:
    """Copy template file"""
    try:
        shutil.copy2(source_path, dest_path)
        return True
    except Exception as e:
        print(f"Error copying template: {e}")
        return False
