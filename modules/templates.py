"""
Template Management Module - Simplified for SQLite
"""
import streamlit as st
from database.models import Template
from utils.document_generator import extract_merge_fields
from utils.audit import log_action
from utils.auth import check_permission
from config.settings import TEMPLATES_DIR, ALLOWED_TEMPLATE_FORMATS
import os
from datetime import datetime


def upload_template(db, user_id: int):
    """Upload and register a new template"""
    st.subheader("📄 Upload New Template")
    
    with st.form("upload_template_form"):
        template_name = st.text_input("Template Name", placeholder="e.g., LLC Operating Agreement")
        description = st.text_area("Description", placeholder="Describe what this template is for")
        category = st.selectbox("Category", ["Contract", "Will", "Deed", "Agreement", "Petition", "Notice", "Other"])
        file_format = st.radio("Template Format", ["DOCX", "PDF"])
        
        uploaded_file = st.file_uploader("Upload Template File", type=["docx", "pdf"])
        
        submit = st.form_submit_button("Upload Template")
        
        if submit:
            if not template_name or not uploaded_file:
                st.error("Please fill in all required fields")
            else:
                # Save file
                file_path = TEMPLATES_DIR / f"{template_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{file_format.lower()}"
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                # Extract merge fields
                merge_fields = []
                
                # Create template record
                template_id = Template.create(
                    db, template_name, description, str(file_path),
                    file_format, merge_fields, category, user_id
                )
                
                st.success(f"✓ Template '{template_name}' uploaded successfully!")


def list_templates(db):
    """List all available templates"""
    st.subheader("📚 Template Library")

    templates = Template.get_all(db)

    if not templates:
        st.info("No templates available yet.")
        return

    for template in templates:
        col1, col2 = st.columns([4, 1])
        with col1:
            st.markdown(f"**{template['name']}** - {template['category']}")
            st.caption(template['description'] or "No description")
        with col2:
            if st.button("Use", key=f"use_{template['id']}"):
                st.session_state.selected_template = template['id']
                st.success("Template selected!")
                return


def view_templates(db):
    """View and manage all templates"""
    st.subheader("📚 Template Library")

    templates = Template.get_all(db)

    if not templates:
        st.info("No templates found. Upload a template to get started.")
        return

    # Display templates
    for template in templates:
        with st.expander(f"📄 {template['name']}", expanded=False):
            col1, col2 = st.columns([3, 1])

            with col1:
                st.write(f"**Category:** {template['category']}")
                st.write(f"**Format:** {template['file_format']}")
                st.write(f"**Description:** {template['description']}")
                merge_fields = json.loads(template['merge_fields']) if template['merge_fields'] else []
                st.write(f"**Merge Fields:** {len(merge_fields)} fields")
                if merge_fields:
                    st.write(f"**Fields:** {', '.join(merge_fields)}")
                st.write(f"**Created:** {template['created_at']}")

            with col2:
                if st.button("🗑️ Deactivate", key=f"deact_{template['id']}"):
                    cur = db.cursor()
                    cur.execute("UPDATE templates SET is_active = 0 WHERE id = ?", (template['id'],))
                    db.commit()
                    log_action(
                        db, st.session_state.user_id,
                        action="deactivate_template",
                        entity_type="Template",
                        entity_id=template['id']
                    )
                    st.success("Template deactivated")
                    st.rerun()


def configure_intake_form(db, template_id: int):
    """Configure intake form for a template"""
    template = Template.get_by_id(db, template_id)
    if not template:
        st.error("Template not found")
        return

    st.subheader(f"Configure Intake Form - {template['name']}")

    # Parse existing configurations
    merge_fields = json.loads(template['merge_fields']) if template['merge_fields'] else []
    form_config = json.loads(template['intake_form_config']) if template['intake_form_config'] else []

    st.write(f"**Merge Fields:** {', '.join(merge_fields)}")

    # Initialize session form_fields if not present
    if 'form_fields' not in st.session_state:
        st.session_state.form_fields = form_config.copy()

    if st.button("Add Form Field"):
        st.session_state.form_fields.append({
            "merge_field": "",
            "label": "",
            "field_type": "text",
            "required": False,
            "options": []
        })

    for i, field in enumerate(st.session_state.form_fields):
        with st.container():
            col1, col2 = st.columns(2)
            with col1:
                field["merge_field"] = st.selectbox(f"Merge Field {i+1}", merge_fields, key=f"merge_{i}")
                field["label"] = st.text_input(f"Display Label {i+1}", field.get("label", ""), key=f"label_{i}")
            with col2:
                field["field_type"] = st.selectbox(f"Field Type {i+1}", ["text", "textarea", "number", "date", "dropdown", "checkbox"], key=f"type_{i}")
                field["required"] = st.checkbox(f"Required {i+1}", field.get("required", False), key=f"req_{i}")
                if field["field_type"] == "dropdown":
                    options_text = st.text_area(f"Options (comma-separated) {i+1}", ",".join(field.get("options", [])), key=f"opts_{i}")
                    field["options"] = [o.strip() for o in options_text.split(",") if o.strip()]

    if st.button("Save Form Configuration"):
        cur = db.cursor()
        cur.execute("UPDATE templates SET intake_form_config = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?", (json.dumps(st.session_state.form_fields), template_id))
        db.commit()
        log_action(db, st.session_state.user_id, action="configure_intake_form", entity_type="Template", entity_id=template_id, description=f"Configured intake form with {len(st.session_state.form_fields)} fields")
        st.success("✅ Form configuration saved!")
